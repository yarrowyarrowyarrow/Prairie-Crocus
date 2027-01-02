// html/map/04-tools.js — canvas renderer, geometry utilities, snap-to-grid, canopy preview, growth timeline, measurement, annotations.
//
// Split from the former single map.html <script> (V1.64). These are
// CLASSIC scripts loaded sequentially by map.html — NOT ES modules —
// so the shared-global execution model (and order) is byte-for-byte
// what the monolith had; ES modules can't load from file:// in
// Chromium without CORS flags. Cross-file calls resolve at call time
// through the shared global scope. The Python↔JS contract over these
// globals is pinned by tests/test_map_js.py + tests/test_bridge_contract.py.
    // ── Canvas renderer for non-interactive overlays (better perf than SVG) ──
    var canvasRenderer = L.canvas({ padding: 0.5 });

    // ── Utilities ─────────────────────────────────────────────────────────────
    function debounce(fn, delay) {
      var timer = null;
      return function() {
        var args = arguments, ctx = this;
        clearTimeout(timer);
        timer = setTimeout(function() { fn.apply(ctx, args); }, delay);
      };
    }

    // ── Snap to grid ──────────────────────────────────────────────────────────
    var snapEnabled  = false;
    var snapGridSize = 1.0;       // metres — chosen via the Grid menu
    var gridColor    = '#4a7a4a';
    var gridOpacity  = 0.4;       // 0..1
    var gridOverlay  = null;
    var debouncedGridRedraw = debounce(drawGridOverlay, 150);

    function setSnapEnabled(enabled, gridSize) {
      snapEnabled  = enabled;
      if (gridSize && gridSize > 0) snapGridSize = gridSize;
      if (enabled) {
        drawGridOverlay();
        map.on('moveend', debouncedGridRedraw);
        map.on('zoomend', debouncedGridRedraw);
      } else {
        if (gridOverlay) { map.removeLayer(gridOverlay); gridOverlay = null; }
        map.off('moveend', debouncedGridRedraw);
        map.off('zoomend', debouncedGridRedraw);
      }
    }

    // Update grid colour and opacity. Re-renders the overlay so changes
    // are visible immediately; safe to call when the grid is off.
    function setGridStyle(color, opacity) {
      if (typeof color === 'string' && color) gridColor = color;
      if (typeof opacity === 'number' && opacity >= 0 && opacity <= 1) {
        gridOpacity = opacity;
      }
      if (snapEnabled) drawGridOverlay();
    }

    function snapLatLng(lat, lng) {
      if (!snapEnabled) return [lat, lng];
      var gridLat = snapGridSize / 111320;
      var gridLng = snapGridSize / (111320 * Math.cos(lat * Math.PI / 180));
      return [
        Math.round(lat / gridLat) * gridLat,
        Math.round(lng / gridLng) * gridLng
      ];
    }

    function drawGridOverlay() {
      if (gridOverlay) { map.removeLayer(gridOverlay); gridOverlay = null; }
      if (!snapEnabled) return;
      // Only draw when the grid spacing would be at least a few pixels
      // wide; otherwise the overlay looks like solid noise.
      var z = map.getZoom();
      var minZoom = (snapGridSize <= 1) ? 17
                  : (snapGridSize <= 5) ? 15
                  : (snapGridSize <= 10) ? 13
                  : 9;
      if (z < minZoom) return;

      var bounds = map.getBounds();
      var gridLat = snapGridSize / 111320;
      var centerLat = bounds.getCenter().lat;
      var gridLng = snapGridSize / (111320 * Math.cos(centerLat * Math.PI / 180));
      var lines = [];

      var startLat = Math.floor(bounds.getSouth() / gridLat) * gridLat;
      var startLng = Math.floor(bounds.getWest() / gridLng) * gridLng;

      for (var lt = startLat; lt <= bounds.getNorth(); lt += gridLat) {
        lines.push([[lt, bounds.getWest()], [lt, bounds.getEast()]]);
      }
      for (var ln = startLng; ln <= bounds.getEast(); ln += gridLng) {
        lines.push([[bounds.getSouth(), ln], [bounds.getNorth(), ln]]);
      }

      gridOverlay = L.layerGroup(lines.map(function(pts) {
        return L.polyline(pts, {
          color: gridColor, weight: 0.5, opacity: gridOpacity,
          interactive: false, renderer: canvasRenderer
        });
      })).addTo(map);
    }

    // ── A ring round a plant ─────────────────────────────────────────────────
    // It goes where its plant is dragged, moved or turned (V4.23), as the
    // plant's number does (13-species-numbers.js), and lets go of it when it
    // is cleared away. Never clicked. `ink` is its colour on the plain map;
    // over the photo it is lighter, as an outline is (photoEdge, 05-features).
    function _ringRound(group, m, radius, ink, dash) {
      var ring = L.circle(m.getLatLng(), {
        radius: Math.max(radius, PLANT_LEAST_M),
        color: photoEdge(ink), weight: 1, dashArray: dash, opacity: 0.8,
        fill: false, interactive: false,
        renderer: canvasRenderer,    // see placePlantMarker for the rationale
      }).addTo(group);
      var follow = function (ev) { ring.setLatLng(ev.latlng); };
      m.on('move', follow);
      ring._unfollow = function () { m.off('move', follow); };
      ring._ink = ink;
    }

    // The photo has come under the rings, or gone (setSatelliteVisible).
    function reinkRings() {
      [canopyGroup, bandGroup].forEach(function (group) {
        group.eachLayer(function (r) { r.setStyle({ color: photoEdge(r._ink) }); });
      });
    }

    function _clearRings(group) {
      group.eachLayer(function (r) { if (r._unfollow) r._unfollow(); });
      group.clearLayers();
    }

    // ── Canopy preview ───────────────────────────────────────────────────────
    // Each plant's width when it is full grown, as the catalogue has it and the
    // 3D draws it (V5.13, F516). It was half its spacing, and a metre across at
    // the least: a wildflower of 30 cm had a ring of a metre, and a tree's lay
    // on its own edge. A ring stayed when its plant went, and on the plain map
    // it had a bed's own green, so nobody could see it.
    var CANOPY_INK = '#2e7d32';
    // A ring nearer its plant's own edge than this, in pixels, waits for a
    // closer zoom: a park's two thousand lay on its flowers like a hatch.
    var CANOPY_CLEAR_PX = 1.5;
    var canopyVisible = false;
    var canopyGroup = L.layerGroup();  // single group for all canopy circles
    var canopyWidths = {};             // plant id -> metres across, full grown

    function setCanopyVisible(visible, widths) {
      canopyVisible = visible;
      if (widths) canopyWidths = widths;
      map[visible ? 'on' : 'off']('layeradd layerremove', _plantCameOrWent);
      map[visible ? 'on' : 'off']('zoomend', rebuildCanopyGroup);
      rebuildCanopyGroup();
      if (visible) canopyGroup.addTo(map);
      else map.removeLayer(canopyGroup);
    }

    function rebuildCanopyGroup() {
      _clearRings(canopyGroup);
      if (!canopyVisible) return;
      var clear = CANOPY_CLEAR_PX * _metresPerPixel();      // 11-map-furniture.js

      Object.keys(plantMarkers).forEach(function(mid) {
        var m = plantMarkers[mid];
        if (!m._pd) return;
        var apart = m._pd.spacingM || 1.0;
        var wide = canopyWidths[m._pd.plantId] || apart * 1.5;
        if (Math.abs(wide - apart) / 2 >= clear)
          _ringRound(canopyGroup, m, wide / 2, CANOPY_INK, '4 3');
      });
    }

    // A plant put in has its ring, and one taken out leaves none.
    var _canopySoon = debounce(rebuildCanopyGroup, 60);
    function _plantCameOrWent(e) {
      if (plantLayerGroup.hasLayer(e.layer)) _canopySoon();
    }

    // ── Timeline / succession visualization ─────────────────────────────────
    var timelineActive = false;
    var originalRadii = {};  // markerId -> original radius (for reset)
    // The growth sources' rings (V4.21, F29; src/timeline_growth.py): where
    // the USDA's growth rate and the catalogue's disagree, a faint dashed ring
    // at the size the plant would be if the USDA's holds. Never clicked.
    var bandGroup = L.layerGroup();

    // The plants are off the map (clearAll, 05-features.js): so is what was
    // kept of them. Over time sends its year again once they are back.
    function forgetYears() {
      _clearRings(bandGroup);
      originalRadii = {};
    }

    function setTimelineYearByPlantId(year, pidFactors, pidPresence, pidSpread,
                                      pidOther) {
      // pidFactors: {plantId: scaleFactor} where scaleFactor is 0.1 to 1.0
      // pidPresence (optional): {plantId: 0..1} succession opacity — pioneers
      //   fade out, climax species fade in. Absent ⇒ all fully present.
      // pidSpread (optional): {plantId: >=1.0} footprint expansion — self-
      //   spreaders widen their canopy as the colony fills in. Absent ⇒ 1.0.
      // pidOther (optional): {plantId: 0..1} the size if the other growth
      //   source's rate holds; drawn as a dashed ring. Absent ⇒ none.
      pidPresence = pidPresence || {};
      pidSpread = pidSpread || {};
      pidOther = pidOther || {};
      _clearRings(bandGroup);
      if (map.hasLayer(plantLayerGroup)) bandGroup.addTo(map);
      if (year === 0) {
        // Reset all markers to original size
        timelineActive = false;
        Object.keys(originalRadii).forEach(function(mid) {
          var m = plantMarkers[mid];
          if (m && m.setRadius) {
            m.setRadius(originalRadii[mid]);
            m._summer = null;
            m.setStyle({fillOpacity: 0.35, opacity: 1.0});
          }
        });
        originalRadii = {};
        _refitSpeciesNumbers();         // sizes changed (13-species-numbers.js)
        return;
      }

      timelineActive = true;

      Object.keys(plantMarkers).forEach(function(mid) {
        var m = plantMarkers[mid];
        if (!m || !m._pd || !m.setRadius) return;
        var factor = pidFactors[m._pd.plantId];
        if (factor === undefined) return;

        // Save original radius on first timeline activation
        if (!originalRadii[mid]) {
          originalRadii[mid] = m.getRadius();
        }

        var spread = pidSpread[m._pd.plantId];
        if (spread === undefined) spread = 1.0;
        var matureRadius = originalRadii[mid];
        // Growth scales the marker; spread additionally widens self-spreaders'
        // footprint (radius only) as the colony fills the gaps over time.
        // Its own width, however small (V5.13, F516): held at 60 cm across, as
        // when every marker was a metre, a wildflower was twice as wide in its
        // first summer as it ever gets, and the same for twenty years.
        var currentRadius = matureRadius * factor * spread;
        m.setRadius(Math.max(currentRadius, PLANT_LEAST_M));
        var other = pidOther[m._pd.plantId];
        if (other !== undefined) {
          _ringRound(bandGroup, m, matureRadius * other * spread, '#8d6e63', '3 3');
        }

        // Young plants more transparent; succession presence dims pioneers as
        // they fade and keeps climax species faint until they come up.
        var presence = pidPresence[m._pd.plantId];
        if (presence === undefined) presence = 1.0;
        var fillOp = (0.15 + 0.20 * factor) * presence;
        var strokeOp = (0.4 + 0.6 * factor) * presence;
        m._summer = {fillOpacity: fillOp, opacity: strokeOp};   // plantAtRest's
        m.setStyle(m._summer);
      });

      _refitSpeciesNumbers();
    }

    // ── Measurement tool ───────────────────────────────────────────────────────
    // A measurement is part of the design since V3.11 (F215). Until then it
    // lived only here: Python never heard of one, so undo could not take it
    // back (Ctrl+Z after measuring undid the thing before it), the selection
    // box could not catch it, nothing saved it and nothing cleared it. Now
    // the page draws it and tells Python (onMeasurementAdded), Python keeps it
    // as a feature, and a redraw (open, undo) puts it back via loadMeasurement.
    var _MEASURE_LOOK   = { color: '#fdd835', weight: 2, dashArray: '8 4', opacity: 0.9 };
    // Selected: solid and heavier, since the selection's yellow is its colour.
    var _MEASURE_PICKED = { color: '#fdd835', weight: 4, dashArray: null, opacity: 1 };

    function _measureDot(ll) {
      return L.circleMarker(ll, { radius: 5, color: '#fdd835',
                                  fillColor: '#fdd835', fillOpacity: 1 });
    }

    function handleMeasureClick(lat, lng) {
      if (!measureStart) {
        // First click: a dot where it starts, nothing committed yet.
        _cancelMeasureStart();
        measureStart = L.latLng(lat, lng);
        _measureWipMarker = _measureDot([lat, lng]).addTo(map);
        return;
      }
      var pts = [[measureStart.lat, measureStart.lng], [lat, lng]];
      var id = 'm' + Date.now() + Math.random().toString(36).slice(2, 6);
      _cancelMeasureStart();                 // ready for the next one
      drawMeasurement(id, pts);
      if (bridge && bridge.onMeasurementAdded) {
        bridge.onMeasurementAdded(id, JSON.stringify(pts));
      }
    }

    // Drop a half-made measurement. Any change of mode does (setMode): until
    // V3.11 its dot stayed after Esc and the next measurement started from it.
    function _cancelMeasureStart() {
      if (_measureWipMarker) {
        try { map.removeLayer(_measureWipMarker); } catch (e) {}
      }
      _measureWipMarker = null;
      measureStart = null;
    }

    // One measurement: a dashed line, a dot at each end, its length on top.
    function drawMeasurement(id, pts) {
      var a = L.latLng(pts[0]), b = L.latLng(pts[1]);
      var dist = a.distanceTo(b);
      var group = L.layerGroup();
      var line = L.polyline([a, b], Object.assign({ interactive: true },
                                                  _MEASURE_LOOK)).addTo(group);
      var ends = [_measureDot(a).addTo(group), _measureDot(b).addTo(group)];
      L.tooltip({ permanent: true, direction: 'top', offset: [0, -10],
                  className: 'measure-label', opacity: 0.95 })
        .setContent(dist < 1000 ? dist.toFixed(1) + ' m'
                                : (dist / 1000).toFixed(2) + ' km')
        .setLatLng([(a.lat + b.lat) / 2, (a.lng + b.lng) / 2]).addTo(group);
      group._measure = { id: id, points: [[a.lat, a.lng], [b.lat, b.lng]],
                         line: line, ends: ends };
      [line].concat(ends).forEach(function (part) {
        // Right-click removes just this one; Shift/Ctrl/Cmd-click selects it.
        part.on('contextmenu', function (ev) {
          L.DomEvent.stop(ev);
          _removeMeasureById(id);
          _refreshSelectionVisuals();
          if (bridge && bridge.onMeasurementsRemoved) {
            bridge.onMeasurementsRemoved(JSON.stringify([id]));
          }
        });
        part.on('click', function (ev) {
          var oe = ev.originalEvent;
          if (oe && (oe.shiftKey || oe.ctrlKey || oe.metaKey)) {
            L.DomEvent.stop(ev);
            toggleSelection({ kind: 'measure', measureId: id });
          } else thingClicked({ kind: 'measure', measureId: id }, ev);   // 05l
        });
      });
      if (measureVisible) group.addTo(map);
      measureLayers.push(group);
      return group;
    }

    // From the design (render_project_to_map): draw it, tell nobody.
    function loadMeasurement(id, pts) {
      _removeMeasureById(id);
      if (pts && pts.length === 2) drawMeasurement(id, pts);
    }

    function _removeMeasureById(id) {
      for (var i = measureLayers.length - 1; i >= 0; i--) {
        var g = measureLayers[i];
        if (g._measure && g._measure.id === id) {
          try { map.removeLayer(g); } catch (e) {}
          measureLayers.splice(i, 1);
        }
      }
      for (var j = selectedItems.length - 1; j >= 0; j--) {
        if (selectedItems[j].kind === 'measure' &&
            selectedItems[j].measureId === id) selectedItems.splice(j, 1);
      }
    }

    // The selection's look, from _refreshSelectionVisuals (01-core.js).
    function refreshMeasureSelection() {
      measureLayers.forEach(function (g) {
        var m = g._measure;
        if (!m) return;
        var sel = _selectionContains({ kind: 'measure', measureId: m.id });
        m.line.setStyle(sel ? _MEASURE_PICKED : _MEASURE_LOOK);
        m.ends.forEach(function (dot) { dot.setRadius(sel ? 7 : 5); });
      });
    }

    // The selection box catches a shown measurement when an end, or its middle
    // (where its length is written), is inside (_marqueeHitTest, 01-core.js).
    function measureMarqueeHits(bounds, hits) {
      if (!measureVisible) return;
      measureLayers.forEach(function (g) {
        var p = g._measure && g._measure.points;
        if (!p) return;
        var mid = [(p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2];
        if ([p[0], p[1], mid].some(function (q) { return bounds.contains(L.latLng(q)); })) {
          hits.push({ kind: 'measure', measureId: g._measure.id });
        }
      });
    }

    // Kinds selected by their own files, through three hooks 01-core.js calls
    // (V3.78: it is at its line ceiling): measurements here, a fence, wall,
    // hedge or swale in 05b-yard.js. Until V3.78 a line could not be selected
    // at all: no click, no box, no Select All, only its right-click Remove.
    function refreshExtraSelection() {
      refreshMeasureSelection();
      refreshLineSelection();                         // 05e-lines.js
      refreshNoteSelection();                         // 04b-move.js (V3.85)
    }
    function extraMarqueeHits(bounds, hits) {
      measureMarqueeHits(bounds, hits);
      lineMarqueeHits(bounds, hits);                  // 05e-lines.js
      noteMarqueeHits(bounds, hits);                  // 04b-move.js
    }
    function removeSelectedExtra(item, gone) {
      if (item.kind === 'measure') {
        _removeMeasureById(item.measureId);
        gone.measurements.push(item.measureId);
      } else if (item.kind === 'line') {
        removeLineById(item.id);                      // 05e-lines.js
        (gone.lines = gone.lines || []).push(item.id);
      } else if (item.kind === 'note' && annotations[item.id]) {
        map.removeLayer(annotations[item.id].marker);
        delete annotations[item.id];
        (gone.notes = gone.notes || []).push(item.id);
      }
    }

    // Edit › Select all, and Ctrl+A (V3.19, QF-15): what the selection box
    // would catch drawn round the whole world (_marqueeHitTest, 01-core.js),
    // less what a View switch has hidden, so a Delete after it never takes
    // away something nobody can see. Measurements hide themselves above.
    function selectAll() {
      var world = L.latLngBounds([-90, -180], [90, 180]);
      selectedItems = _marqueeHitTest(world).filter(_shownOnMap);
      _refreshSelectionVisuals();
    }

    function _shownOnMap(h) {
      var layer = null;
      if (h.kind === 'measure' || h.kind === 'note') return true;
      if (h.kind === 'plant') layer = plantLayerGroup;
      else if (h.kind === 'structure') layer = structureMarkers[h.structureId];
      else if (h.kind === 'shape') layer = shapeLayers[h.shapeId];
      else if (h.kind === 'line') layer = hedgerowLayers[h.id];
      else if (h.kind === 'sunpath') layer = sunPathLayer;
      else if (h.kind === 'boundary') {
        boundaries.forEach(function (b) { if (b.id === h.boundaryId) layer = b.layer; });
      }
      return !!layer && map.hasLayer(layer);
    }

    // What a menu has just taken off the map is not selected any more, and a
    // fence that is gone has no corners to move (V5.13, F512). "1 selected ·
    // Delete · Clear" stayed over the map, and the fence's handles on it.
    function dropGone() {
      if (_lineEditId && !hedgerowLayers[_lineEditId]) exitLineCorners();
      var badge = document.getElementById('_pd_sel_badge');
      selectedItems = selectedItems.filter(_isThere);
      if (badge && parseInt(badge.textContent, 10) !== selectedItems.length)
        _refreshSelectionVisuals();
    }

    function _isThere(h) {
      if (h.kind === 'plant') return !!plantMarkers[h.markerId];
      if (h.kind === 'structure') return !!structureMarkers[h.structureId];
      if (h.kind === 'shape') return !!shapeLayers[h.shapeId];
      if (h.kind === 'line') return !!hedgerowLayers[h.id];
      if (h.kind === 'note') return !!annotations[h.id];
      if (h.kind === 'sunpath') return !!sunPathLayer;
      if (h.kind === 'boundary')
        return boundaries.some(function (b) { return b.id === h.boundaryId; });
      return measureLayers.some(function (g) {
        return g._measure && g._measure.id === h.measureId; });
    }

    // Every measurement off the map and nothing said: a redraw is about to
    // load the design's own (render_project_to_map), or a new design starts.
    function clearMeasure() {
      measureLayers.forEach(function(g) {
        try { map.removeLayer(g); } catch (e) {}
      });
      measureLayers = [];
      _cancelMeasureStart();
    }

    function setMeasureVisible(visible) {
      // View-bar toggle: hide existing measurements without deleting
      // them, so toggling back on restores the same lines & labels.
      measureVisible = !!visible;
      measureLayers.forEach(function(g) {
        if (measureVisible) {
          try { g.addTo(map); } catch (e) {}
        } else {
          try { map.removeLayer(g); } catch (e) {}
        }
      });
    }

    // ── Annotations ───────────────────────────────────────────────────────────
    function handleAnnotateClick(lat, lng) {
      if (bridge) bridge.onAnnotateRequested(lat, lng);
    }

    function placeAnnotation(id, lat, lng, text) {
      var icon = L.divIcon({
        className: 'annotation-label',
        html: '<span>' + escH(text) + '</span>',
        iconSize: [0, 0],
        iconAnchor: [0, 0]
      });
      var marker = L.marker([lat, lng], { icon: icon, draggable: true }).addTo(map);
      marker.on('contextmenu', function(e) {
        L.DomEvent.stop(e);
        map.removeLayer(marker);
        delete annotations[id];
        if (bridge) bridge.onAnnotationRemoved(id);
      });
      var from = null;
      marker.on('dragstart', function() { from = marker.getLatLng(); });
      marker.on('dragend', function() {
        var pos = marker.getLatLng();
        annotations[id].lat = pos.lat;
        annotations[id].lng = pos.lng;
        if (from) noteDragged(id, from, pos);   // Python hears it (V3.85)
      });
      marker.on('click', function(e) { noteClicked(id, e); });   // 04b-move.js
      annotations[id] = { marker: marker, text: text, lat: lat, lng: lng };
    }

    function clearAnnotations() {
      Object.keys(annotations).forEach(function(id) {
        map.removeLayer(annotations[id].marker);
      });
      annotations = {};
    }

