// html/map/05f-yardpatterns.js — several yard things put down at once
// (V3.82, F290).
//
// The owner: "place multiple, like a row of raised beds ... Or a fill area of
// bee logs. Basically, bring over the placement options from plants." The Yard
// tab hands an object (structure mode) or an area placed as a rectangle or a
// circle (shape mode) a `pattern`: { kind: row | grid | circle, gap_m, turn },
// and for a circle `arc: 'half'` (V4.37, F375): half way round, its middle
// toward the second click.
// The first click sets an anchor; until the second, every footprint the
// pattern would put down follows the cursor; the second click sends them to
// Python in one call (bridge.onYardPatternPlaced), which adds them as one undo
// step and one group (src/yard_pattern_flow.py). Fill an area is drawn with
// the fill tool and laid out in Python (src/yard_patterns.py).
//
// The layout is pure (yardPatternLayout): node runs it in
// tests/test_yard_patterns.py. A classic script like its neighbours, loaded
// after 05c-areas.js, whose areaOutline it uses, and 05b-yard.js's
// _structureCorners.

    var YARD_PATTERN_MAX = 300;
    var _yardAnchor = null, _yardPreview = null, _yardKey = '';

    function _yardRound(shape) {
      return shape === 'circle' || shape === 'ellipse' || shape === 'spiral' ||
        shape === 'keyhole';
    }

    // One thing's footprint in metres: `len` north-south (along its bearing),
    // `wid` across, or `round` `len` wide. The map draws an object `size_m`
    // north-south by `width_m` (05-features.js) and an area by its place sizes.
    function yardFootprint(def, isArea) {
      if (isArea) {
        if (def.place === 'circle') {
          var a = +def.place_across_m || 3;
          // A half circle fills a box half as long as it is wide (05c).
          if (def.place_half) return { len: a / 2, wid: a, round: false,
                                       half: true };
          return { len: a, wid: a, round: true };
        }
        return { len: +def.place_length_m || 3, wid: +def.place_width_m || 2,
                 round: false };
      }
      var s = +def.size_m || 1;
      if (_yardRound(def.shape)) return { len: s, wid: s, round: true };
      return { len: s, wid: +def.width_m || s, round: false };
    }

    // Where a pattern puts its things: [{lat, lng, bearing}], bearing
    // clockwise from north (a rectangle's long side). `a` and `b` are the two
    // clicks ([lat, lng]); `fp` a footprint; `turn` 'along' (each long side
    // along the row, or the ring) or 'across'. `arc` 'half' makes a circle
    // half of one: from a quarter turn left of the second click to a quarter
    // turn right of it, a thing at each end. Pure.
    function yardPatternLayout(kind, a, b, fp, gapM, turn, arc) {
      var gap = Math.max(0, +gapM || 0);
      var ky = 111320, kx = 111320 * Math.cos(a[0] * Math.PI / 180);
      var dE = (b[1] - a[1]) * kx, dN = (b[0] - a[0]) * ky;
      var along = turn !== 'across', out = [];
      function at(e, n, bearing) {
        out.push({ lat: a[0] + n / ky, lng: a[1] + e / kx,
                   bearing: ((bearing % 360) + 360) % 360 });
      }
      if (kind === 'row') {
        var dist = Math.sqrt(dE * dE + dN * dN);
        var rowB = Math.atan2(dE, dN) * 180 / Math.PI;
        var ext = fp.round ? fp.len : (along ? fp.len : fp.wid);
        var step = ext + gap, n = Math.floor(dist / step + 1e-9) + 1;
        n = Math.max(1, Math.min(n, YARD_PATTERN_MAX));
        var ue = dist ? dE / dist : 0, un = dist ? dN / dist : 1;
        for (var i = 0; i < n; i++)
          at(ue * step * i, un * step * i, fp.round ? 0 :
             (along ? rowB : rowB + 90));
      } else if (kind === 'grid') {
        var stepN = fp.len + gap, stepE = fp.wid + gap;
        var nN = Math.floor(Math.abs(dN) / stepN + 1e-9) + 1;
        var nE = Math.floor(Math.abs(dE) / stepE + 1e-9) + 1;
        var sN = dN < 0 ? -1 : 1, sE = dE < 0 ? -1 : 1;
        for (var r = 0; r < nN; r++)
          for (var c = 0; c < nE; c++)
            if (out.length < YARD_PATTERN_MAX)
              at(sE * stepE * c, sN * stepN * r, 0);
      } else if (kind === 'circle') {
        var rad = Math.sqrt(dE * dE + dN * dN);
        var tExt = fp.round ? fp.len : (along ? fp.len : fp.wid);
        var isHalf = arc === 'half', face = Math.atan2(dE, dN);
        var m = rad <= 0 ? 1 : isHalf
          ? Math.floor(Math.PI * rad / (tExt + gap) + 1e-9) + 1
          : Math.floor(2 * Math.PI * rad / (tExt + gap));
        m = Math.max(1, Math.min(m, YARD_PATTERN_MAX));
        for (var k = 0; k < m; k++) {
          var th = !isHalf ? 2 * Math.PI * k / m
            : face + (m > 1 ? Math.PI * (k / (m - 1) - 0.5) : 0);
          var deg = th * 180 / Math.PI;
          at(rad * Math.sin(th), rad * Math.cos(th), fp.round ? 0 :
             (along ? deg + 90 : deg));
        }
      }
      return out;
    }

    // What is being laid out now, or null: an object or an area placed whole,
    // with a row, a grid or a circle chosen on the Yard tab.
    function _yardSpec() {
      var def = null, isArea = false;
      if (currentMode === 'structure' && currentStructure) def = currentStructure;
      else if (currentMode === 'shape' && currentShape &&
               (currentShape.place === 'rectangle' ||
                currentShape.place === 'circle')) {
        def = currentShape; isArea = true;
      }
      var pat = def && def.pattern;
      if (!pat || ['row', 'grid', 'circle'].indexOf(pat.kind) < 0) return null;
      return { def: def, isArea: isArea, kind: pat.kind, gap: +pat.gap_m || 0,
               turn: pat.turn || 'along', arc: pat.arc || '',
               fp: yardFootprint(def, isArea) };
    }

    function _yardClear() {
      if (_yardPreview) { map.removeLayer(_yardPreview); _yardPreview = null; }
    }

    function _yardSpecKey(s) {
      return s ? [s.isArea, s.def.id || s.def.kind, s.kind, s.gap, s.turn,
                  s.arc, s.fp.len, s.fp.wid].join('|') : '';
    }

    function _yardDraw(spec, items, cursor) {
      _yardClear();
      var colour = (spec.isArea ? spec.def.stroke_color : spec.def.color) ||
        '#2e7d32';
      var g = L.layerGroup();
      items.forEach(function(it) {
        var style = { color: colour, weight: 2, dashArray: '4 4',
                      interactive: false, fillColor: colour, fillOpacity: 0.15 };
        if (spec.fp.round)
          L.circle([it.lat, it.lng], Object.assign({ radius: spec.fp.len / 2 },
                                                   style)).addTo(g);
        else if (spec.fp.half)
          L.polygon(halfCircleOutline(it.lat, it.lng, spec.fp.wid, it.bearing),
                    style).addTo(g);
        else
          L.polygon(_structureCorners(it.lat, it.lng, spec.fp.len, spec.fp.wid,
                                      it.bearing), style).addTo(g);
      });
      if (cursor) L.tooltip({ permanent: true, direction: 'right',
                              offset: [10, 0], className: 'measure-label',
                              opacity: 0.9 })
        .setContent(items.length + (items.length === 1 ? ' piece' : ' pieces'))
        .setLatLng(cursor).addTo(g);
      g.addTo(map);
      _yardPreview = g;
    }

    // The mouse moved (05c's updateAreaGhost asks first). Returns whether a
    // pattern is being laid out, so the single ghost stands down.
    function updateYardPattern(latlng) {
      var spec = _yardSpec(), key = _yardSpecKey(spec);
      if (key !== _yardKey) { _yardKey = key; _yardAnchor = null; _yardClear(); }
      if (!spec || !_yardAnchor) return false;
      _yardDraw(spec, yardPatternLayout(spec.kind, _yardAnchor,
                                        [latlng.lat, latlng.lng], spec.fp,
                                        spec.gap, spec.turn, spec.arc), latlng);
      return true;
    }

    // A click while a pattern is chosen (01-core.js for an object, 05c for an
    // area): the first sets the anchor, the second puts the lot down.
    // Returns whether it was taken.
    function yardPatternClick(lat, lng) {
      var spec = _yardSpec();
      if (!spec) return false;
      _yardKey = _yardSpecKey(spec);
      if (!_yardAnchor) { _yardAnchor = [lat, lng]; return true; }
      if (haversineMeters(_yardAnchor, [lat, lng]) < 0.5) return true;
      var items = yardPatternLayout(spec.kind, _yardAnchor, [lat, lng],
                                    spec.fp, spec.gap, spec.turn, spec.arc);
      _yardAnchor = null;
      _yardClear();
      if (items.length && bridge && bridge.onYardPatternPlaced) {
        var d = spec.def;
        bridge.onYardPatternPlaced(JSON.stringify({
          what: spec.isArea ? 'area' : 'object', id: d.id || '',
          name: d.name || '', size_m: d.size_m || 0, width_m: d.width_m || 0,
          items: items }));
      }
      return true;
    }
