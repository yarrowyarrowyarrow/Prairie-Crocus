// html/map/06b-contours.js — where the contour heights are written (V3.78, F289).
//
// Until V3.78 "Label every 5th contour" labelled every 5 m above the lowest
// line (every 10th line at Edmonton's 0.5 m), and put each label at the middle
// vertex of the line as fetched. The City's lines come whole or tile by tile,
// never cut to the area, so the middle was usually off the slope colours and
// off the screen, and on a yard with under 5 m of relief only the lowest line,
// at the area's edge, had a height at all.
//
// Now a line is labelled when it is every 5th counted from round heights
// (670.0, 672.5, 675.0 m at 0.5 m), and its labels go where it runs inside
// the boundary, else inside the area the slope was made for, else inside the
// view it was made from: one per ~220 px of line on screen, laid out again
// after every pan and zoom. V3.89: the zoom hook had been set when this file
// loaded, before initMap made the map, so it was never set and a zoom left
// the labels where they were; it is set with the first labels now, and only
// what is on screen is labelled. The pure parts (contourStep, isIndexContour,
// contourLabelSpots, pointInRing) take no map, so node tests them
// (tests/test_contour_labels.py).

var CONTOUR_LABEL_SPACING_PX = 220;
var CONTOUR_LABEL_MIN_RUN_PX = 40;
var CONTOUR_INDEX_EVERY = 5;

// The interval between neighbouring contour heights, read off the lines
// themselves (a design reopened carries no interval): the smallest gap
// between two different heights, to the centimetre.
function contourStep(elevs) {
  var seen = {}, hs = [];
  (elevs || []).forEach(function (e) {
    var k = Math.round(e * 100);
    if (!seen[k]) { seen[k] = true; hs.push(k); }
  });
  hs.sort(function (a, b) { return a - b; });
  var step = 0;
  for (var i = 1; i < hs.length; i++) {
    var d = hs[i] - hs[i - 1];
    if (d > 0 && (step === 0 || d < step)) step = d;
  }
  return step > 0 ? step / 100 : 1;
}

// Is this height one of every fifth line, counted from round heights?
function isIndexContour(elev, interval) {
  var cm = Math.round(elev * 100), stepCm = Math.round(interval * 100);
  if (stepCm <= 0) return false;
  return cm % (stepCm * CONTOUR_INDEX_EVERY) === 0;
}

// Where along one line to write its height: pts are [{x, y, inside}] in
// screen pixels, in order along the line. Each stretch inside the area that
// is at least minRun long gets a label at its middle, or, when longer than
// the spacing, one every `spacing` starting half a spacing in.
function contourLabelSpots(pts, spacing, minRun) {
  var out = [], run = [];
  function flush() {
    if (run.length >= 2) {
      var lens = [0];
      for (var i = 1; i < run.length; i++) {
        lens.push(lens[i - 1] + Math.hypot(run[i].x - run[i - 1].x,
                                           run[i].y - run[i - 1].y));
      }
      var total = lens[lens.length - 1];
      if (total >= minRun) {
        var marks = [];
        if (total < spacing) marks.push(total / 2);
        else for (var m = spacing / 2; m < total; m += spacing) marks.push(m);
        var j = 1;
        marks.forEach(function (at) {
          while (j < lens.length - 1 && lens[j] < at) j++;
          var seg = lens[j] - lens[j - 1] || 1, t = (at - lens[j - 1]) / seg;
          out.push({ x: run[j - 1].x + (run[j].x - run[j - 1].x) * t,
                     y: run[j - 1].y + (run[j].y - run[j - 1].y) * t });
        });
      }
    }
    run = [];
  }
  pts.forEach(function (p) { if (p.inside) run.push(p); else flush(); });
  flush();
  return out;
}

// Ray casting on [lat, lng] rings.
function pointInRing(lat, lng, ring) {
  var inside = false;
  for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    var yi = ring[i][0], xi = ring[i][1], yj = ring[j][0], xj = ring[j][1];
    if (((yi > lat) !== (yj > lat)) &&
        (lng < (xj - xi) * (lat - yi) / ((yj - yi) || 1e-12) + xi)) {
      inside = !inside;
    }
  }
  return inside;
}

// ── On the map ─────────────────────────────────────────────────────────────

var contourLabelLayer = null;
var _contourLabelPayload = null;

function clearContourLabels() {
  if (contourLabelLayer) {
    groundOff('slope', contourLabelLayer);
    contourLabelLayer = null;
  }
  _contourLabelPayload = null;
}

// The areas a line's labels may go in, most wanted first.
function _contourLabelAreas(payload) {
  var areas = [];
  var rings = (typeof boundaries !== 'undefined' ? boundaries : [])
    .map(function (b) { return b.points || []; })
    .filter(function (r) { return r.length >= 3; });
  if (rings.length) {
    areas.push(function (lat, lng) {
      return rings.some(function (r) { return pointInRing(lat, lng, r); });
    });
  }
  [payload.bbox, payload.view].forEach(function (b) {
    if (b && b.south !== undefined) {
      areas.push(function (lat, lng) {
        return lat >= b.south && lat <= b.north && lng >= b.west && lng <= b.east;
      });
    }
  });
  return areas;
}

function layoutContourLabels() {
  var payload = _contourLabelPayload;
  if (contourLabelLayer) { groundOff('slope', contourLabelLayer); contourLabelLayer = null; }
  if (!payload || payload.show_labels === false || !payload.contours) return;
  contourLabelLayer = groundOn('slope', L.layerGroup());   // 06c-one-picture.js
  var interval = payload.interval_m || contourStep(
    payload.contours.map(function (c) { return c.elevation_m; }));
  var areas = _contourLabelAreas(payload);
  var color = payload.color || '#5d4037';
  var size = map.getSize();
  function onScreen(p) {
    return p.x >= 0 && p.y >= 0 && p.x <= size.x && p.y <= size.y;
  }
  payload.contours.forEach(function (c) {
    if (!isIndexContour(c.elevation_m, interval)) return;
    var segs = (c.segments || []).map(function (seg) {
      return seg.map(function (ll) {
        var p = map.latLngToContainerPoint([ll[0], ll[1]]);
        return { x: p.x, y: p.y, lat: ll[0], lng: ll[1] };
      });
    });
    for (var a = 0; a < areas.length; a++) {
      var spots = [];
      segs.forEach(function (pts) {
        pts.forEach(function (p) { p.inside = onScreen(p) && areas[a](p.lat, p.lng); });
        spots = spots.concat(contourLabelSpots(
          pts, CONTOUR_LABEL_SPACING_PX, CONTOUR_LABEL_MIN_RUN_PX));
      });
      if (!spots.length) continue;
      var text = (Math.round(c.elevation_m * 100) / 100).toFixed(1) + ' m';
      spots.forEach(function (s) {
        L.marker(map.containerPointToLatLng([s.x, s.y]), {
          interactive: false, keyboard: false,
          icon: L.divIcon({
            className: 'structure-label contour-label',
            html: '<span style="font-size:12px;color:' + escH(color) +
                  ';background:rgba(255,255,255,0.72);padding:0 3px;' +
                  'border-radius:2px;white-space:nowrap">' + escH(text) + '</span>',
            iconSize: [0, 0], iconAnchor: [0, 7]
          })
        }).addTo(contourLabelLayer);
      });
      break;
    }
  });
}

// drawAutoContours (06-overlays.js) hands its payload here. The view it was
// made from is kept, the last place a label may go. The map exists by now, so
// this is where the labels learn to follow it (moveend ends a zoom too).
var _contourLabelsFollow = false;
function setContourLabels(payload) {
  if (!payload) { clearContourLabels(); return; }
  var b = map.getBounds();
  _contourLabelPayload = Object.assign({}, payload, {
    view: { south: b.getSouth(), north: b.getNorth(),
            west: b.getWest(), east: b.getEast() }
  });
  if (!_contourLabelsFollow) {
    map.on('moveend', function () { if (_contourLabelPayload) layoutContourLabels(); });
    _contourLabelsFollow = true;
  }
  layoutContourLabels();
}
