// html/map/11c-label-room.js — the map's labels, given room by rule (V4.30).
//
// Classic script: the shared-global model of html/map/*.js (the header of
// 01-core.js). Nothing runs at load but declarations, so node can load it
// (tests/test_label_room.py); initMap (01-core.js) calls initLabelRoom.
//
// The owner, 18 December 2026, with a picture of the example park's map:
// "The labels are overwhelming." Every drawn area named its middle (22 pieces
// of "Garden court"), every tree and object named itself (155 "Ravine forest
// (LiDAR)"), and every side of the outline gave its length, all at once, at
// every zoom, over each other. And an object's label was a box 0 px wide, so
// its dark background was a small pill beside its words. No setting is added
// (the owner's rule: fewer choices, not more). Each time the zoom or what is
// drawn changes, the labels are given room by five rules:
//   - a label shows where it fits: an area's name inside the area as drawn and
//     no bigger than it (a bed round a corner has the middle of its box outside
//     it, and is named at its widest; V5.13), a side's length on a side long
//     enough to carry it, an
//     object's name on an object as long as its name. An object too small for
//     its name shows its icon, and one too small for its icon shows nothing;
//   - a name is said once in a neighbourhood: one "Garden court" for the
//     pieces close together, on the biggest of them, and one bench's icon for
//     the benches round the fire, as a plan drawing labels one of a kind;
//   - a bed's name does not stand on its flowers (V5.13): where plants are
//     under it, it may cover a tenth of the bed and no more. The example yard's
//     five named beds were half hidden by their own names;
//   - no label covers another: the outline's area first, then its sides, then
//     areas, lines and objects, each kind by the size of what it names. An
//     area's name steps out from under one that came first, on its own ground
//     (V5.13: the outline's area lay on a house's name, and the house had none);
//   - the pin and the numbers of a scan under review stand over the labels and
//     have their room first (V5.13): the outline's area steps out from under
//     the pin, an area's name as far as its own ground goes, and any other
//     name there waits. The pin stood on the "389 m²" of every house lot;
//   - every name stays a pointer away, in the tooltip of what it names, and a
//     side's length comes back on a closer zoom.
// The layout is worked out in the map's layer pixels, so a pan changes nothing.

    var LABEL_REACH_PX = 280;   // a name is said once within this
    var LABEL_ICON_PX = 14;     // an object this wide on screen shows its icon
    var LABEL_GAP_PX = 2;       // kept between two labels
    var LABEL_ASIDE_PX = 90;    // the farthest a label steps from under the pin
    var LABEL_ON_PLANTS = 0.1;  // of a planted area, what its name may cover
    var _LABEL_RANK = { lot: 0, edge: 1, area: 2, line: 3, object: 4 };
    var _labelRoomQueued = null;  // the frame, and the timer in case none is drawn
    var _labelRoomLast = '';    // what the last pass showed, to tell a change

    // The shortest way, across or along, that takes a label out from under
    // what stands over the map (`taken`, boxes in pixels): [dx, dy] in whole
    // pixels, or [0, 0] where nothing covers it or no way that short is clear.
    // A label with a ring stays inside it, corners and all.
    function labelAside(it, taken, gap) {
      var w = it.w / 2 + gap, h = it.h / 2 + gap, ways = [];
      function clear(way) {
        var x = it.x + way[0], y = it.y + way[1];
        return taken.every(function (b) {
          return x + w <= b[0] || b[2] <= x - w || y + h <= b[1] || b[3] <= y - h;
        });
      }
      if (clear([0, 0])) return [0, 0];
      taken.forEach(function (b) {
        ways.push([0, Math.ceil(b[3] + h - it.y)], [0, Math.floor(b[1] - h - it.y)],
                  [Math.ceil(b[2] + w - it.x), 0], [Math.floor(b[0] - w - it.x), 0]);
      });
      function far(way) { return Math.abs(way[0] + way[1]); }
      function atHome(way) {
        return !it.ring || [[-1, -1], [1, -1], [1, 1], [-1, 1]].every(function (c) {
          return _roomInside({ x: it.x + way[0] + c[0] * it.w / 2,
                               y: it.y + way[1] + c[1] * it.h / 2 }, it.ring);
        });
      }
      ways = ways.filter(function (way) {
        return far(way) <= LABEL_ASIDE_PX && clear(way) && atHome(way);
      });
      ways.sort(function (a, b) { return far(a) - far(b); });
      return ways[0] || [0, 0];
    }

    // Which labels show, and how. `items`, one per label: {kind, text, x, y,
    // w, h, size}, x/y the label's centre and w/h its box in pixels, size what
    // orders it within its kind (what it names, on screen), and what it must
    // fit: an area's box (bw, bh) and whether the label's centre is inside the
    // area (inside); a side's or a line's length, or an object's longer side
    // (span); and an object's icon alone (iw, ih). An area's size is its area
    // on screen, which its label may not exceed. `opts.taken`: the boxes no
    // label may lie under; `opts.plants`: where each plant stands, [x, y].
    // Returns a word per item, in its order: 'name', 'icon' or 'none', and
    // leaves in each item how far it steps (aside).
    function labelRoom(items, opts) {
      opts = opts || {};
      var reach = opts.reachPx || LABEL_REACH_PX;
      var iconPx = opts.iconPx || LABEL_ICON_PX;
      var gap = opts.gapPx === undefined ? LABEL_GAP_PX : opts.gapPx;
      var order = items.map(function (it, i) { return i; });
      order.sort(function (a, b) {
        var ka = _LABEL_RANK[items[a].kind], kb = _LABEL_RANK[items[b].kind];
        if (ka !== kb) return ka - kb;
        return (items[b].size || 0) - (items[a].size || 0) || a - b;
      });
      var out = items.map(function () { return 'none'; });
      var taken = opts.taken || [], boxes = taken.slice(), said = {};
      items.forEach(function (it) {
        it.aside = it.kind === 'lot' || it.kind === 'area' ? labelAside(it, taken, gap) : [0, 0];
      });
      function box(it, w, h) {
        var x = it.x + it.aside[0], y = it.y + it.aside[1];
        return [x - w / 2 - gap, y - h / 2 - gap, x + w / 2 + gap, y + h / 2 + gap];
      }
      function free(b) {
        for (var i = 0; i < boxes.length; i++) {
          var o = boxes[i];
          if (b[0] < o[2] && o[0] < b[2] && b[1] < o[3] && o[1] < b[3]) return false;
        }
        return true;
      }
      function saidNear(it) {
        var seen = said[it.text] || [];
        for (var i = 0; i < seen.length; i++) {
          if (Math.hypot(seen[i][0] - it.x, seen[i][1] - it.y) < reach) return true;
        }
        return false;
      }
      function fits(it) {
        if (it.kind === 'lot') return true;
        if (it.kind === 'edge') return it.span >= 1.6 * it.w;
        if (it.kind === 'area') {
          return !!it.inside && it.w <= it.bw && it.h <= it.bh && it.w * it.h <= it.size
            && (it.room === undefined || it.h <= 2 * it.room);
        }
        return it.span >= it.w;                 // a line, or an object, as long as its name
      }
      function hidesPlants(it, b) {
        return it.kind === 'area' && it.w * it.h > LABEL_ON_PLANTS * it.size
          && (opts.plants || []).some(function (p) {
            return b[0] < p[0] && p[0] < b[2] && b[1] < p[1] && p[1] < b[3];
          });
      }
      function show(i, b, how) {
        var it = items[i];
        boxes.push(b);
        if (it.kind !== 'lot' && it.kind !== 'edge') {
          (said[it.text] = said[it.text] || []).push([it.x, it.y]);
        }
        out[i] = how;
      }
      order.forEach(function (i) {
        var it = items[i];
        var named = it.kind !== 'lot' && it.kind !== 'edge';
        if (named && saidNear(it)) return;
        var b = box(it, it.w, it.h);
        if (it.kind === 'area' && fits(it) && !free(b)) {
          it.aside = labelAside(it, boxes.filter(function (o) {      // those it may meet
            return Math.max(o[0] - it.x, it.x - o[2]) < LABEL_ASIDE_PX + it.w
              && Math.max(o[1] - it.y, it.y - o[3]) < LABEL_ASIDE_PX + it.h;
          }), gap);
          b = box(it, it.w, it.h);
        }
        if (fits(it) && free(b) && !hidesPlants(it, b)) { show(i, b, 'name'); return; }
        if (it.kind === 'object' && it.iw && it.span >= iconPx) {
          var ib = box(it, it.iw, it.ih);
          if (free(ib)) show(i, ib, 'icon');
        }
      });
      return out;
    }

    // A point inside a ring, both in pixels.
    function _roomInside(p, ring) {
      var inside = false;
      for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        var a = ring[i], b = ring[j];
        if ((a.y > p.y) !== (b.y > p.y)
            && p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x) inside = !inside;
      }
      return inside;
    }

    // How far a point is from a ring's nearest edge, both in one measure.
    function _roomClear(p, ring) {
      var best = Infinity;
      for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        var a = ring[j], dx = ring[i].x - a.x, dy = ring[i].y - a.y;
        var t = ((p.x - a.x) * dx + (p.y - a.y) * dy) / (dx * dx + dy * dy || 1);
        t = Math.max(0, Math.min(1, t));
        best = Math.min(best, Math.hypot(p.x - a.x - t * dx, p.y - a.y - t * dy));
      }
      return best;
    }

    // The place in an area farthest from its edges, [lat, lng], where its name
    // goes when the middle of its box is not on it. Looked for on a grid over
    // the box and then twice more round the best place found.
    function areaSpot(points) {
      var k = Math.cos(points[0][0] * Math.PI / 180);
      var ring = points.map(function (p) { return { x: p[1] * k, y: p[0] }; });
      var xs = ring.map(function (p) { return p.x; }), ys = ring.map(function (p) { return p.y; });
      var x0 = Math.min.apply(null, xs), y0 = Math.min.apply(null, ys);
      var w = Math.max.apply(null, xs) - x0, h = Math.max.apply(null, ys) - y0;
      var best = null;
      for (var pass = 0; pass < 3; pass++) {
        for (var i = 0; i <= 20; i++) {
          for (var j = 0; j <= 20; j++) {
            var p = { x: x0 + w * i / 20, y: y0 + h * j / 20 };
            if (!_roomInside(p, ring)) continue;
            p.clear = _roomClear(p, ring);
            if (!best || p.clear > best.clear) best = p;
          }
        }
        if (!best) return null;
        w /= 8; h /= 8; x0 = best.x - w / 2; y0 = best.y - h / 2;
      }
      return [best.y, best.x / k];
    }

    // An area whose outline was dragged: its name goes back to the middle, and
    // from there to where it fits (02b-shape-edit.js). It had stayed behind.
    function nameTheAreaAgain(id, poly) {
      shapeLayers[id].eachLayer(function (l) {
        if (!_roomIsLabel(l, 'shape-label')) return;
        l._atSpot = false;
        l.setLatLng(poly.getBounds().getCenter());
      });
      scheduleLabelRoom();
    }

    function _roomIsLabel(l, cls) {
      var icon = l instanceof L.Marker && l.options.icon;
      return !!icon && (' ' + (icon.options.className || '') + ' ').indexOf(' ' + cls + ' ') >= 0;
    }

    // Pixels to the metre here, at this zoom (project, not latLngToLayerPoint,
    // which rounds to the pixel: at zoom 18 a metre is 2.8 px).
    function _roomPxPerM(ll) {
      var z = map.getZoom();
      return Math.abs(map.project(ll, z).y - map.project([ll.lat + 1 / 111320, ll.lng], z).y);
    }

    function _roomFirstRing(layer) {
      var r = layer.getLatLngs();
      while (r.length && Array.isArray(r[0])) r = r[0];
      return r.map(function (ll) { return map.latLngToLayerPoint(ll); });
    }

    // Every label the rules give room to, with what it names: the outline's
    // area and sides (02-boundary.js), each drawn area's name (05-features.js),
    // each line's (05b-yard.js) and each object's and tree's (05-features.js).
    function _labelRoomItems() {
      var items = [];
      function add(m, it) {
        if (!m || !map.hasLayer(m)) return;
        var el = m.getElement && m.getElement();
        if (!el) return;
        el.classList.add('pd-room');          // sized to its words (map.html)
        if (!m._roomMoves) {                  // a drag or a turn moves it in place
          m._roomMoves = true;
          m.on('move', scheduleLabelRoom);
        }
        var p = map.latLngToLayerPoint(m.getLatLng());
        it.el = el; it.x = p.x; it.y = p.y;
        items.push(it);
      }
      boundaries.forEach(function (b) {
        if (b.areaLabel) add(b.areaLabel, { kind: 'lot', size: 1 });
        if (!b.labelsLayer) return;
        var pts = b.points || [];
        b.labelsLayer.eachLayer(function (m) {
          var ll = m.getLatLng(), span = 0;
          for (var i = 0; i < pts.length; i++) {
            var a = pts[i], c = pts[(i + 1) % pts.length];
            if (Math.abs((a[0] + c[0]) / 2 - ll.lat) < 1e-9
                && Math.abs((a[1] + c[1]) / 2 - ll.lng) < 1e-9) {
              span = map.latLngToLayerPoint(a).distanceTo(map.latLngToLayerPoint(c));
              break;
            }
          }
          add(m, { kind: 'edge', size: span, span: span });
        });
      });
      Object.keys(shapeLayers).forEach(function (id) {
        var poly = null, label = null;
        shapeLayers[id].eachLayer(function (l) {
          if (l._shape) poly = l;
          else if (_roomIsLabel(l, 'shape-label')) label = l;
        });
        if (!poly || !label) return;
        var ring = _roomFirstRing(poly);
        if (ring.length < 3) return;
        var xs = ring.map(function (p) { return p.x; }), ys = ring.map(function (p) { return p.y; });
        var k = _roomPxPerM(label.getLatLng());
        // (A tree's crown off a survey has a long name nobody gave it: that one
        // still waits for a middle of its own.)
        if (poly._shape.casterKind !== 'tree'
            && !_roomInside(map.latLngToLayerPoint(label.getLatLng()), ring)) {
          var spot = areaSpot(poly._shape.points);
          if (spot) { label.setLatLng(spot); label._atSpot = true; }
        }
        var at = map.latLngToLayerPoint(label.getLatLng());
        add(label, { kind: 'area', size: (poly._shape.areaM2 || 0) * k * k,
                     bw: Math.max.apply(null, xs) - Math.min.apply(null, xs),
                     bh: Math.max.apply(null, ys) - Math.min.apply(null, ys), ring: ring,
                     inside: _roomInside(at, ring),
                     room: label._atSpot ? _roomClear(at, ring) : undefined });
      });
      Object.keys(hedgerowLayers).forEach(function (id) {
        var line = hedgerowLayers[id]._lineMain, label = null;   // 05b-yard.js
        hedgerowLayers[id].eachLayer(function (l) {
          if (_roomIsLabel(l, 'hedgerow-label')) label = l;
        });
        if (!line || !label) return;
        var pts = _roomFirstRing(line), span = 0;
        for (var i = 1; i < pts.length; i++) span += pts[i - 1].distanceTo(pts[i]);
        add(label, { kind: 'line', size: span, span: span });
      });
      Object.keys(structureMarkers).forEach(function (id) {
        var main = null, label = null;
        structureMarkers[id].eachLayer(function (l) {
          if (l._struct) main = l;
          else if (_roomIsLabel(l, 'structure-label')) label = l;
        });
        if (!main || !label) return;
        var s = main._struct, k = _roomPxPerM(label.getLatLng());
        var len = Math.max(+s.sizeM || 0, +s.widthM || 0) * k;
        add(label, { kind: 'object', size: len * (+s.widthM || +s.sizeM || 0) * k, span: len });
      });
      return items;
    }

    // What stands over the labels: the pin (06-overlays.js), and the numbers
    // of a scan under review (14-scan-review.js).
    function _labelRoomTaken() {
      var over = [];
      if (typeof sitePinMarker !== 'undefined' && sitePinMarker) over.push(sitePinMarker);
      if (typeof _scanTags !== 'undefined') {
        Object.keys(_scanTags).forEach(function (n) { over.push(_scanTags[n]); });
      }
      return over.filter(function (m) { return map.hasLayer(m); }).map(function (m) {
        if (!m._roomMoves) {
          m._roomMoves = true;
          m.on('move', scheduleLabelRoom);
        }
        var icon = m.options.icon.options, p = map.latLngToLayerPoint(m.getLatLng());
        var x = p.x - icon.iconAnchor[0], y = p.y - icon.iconAnchor[1];
        return [x, y, x + icon.iconSize[0], y + icon.iconSize[1]];
      });
    }

    // Where every plant on the map stands, while the plants are shown.
    function _labelRoomPlants() {
      if (!map.hasLayer(plantLayerGroup)) return [];
      return Object.keys(plantMarkers).map(function (id) {
        var p = map.latLngToLayerPoint(plantMarkers[id].getLatLng());
        return [p.x, p.y];
      });
    }

    // Each label's box, measured once, while it is shown, and again only when
    // its words change: a label's size in pixels does not change with the zoom.
    function _labelRoomMeasure(items) {
      var fresh = items.filter(function (it) { return it.el._roomKey !== it.el.innerHTML; });
      fresh.forEach(function (it) {
        it.el.style.display = '';
        it.el.classList.remove('label-icon-only');
      });
      fresh.forEach(function (it) {                // one layout for them all
        var icon = it.el.querySelector('.struct-icon');
        it.el._roomKey = it.el.innerHTML;
        it.el._roomBox = [it.el.offsetWidth, it.el.offsetHeight,
                          icon ? icon.offsetWidth + 4 : 0, icon ? icon.offsetHeight + 2 : 0];
      });
      items.forEach(function (it) {
        var b = it.el._roomBox;
        it.w = b[0]; it.h = b[1]; it.iw = b[2]; it.ih = b[3];
        it.text = it.el.textContent;
      });
    }

    // Give every label its room now. Hidden with display:none, so the species
    // numbers, which keep clear of the labels on screen (13-species-numbers.js),
    // see only the labels shown. Says whether anything changed.
    function layoutLabels() {
      if (!map) return false;
      var items = _labelRoomItems();
      _labelRoomMeasure(items);
      var how = labelRoom(items, { taken: _labelRoomTaken(), plants: _labelRoomPlants() });
      items.forEach(function (it, i) {
        it.el.style.display = how[i] === 'none' ? 'none' : '';
        it.el.classList.toggle('label-icon-only', how[i] === 'icon');
        it.el.style.translate = it.aside[0] || it.aside[1]
          ? 'calc(-50% + ' + it.aside[0] + 'px) calc(-50% + ' + it.aside[1] + 'px)' : '';
      });
      var now = items.map(function (it, i) { return how[i] + it.aside; }).join(' ');
      if (now === _labelRoomLast) return false;
      _labelRoomLast = now;
      return true;
    }

    // Lay them out again before the next frame is drawn: a label drawn, taken
    // away, moved or given a new icon (a tree switched between evergreen and
    // deciduous, 05-features.js) gets its room before anyone sees it. A burst
    // (a design opened, a boundary's side lengths on every frame of a drag) is
    // one pass. A page drawing no frames (hidden, or a headless test) has the
    // timer.
    function scheduleLabelRoom() {
      if (_labelRoomQueued) return;
      _labelRoomQueued = [requestAnimationFrame(_labelRoomFrame),
                          setTimeout(_labelRoomFrame, 100)];
    }

    function _labelRoomFrame() {
      if (!_labelRoomQueued) return;
      cancelAnimationFrame(_labelRoomQueued[0]);
      clearTimeout(_labelRoomQueued[1]);
      _labelRoomQueued = null;
      if (layoutLabels() && typeof _refitSpeciesNumbers === 'function') _refitSpeciesNumbers();
    }

    // From initMap (01-core.js), before the legend: a zoom gives the labels
    // their room first, then initLegend's zoomend lays the species numbers out
    // round them. A marker drawn or taken away is a label, or may be: not the
    // species numbers' own, and not a tooltip or a popup. What is drawn on the
    // canvas is a plant.
    function initLabelRoom() {
      map.on('zoomend', layoutLabels);
      map.on('layeradd layerremove', function (e) {
        var l = e.layer;
        if ((l instanceof L.Marker && !l._spLegendOwn)
            || (l.options && l.options.renderer === canvasRenderer)) scheduleLabelRoom();
      });
    }
