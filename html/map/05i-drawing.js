// html/map/05i-drawing.js — what every tool that draws corner by corner shares
// (V5.13, F436).
//
// The yard's outline (02-boundary.js), an area and a fill (05-features.js), a
// line (05b-yard.js) and a contour (06-overlays.js) each had an elastic line of
// their own. Each took it off the map and made a new one at every move of the
// mouse, and each took clicks: so what lay under a press was gone before the
// release, and then a browser sends no click. A hand that moved one pixel
// between the two lost the corner. Measured on this page, with seven corners
// each: a bed kept 3, a fill 3, an outline 4, a fence 4, and a closing
// double-click failed every other time. So what is drawn while drawing is here,
// once, by two rules: **it is moved, never made anew, and it takes no clicks.**
//
// Beside the pointer stand the length of the side being drawn and what it makes
// so far (an area's square metres, a line's whole length), and how to finish.
// They were said once the outline was closed, so a person with a tape measure
// or a lot plan could not aim. Python hears how many corners are down
// (bridge.onCornersDown), so Ctrl+Z takes back the last one, and not the last
// thing finished while the wrong corner stayed (src/drawing_flow.py).
//
// A classic script like its neighbours (01-core.js): the four tools' points are
// globals of theirs, and drawnCorners() says whose turn it is.

    var _DRAW_FINISH_PX = 12;      // this close to the first corner closes it
    var _DOUBLE_PRESS_MS = 400;    // a second press this soon is a double-click's
    var _SPENT_MS = 700;           // and one this soon after a finish is spent

    var _drawnLine = null, _elastic = null, _drawAt = null;
    var _cornersTold = 0, _pressAt = 0, _finishedAt = 0;
    var _toolClick = null;         // the click a tool used last (01-core.js)

    // The corners down in the tool in hand, or null when it draws none.
    function drawnCorners() {
      if (currentMode === 'boundary') return polygonPoints;
      if (currentMode === 'hedgerow') return hedgerowPoints;
      if (currentMode === 'contour') return contourPoints;
      if (currentMode === 'fill' ||
          (currentMode === 'shape' && !_placingArea())) return shapePoints;
      return null;                 // a rectangle or a circle goes down whole (05c)
    }

    // How the tool in hand draws: its colour, its width, whether it closes.
    function _drawLook() {
      if (currentMode === 'boundary') return { colour: '#66bb6a', weight: 2, closes: true };
      if (currentMode === 'hedgerow')
        return { colour: (currentHedgerow || {}).color || '#4caf50', weight: 3, closes: false };
      if (currentMode === 'contour')
        return { colour: (currentContour || {}).color || '#795548', weight: 2, closes: false };
      return { colour: (currentShape || {}).stroke_color || '#2e7d32', weight: 2, closes: true };
    }

    function _moveLine(line, pts, look) {
      if (line) { line.setStyle(look); line.setLatLngs(pts); return line; }
      return L.polyline(pts, Object.assign({ interactive: false }, look)).addTo(map);
    }

    // Within `px` of each other on the screen: in pixels, because a distance in
    // metres is another gesture at every zoom.
    function _nearPx(pt, lat, lng, px) {
      var a = map.latLngToContainerPoint(L.latLng(pt));
      var b = map.latLngToContainerPoint(L.latLng(lat, lng));
      return Math.hypot(a.x - b.x, a.y - b.y) < (px || _DRAW_FINISH_PX);
    }

    // Whether this press is the second of a double-click, which finishes what
    // is drawn by itself (onMapDblClick, 01-core.js). Ask once a press.
    function quickPress() {
      var now = Date.now(), quick = now - _pressAt < _DOUBLE_PRESS_MS;
      _pressAt = now;
      return quick;
    }

    // A corner went down, or was taken back: the dots, and the line through
    // them. The first of an area is larger: a click there closes it.
    function showCorners() {
      var pts = drawnCorners() || [], look = _drawLook();
      drawnItems.clearLayers();
      pts.forEach(function (p, i) {
        var first = !i && look.closes;
        L.circleMarker(p, {
          interactive: false, radius: first ? 7 : 4, color: look.colour,
          fillColor: look.colour, fillOpacity: first ? 0.45 : 1
        }).addTo(drawnItems);
      });
      if (_drawnLine || pts.length) _drawnLine = _moveLine(_drawnLine, pts, {
        color: look.colour, weight: look.weight, opacity: 0.9, dashArray: '6 4' });
      elasticTo(_drawAt);
      _tellCorners();
    }

    // From the last corner to the pointer, and, for an area, back to the first.
    function elasticTo(latlng) {
      var pts = drawnCorners(), look = _drawLook();
      _drawAt = latlng || null;
      if (!pts || !latlng) { _hideElastic(); return; }
      var at = [latlng.lat, latlng.lng];
      if (pts.length) {
        var through = [pts[pts.length - 1], at];
        if (look.closes && pts.length >= 2) through.push(pts[0]);
        _elastic = _moveLine(_elastic, through, {
          color: look.colour, weight: look.weight, opacity: 0.55, dashArray: '4 4' });
      } else if (_elastic) {
        _elastic.setLatLngs([]);
      }
      var closing = look.closes && pts.length >= 3 && _nearPx(pts[0], at[0], at[1]);
      _sayBeside(latlng, drawingWords(pts, at, look.closes, closing));
    }

    function _hideElastic() {
      if (_elastic) _elastic.setLatLngs([]);
      var el = document.getElementById('sp-draw-say');
      if (el) el.style.display = 'none';
    }

    function _metres(m) {          // kilometres: somebody has yet to zoom in
      return m < 1000 ? m.toFixed(1) + ' m' : (m / 1000).toFixed(1) + ' km';
    }

    // What stands beside the pointer: what is being measured, and what the next
    // click does. Pure, so node runs it.
    function drawingWords(pts, at, closes, closing) {
      var n = pts.length;
      if (!n) return { says: '', hint: closes ? 'Click the first corner' : 'Click where it starts' };
      if (closing) return { says: _fmtArea(calcPolygonAreaM2(pts)), hint: 'Click to finish' };
      var side = haversineMeters(pts[n - 1], at);
      var says = side < 0.05 ? [] : [_metres(side)];      // on the corner itself
      if (closes) {
        var area = calcPolygonAreaM2(pts.concat([at]));
        if (n >= 2 && area >= 0.05 && side < 1000) says.push(_fmtArea(area));
        return { says: says.join(' · '), hint: n >= 3 ? 'Click the first corner to finish' : '' };
      }
      for (var i = 1; i < n; i++) side += haversineMeters(pts[i - 1], pts[i]);
      if (n >= 2) says.push(_metres(side) + ' in all');
      return { says: says.join(' · '), hint: n >= 2 ? 'Double-click to finish' : '' };
    }

    // Right of the pointer and under it, or on its other side at an edge.
    function _sayBeside(latlng, words) {
      var el = document.getElementById('sp-draw-say');
      if (!el) {
        el = document.createElement('div');
        el.id = 'sp-draw-say';
        el.setAttribute('aria-hidden', 'true');      // the status line says it
        el.appendChild(document.createElement('b'));
        el.appendChild(document.createElement('span'));
        map.getContainer().appendChild(el);
      }
      el.firstChild.textContent = words.says;
      el.lastChild.textContent = words.hint;
      el.style.display = words.says || words.hint ? 'block' : 'none';
      var p = map.latLngToContainerPoint(latlng), size = map.getSize();
      var x = p.x + 16, y = p.y + 20;
      if (x + el.offsetWidth > size.x - 6) x = p.x - 16 - el.offsetWidth;
      if (y + el.offsetHeight > size.y - 6) y = p.y - 14 - el.offsetHeight;
      el.style.transform = 'translate(' + Math.round(x) + 'px,' + Math.round(y) + 'px)';
    }

    // Ctrl+Z while corners are down takes back the last one (Python asks, for
    // the key is the window's). Returns whether there was one.
    function takeBackCorner() {
      var pts = drawnCorners();
      if (!pts || !pts.length) return false;
      pts.pop();
      showCorners();
      return true;
    }

    // Finished, given up, or another tool taken: nothing half drawn stays.
    function dropDrawing() {
      polygonPoints = []; shapePoints = []; hedgerowPoints = []; contourPoints = [];
      if (_drawnLine) { map.removeLayer(_drawnLine); _drawnLine = null; }
      if (_elastic) { map.removeLayer(_elastic); _elastic = null; }
      _hideElastic();
      if (drawnItems) drawnItems.clearLayers();
      _tellCorners();
    }

    // The same tool armed again while corners are down goes on with them: its
    // form was changed, or its button pressed twice. The Draw button had thrown
    // the corners away without a word.
    function sameToolAgain(wasMode, was, mode, data) {
      if (wasMode !== mode) return false;
      if (mode === 'boundary' || mode === 'fill') return true;
      function which(c) {
        c = c || {};
        return [c.kind || '', c.shape_type || '', c.style || '', c.place || ''].join('|');
      }
      return (mode === 'shape' || mode === 'hedgerow') && !!was && !!data
        && which(was) === which(data);
    }

    function _tellCorners() {
      var pts = drawnCorners(), n = pts ? pts.length : 0;
      if (n === _cornersTold) return;
      _cornersTold = n;
      if (bridge && bridge.onCornersDown) bridge.onCornersDown(n);
    }

    // A click finished it. It is often the first of two, for people double-click
    // the first corner as well: the second would open what was just drawn for
    // editing, and the double-click zoom the map. Both belong to the first.
    function finishedByClick() { _finishedAt = Date.now(); }

    function _spent(ev) {
      if (Date.now() - _finishedAt < _SPENT_MS && ev.detail >= 2) {
        ev.stopPropagation();
        ev.preventDefault();
      }
    }

    // Called once, when the map is made (initMap, 01-core.js).
    function initDrawing() {
      var box = map.getContainer();
      box.addEventListener('click', _spent, true);
      box.addEventListener('dblclick', _spent, true);
      map.on('mouseout', function () { elasticTo(null); });
      // Leaflet takes a press that slipped 3 pixels for a drag of the map, and
      // then sends no click. It may slip 5, as on whatever lies there
      // (heldFrom, 04b-move.js), and with a tool in hand 8.
      var drag = map.dragging && map.dragging._draggable;
      if (drag) drag.options = Object.create(drag.options, {
        clickTolerance: { get: function () { return currentMode === 'none' ? 5 : 8; } } });
    }

    // Another design is on the map: a rectangle starts square to it again
    // (the turn R gave the last yard's house was kept, V5.13).
    function forgetLastDesign() {
      _areaBearing = 0;
    }
