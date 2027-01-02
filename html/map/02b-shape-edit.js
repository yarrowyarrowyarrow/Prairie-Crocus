// html/map/02b-shape-edit.js — a shape's outline, dragged corner by corner (footprint edit mode).
//
// Moved out of 02-boundary.js in V3.11, unchanged, to make room there for the
// boundary's corner-handle switch and its name (F216, F217). It lived there
// because it reuses the boundary's vertex-drag pattern; it edits shapes
// (imported buildings, drawn footprints), not boundaries. Loaded straight
// after 02-boundary.js, so the scripts run in the order they always did.
//
// CLASSIC script, not an ES module: the shared-global model of html/map/*.js
// (see the header of 01-core.js). Cross-file calls resolve at call time.
    // ── Shape (footprint) outline edit mode ───────────────────────────────────
    // Reuses the boundary vertex-drag pattern so imported OSM building outlines
    // (and any drawn canopy footprint) can be resized/reshaped to match reality.
    // Drag a vertex → the polygon updates and Python is told the new ring.
    var shapeEditId      = null;       // shape_id currently in outline-edit mode
    var shapeEditHandles = [];         // draggable vertex handle markers

    function _getShapePolygon(id) {
      var group = shapeLayers[id];
      if (!group) return null;
      var found = null;
      group.eachLayer(function(layer) {
        if (!found && layer instanceof L.Polygon) found = layer;
      });
      return found;
    }

    function enterShapeEditMode(id) {
      if (boundaryEditId !== null) exitBoundaryEditMode();
      if (shapeEditId !== null) exitShapeEditMode();
      var poly = _getShapePolygon(id);
      if (!poly || !poly._shape) return;
      shapeEditId = id;
      poly.setStyle({ stroke: true });                  // 05h-planted-areas.js
      map.getContainer().style.cursor = 'move';
      clickedOn({ kind: 'shape', shapeId: id });        // 05l-clicked.js
      poly._shape.points.forEach(function(pt, idx) {
        var h = L.circleMarker([pt[0], pt[1]], {
          radius: 7, color: '#fff', fillColor: '#5d4037', fillOpacity: 1,
          weight: 2, interactive: true
        }).addTo(map);
        _makeShapeVertexDraggable(h, id, idx);
        shapeEditHandles.push(h);
      });
      // Drag on the polygon interior → translate the whole outline (mirrors the
      // boundary edit). Vertex handles sit on top, so a grab on one still wins.
      poly.on('mousedown', _onShapePolyMousedown);
    }

    // Refresh a shape's stored area + on-map tooltip after its outline changes.
    function _refreshShapeReadout(poly) {
      if (!poly || !poly._shape) return;
      var sh = poly._shape;
      sh.areaM2 = _polygonArea(sh.points);
      sh.note = '';                    // Python answers with the new (setAreaNote)
      nameTheAreaAgain(sh.id, poly);                    // 11c-label-room.js
      orderGround();                                    // 05j-plants-first.js
      if (poly.getTooltip()) poly.setTooltipContent(areaTip(sh));
    }

    // What an area or a building says under the pointer.
    function areaTip(sh) {
      var size = sh.areaM2 < 10000 ? sh.areaM2.toFixed(1) + ' m²'
        : (sh.areaM2 / 10000).toFixed(2) + ' ha';
      return '<b>' + escH(sh.label || sh.words || sh.shapeType) + '</b><br>' +
        '<span style="color:#b0bec5;font-size:12px">Area: ' + escH(size) +
        (sh.heightM > 0 ? '<br>Casts shade, ' + escH(String(sh.heightM)) + ' m tall' : '') +
        (sh.note ? '<br>' + escH(sh.note) : '') +
        '<br>Click to edit outline · right-click for more</span>';
    }

    // What a path or a gravel bed costs, worked out by Python once it is drawn
    // or reshaped (V5.22, src/area_details.py).
    function setAreaNote(id, words) {
      var poly = _getShapePolygon(id);
      if (!poly || !poly._shape) return;
      poly._shape.note = words;
      if (poly.getTooltip()) poly.setTooltipContent(areaTip(poly._shape));
    }

    // Its right-click menu (V5.13, F488), as an object, a line and the outline
    // have one. Until then a right-click took a bed away at once, and for a
    // building asked a height in a box where a blank answer took it away.
    function showAreaMenu(e, id) {
      var poly = _getShapePolygon(id), sh = poly && poly._shape;
      if (!sh) return;
      var items = groupMenuItems({ kind: 'shape', shapeId: id });     // 04c
      items.push({ label: '✎ Move its corners',
                   action: function() { enterShapeEditMode(id); } },
                 { label: '🏷 Name it…',                  // Python asks (naming_flow.py)
                   action: function() { askBoundaryName([id], sh.label); } });
      if (sh.details)                              // what it is made of (V5.22)
        items.push({ label: '📝 Details…',
                     action: function() { if (bridge) bridge.onAreaDetails(id); } });
      if (sh.heightM > 0)
        items.push({ label: '↕ Set its height…', action: function() { _askAreaHeight(sh); } });
      items.push('sep', {
        label: '🗑 Remove ' + (sh.label ||
          'the ' + (sh.words || sh.shapeType).split(':')[0].toLowerCase()),
        action: function() { _removeArea(id); } });
      showContextMenu(e.originalEvent.clientX, e.originalEvent.clientY, items);
    }

    function _removeArea(id) {
      if (shapeEditId === id) exitShapeEditMode();
      if (!shapeLayers[id]) return;
      map.removeLayer(shapeLayers[id]);
      delete shapeLayers[id];
      if (bridge) bridge.onShapeRemoved(id);
    }

    // Anything but a height leaves it as it is.
    function _askAreaHeight(sh) {
      var said = prompt('How tall is it, in metres?', String(sh.heightM));
      var tall = said === null ? NaN : parseFloat(said.replace(',', '.'));
      if (!(tall > 0)) return;
      if (bridge) bridge.onShapeHeightChanged(sh.id, tall);
      loadShape({                              // drawn again, with it
        shape_id: sh.id, points: sh.points.slice(), shape_type: sh.shapeType,
        label: sh.label, kind_words: sh.words, caster_kind: sh.casterKind,
        fill_color: sh.fillColor, stroke_color: sh.strokeColor,
        fill_opacity: sh.fillOpacity, dash_array: sh.dashArray, height_m: tall,
        note: sh.note, details: sh.details, stays: sh.stays
      });
    }

    function _makeShapeVertexDraggable(marker, sid, idx) {
      marker.on('mousedown', function(e) {
        L.DomEvent.stop(e);
        var held = heldFrom(e.originalEvent);
        map.dragging.disable();
        function onMove(ev) {
          if (!held(ev)) return;
          var ll = map.containerPointToLatLng([ev.clientX, ev.clientY]);
          marker.setLatLng(ll);
          var poly = _getShapePolygon(sid);
          if (!poly || !poly._shape) return;
          poly._shape.points[idx] = [ll.lat, ll.lng];
          poly.setLatLngs(poly._shape.points);
        }
        function onUp() {
          map.dragging.enable();
          document.removeEventListener('mousemove', onMove);
          document.removeEventListener('mouseup', onUp);
          var poly = _getShapePolygon(sid);
          if (held() && poly && poly._shape) {
            _refreshShapeReadout(poly);
            if (bridge) bridge.onShapeGeomChanged(sid, JSON.stringify(poly._shape.points));
          }
        }
        document.addEventListener('mousemove', onMove);
        document.addEventListener('mouseup', onUp);
      });
    }

    // Drag the whole outline (every vertex together), keyed on the shape in edit
    // mode. Mirrors _onBoundaryPolyMousedown.
    function _onShapePolyMousedown(e) {
      if (e.originalEvent.button !== 0) return;     // left-drag only
      if (shapeEditId === null) return;
      L.DomEvent.stop(e);
      var sid = shapeEditId;
      var startLL = e.latlng;
      var poly = _getShapePolygon(sid);
      if (!poly || !poly._shape) return;
      var origPts = poly._shape.points.map(function(p) { return [p[0], p[1]]; });
      var held = heldFrom(e.originalEvent);          // 04b-move.js
      map.dragging.disable();
      function onMove(ev) {
        if (!held(ev)) return;
        var ll = map.containerPointToLatLng(map.mouseEventToContainerPoint(ev));
        var dLat = ll.lat - startLL.lat;
        var dLng = ll.lng - startLL.lng;
        var p2 = _getShapePolygon(sid);
        if (!p2 || !p2._shape) return;
        p2._shape.points = origPts.map(function(p) {
          return [p[0] + dLat, p[1] + dLng];
        });
        p2.setLatLngs(p2._shape.points);
        shapeEditHandles.forEach(function(vh, vi) {
          if (p2._shape.points[vi]) vh.setLatLng(p2._shape.points[vi]);
        });
      }
      function onUp() {
        map.dragging.enable();
        document.removeEventListener('mousemove', onMove);
        document.removeEventListener('mouseup', onUp);
        var p3 = _getShapePolygon(sid);
        if (held() && p3 && p3._shape) {
          _refreshShapeReadout(p3);
          if (bridge) bridge.onShapeGeomChanged(sid, JSON.stringify(p3._shape.points));
        }
      }
      document.addEventListener('mousemove', onMove);
      document.addEventListener('mouseup', onUp);
    }

    function exitShapeEditMode() {
      if (shapeEditId === null) return;
      var poly = _getShapePolygon(shapeEditId);
      if (poly) poly.off('mousedown', _onShapePolyMousedown);
      shapeEditHandles.forEach(function(h) { map.removeLayer(h); });
      shapeEditHandles = [];
      shapeEditId = null;
      if (poly && poly._shape)
        poly.setStyle({ stroke: areaLineShows(poly._shape, _selectionContains(
          { kind: 'shape', shapeId: poly._shape.id })) });
      map.getContainer().style.cursor = '';
      tellWhatGoes();                                   // 05l-clicked.js
    }
