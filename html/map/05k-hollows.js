// html/map/05k-hollows.js — ground that is dug out, drawn as a map draws a
// hollow (V5.21, F529).
//
// The owner, on the example park: "The path of water that currently has 2
// wooden path parts across I would like to be integrated into a proper rain
// garden/swale(?) design that is more clear from the visual." A swale was a
// dashed blue line nine pixels wide at every zoom, whatever width had been
// typed, and a rain garden a faint green area like any other.
//
// So a swale is a band as wide as it is, with its stones along the middle, and
// both have the sign a surveyor's map has for a hollow: short ticks along the
// edge that point down into it. They say that the ground goes down there, and
// not which way water runs, which the map does not know (the Water page does).
//
// The ticks are lines, so View → Outline takes them off with the others
// (05h-planted-areas.js) and the band's colour stays. They are drawn again
// whenever the outline moves and at each zoom, so that they are never a solid
// edge from far off. The printed plan draws the same (src/hollow.py, whose
// edges and ticks are stripEdges and hollowTicks here).
//
// A deck laid over a hollow is a footbridge, and the water goes under it: it is
// solid there. A deck is painted see-through like every area, and the swale's
// blue lay across its boards.
//
// Called at run time from finishHedgerow (05b-yard.js) and finishShape
// (05-features.js); Python says what is dug (src/yard_kinds.py, is_dug).

var HOLLOW = { eachM: 0.62, eachPx: 8, band: 0.27, area: 0.34, mostM: 0.6, boards: 0.95 };

function _hollowPxPerM() {
  return Math.pow(2, map.getZoom()) / (156543.03392 * Math.cos(map.getCenter().lat * Math.PI / 180));
}

// To metres east and north of the first point, and back.
function _hollowFrame(pts) {
  var lat = pts[0][0], lng = pts[0][1], kx = 111320 * Math.cos(lat * Math.PI / 180);
  return { to: function (p) { return [(p[1] - lng) * kx, (p[0] - lat) * 111320]; },
           back: function (q) { return [lat + q[1] / 111320, lng + q[0] / kx]; } };
}

function _hollowPairs(layer) {
  var ll = layer.getLatLngs();
  while (ll.length && Array.isArray(ll[0])) ll = ll[0];
  return ll.map(function (p) { return [p.lat, p.lng]; });
}

// The two edges of a strip `wide` metres across along `line` ([x, y] in
// metres), each with the strip on its left: along its right side and back down
// its left. A corner is mitred, up to twice the width.
function stripEdges(line, wide) {
  var pts = line.filter(function (p, i) {
    return !i || Math.hypot(p[0] - line[i - 1][0], p[1] - line[i - 1][1]) > 1e-3; });
  var n = pts.length, right = [], left = [];
  if (n < 2) return [];
  for (var i = 0; i < n; i++) {
    var a = pts[Math.max(0, i - 1)], b = pts[i], c = pts[Math.min(n - 1, i + 1)];
    var u = i ? [b[0] - a[0], b[1] - a[1]] : [c[0] - b[0], c[1] - b[1]];
    var v = i < n - 1 ? [c[0] - b[0], c[1] - b[1]] : u;
    var lu = Math.hypot(u[0], u[1]), lv = Math.hypot(v[0], v[1]);
    var nx = u[1] / lu + v[1] / lv, ny = -(u[0] / lu + v[0] / lv), l = Math.hypot(nx, ny) || 1;
    var far = wide / 2 * Math.min(2, 2 / l);
    right.push([b[0] + nx / l * far, b[1] + ny / l * far]);
    left.unshift([b[0] - nx / l * far, b[1] - ny / l * far]);
  }
  return [right, left];
}

// Ticks along `edge`, whose hollow is on its left: [[from, to], …], one long and
// one short in turn, `each` metres apart and `deep` long.
function hollowTicks(edge, closed, deep, each) {
  var out = [], left = each / 2, k = 0, pts = closed ? edge.concat([edge[0]]) : edge;
  for (var i = 0; i + 1 < pts.length; i++) {
    var a = pts[i], b = pts[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (l < 1e-6) continue;
    var ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l;
    for (; left < l; left += each) {
      var x = a[0] + ux * left, y = a[1] + uy * left, d = deep * (k++ % 2 ? 0.55 : 1);
      out.push([[x, y], [x - uy * d, y + ux * d]]);
    }
    left -= l;
  }
  return out;
}

function _hollowEach() { return Math.max(HOLLOW.eachM, HOLLOW.eachPx / _hollowPxPerM()); }

// `layer`'s own setLatLngs, and then `after`: what is drawn from an outline
// goes with it, by its corners, by a drag and by a turn.
function _hollowFollows(layer, after) {
  var set = layer.setLatLngs;
  layer.setLatLngs = function (pts) {
    var got = set.call(this, pts);
    after();
    return got;
  };
}

// A colour half way to black: the edge of a band whose fill is light.
function _hollowInk(colour) {
  return /^#[0-9a-f]{6}$/i.test(colour)
    ? '#' + [1, 3, 5].map(function (i) {
        return Math.round(parseInt(colour.substr(i, 2), 16) / 2).toString(16).padStart(2, '0');
      }).join('')
    : colour;
}

function _tickLayer(group, colour) {
  return L.polyline([], { color: photoEdge(colour), weight: 1.5, opacity: 0.9,
                          interactive: false, pane: 'areasPane' }).addTo(group);
}

// A swale's band, its two sides with their ticks, and `line` itself as the
// stones along its middle. No line goes across its ends: water comes in at one
// and leaves at the other, often into a rain garden.
function dressSwale(group, line, wideM, colour) {
  var edge = _hollowInk(colour);
  var band = L.polygon([], { stroke: false, fillColor: colour, fillOpacity: 0.36,
                             pane: 'areasPane' }).addTo(group);
  var ticks = _tickLayer(group, edge);
  var h = group._hollow = { layers: [band, line, ticks], wideM: wideM, picked: false };
  h.draw = function () {
    var pts = _hollowPairs(line);
    if (pts.length < 2) return;
    var f = _hollowFrame(pts), at = pts.map(f.to), long = 0;
    var edges = stripEdges(at, wideM), each = _hollowEach(), all = edges.slice();
    edges.forEach(function (e) {
      all = all.concat(hollowTicks(e, false, HOLLOW.band * wideM, each));
    });
    for (var i = 1; i < at.length; i++)
      long += Math.hypot(at[i][0] - at[i - 1][0], at[i][1] - at[i - 1][1]);
    h.m2 = long * wideM;
    band.setLatLngs([].concat.apply([], edges).map(f.back));
    ticks.setLatLngs(all.map(function (t) { return t.map(f.back); }));
    // Round stones, as big as a fifth of it, never dots nor boulders.
    var w = Math.max(2.5, Math.min(8, 0.2 * wideM * _hollowPxPerM()));
    line._restStyle.weight = w;
    line.setStyle({ dashArray: '0.1 ' + (1.55 * w).toFixed(1),
                    weight: w + (h.picked ? 2 : 0) });
  };
  h.look = function (picked) {
    h.picked = !!picked;
    ticks.setStyle({ color: picked ? '#fdd835' : photoEdge(edge), weight: picked ? 3 : 1.5,
                     stroke: _outlinesShown || !!picked });
  };
  // The band answers as the line does: a click picks it, a right-click opens
  // its menu, and a plant that stands in it comes first (05j-plants-first.js).
  band.on('click', function (e) {
    if (!toolInHand() && plantAnswers(e)) { L.DomEvent.stop(e); return; }
    line.fire('click', e);
  });
  band.on('contextmenu', function (e) {
    L.DomEvent.stop(e);
    if (!rightClickGivesUp() && !plantAnswers(e)) line.fire('contextmenu', e);
  });
  _hollowFollows(line, function () { h.draw(); layBridges(); });
  h.draw();
  h.look(false);
  return h;
}

// A rain garden's ticks, inside its outline.
function dressDug(group, polygon, colour) {
  var ticks = _tickLayer(group, colour);
  var h = group._hollow = { layers: [ticks], polygon: polygon };
  h.draw = function () {
    var pts = _hollowPairs(polygon);
    if (pts.length < 3) return;
    var f = _hollowFrame(pts), at = pts.map(f.to), twice = 0, round = 0;
    at.forEach(function (p, i) {
      var q = at[(i + 1) % at.length];
      twice += p[0] * q[1] - q[0] * p[1];
      round += Math.hypot(q[0] - p[0], q[1] - p[1]);
    });
    if (twice < 0) at.reverse();                    // the inside on the left
    h.m2 = Math.abs(twice) / 2;
    var deep = Math.min(HOLLOW.mostM, HOLLOW.area * Math.abs(twice) / (round || 1));
    ticks.setLatLngs(hollowTicks(at, true, deep, _hollowEach())
      .map(function (t) { return t.map(f.back); }));
  };
  h.look = function () {
    ticks.setStyle({ color: photoEdge(colour), stroke: _outlinesShown });
  };
  _hollowFollows(polygon, function () { h.draw(); layBridges(); });
  h.draw();
  h.look();
  return h;
}

// Do two outlines ([lat, lng] pairs) lie over one another: does a side of one
// cross a side of the other, or is one of them inside the other?
function _outlinesMeet(a, b) {
  function side(p, q, r) { return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); }
  function inside(p, ring) {
    return ring.reduce(function (c, q, i) {
      var r = ring[(i + 1) % ring.length];
      return (q[1] > p[1]) !== (r[1] > p[1]) &&
        p[0] < (r[0] - q[0]) * (p[1] - q[1]) / (r[1] - q[1]) + q[0] ? !c : c;
    }, false);
  }
  return a.some(function (p, i) {
    var q = a[(i + 1) % a.length];
    return b.some(function (r, j) {
      var s = b[(j + 1) % b.length];
      return side(p, q, r) * side(p, q, s) < 0 && side(r, s, p) * side(r, s, q) < 0;
    });
  }) || inside(a[0], b) || inside(b[0], a);
}

// Every deck: solid where a hollow goes under it, and as see-through as it was
// drawn where none does. `over` is the least m² of what it lies over, for
// orderGround (05j-plants-first.js), which lays the smaller on the larger.
function layBridges() {
  Object.keys(shapeLayers).forEach(function (id) {
    var deck = _getShapePolygon(id), sh = deck && deck._shape;
    if (!sh || !sh.boards) return;
    var ring = _hollowPairs(deck);
    sh.over = Infinity;
    eachHollow(function (h) {
      if (_outlinesMeet(ring, _hollowPairs(h.polygon || h.layers[0])))
        sh.over = Math.min(sh.over, h.m2);
    });
    deck.setStyle({ fillOpacity: sh.over < Infinity ? HOLLOW.boards : sh.fillOpacity });
  });
}

function eachHollow(fn) {
  [hedgerowLayers, shapeLayers].forEach(function (all) {
    Object.keys(all).forEach(function (id) {
      if (all[id] && all[id]._hollow) fn(all[id]._hollow, all[id]);
    });
  });
}

// How near the pointer has to come to a swale's line to be on it (05e-lines.js).
function hollowReachPx(group) {
  return group._hollow && group._hollow.wideM ? group._hollow.wideM / 2 * _hollowPxPerM() + 2 : 0;
}

// From 01-core.js's initMap.
function initHollows() {
  map.on('zoomend', function () { eachHollow(function (h) { h.draw(); }); });
}
