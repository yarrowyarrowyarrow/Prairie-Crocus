// html/map/05b-yard.js — the Yard palette's lines, and objects moved and turned (V3.72).
//
// A classic script like its neighbours, loaded straight after 05-features.js,
// which was at its ceiling: the line drawing moved here whole (it had been
// 05-features.js's "Hedgerow drawing (S2)"), with two changes. A saved line is
// drawn without telling Python it was drawn, and keeps its id: until V3.72 every
// open added a copy of each hedge and fence to the design. And a wall and a
// swale have their own looks.
//
// Objects (a bee hotel, a brush pile, a compost bin…) are placed by
// placeStructureOnMap; here they are dragged when no tool is on, and turned 45°
// from their right-click menu or by R with the pointer over them. A turn is
// stored as bearing_deg on the feature (src/yard_object_flow.py), and a
// rectangle is drawn turned (_structureCorners), as src/yard_kinds.footprint_ring
// and the 3D read it.

    // ── Lines: hedges, fences, walls, swales (S2) ─────────────────────────────
    function handleHedgerowClick(lat, lng) {
      // A line finishes the way an area closes (V3.75, the owner: a swale
      // "doesn't close"): a click on its last point finishes it, and on its
      // first point closes it into a loop and finishes it, within the 12 px
      // an area's first point takes.
      // A double-click's second click lands on the last point too: it is left
      // to the double-click, which finishes the line without zooming the map.
      var n = hedgerowPoints.length, quick = quickPress();     // 05i-drawing.js
      if (n >= 2 && _nearPx(hedgerowPoints[n - 1], lat, lng)) {
        if (!quick) { finishedByClick(); finishHedgerow(); }
        return;
      }
      if (n >= 3 && _nearPx(hedgerowPoints[0], lat, lng)) {
        hedgerowPoints.push(hedgerowPoints[0].slice());
        finishedByClick();
        finishHedgerow();
        return;
      }
      hedgerowPoints.push([lat, lng]);
      showCorners();
    }

    function finishHedgerow() {
      if (hedgerowPoints.length < 2) return;

      var cfg = currentHedgerow || {};
      // A saved line keeps the id the design knows it by (V3.72), so a
      // right-click on it after a reopen removes it, not a copy.
      var id = cfg.hedge_id ||
        ('hedge_' + Date.now() + '_' + Math.random().toString(36).substr(2, 5));
      if (hedgerowLayers[id]) { map.removeLayer(hedgerowLayers[id]); delete hedgerowLayers[id]; }
      var color   = cfg.color    || '#4caf50';
      var widthM  = cfg.width_m  || 1.5;
      var spacing = cfg.spacing_m || 1.0;
      // A living fence and a windbreak are drawn as the hedge they became.
      var style   = ({ living_fence: 'hedge', windbreak: 'hedge' })[cfg.style]
                    || cfg.style || 'hedge';
      var species = cfg.species  || '';
      var group   = L.layerGroup().addTo(map);

      // Style definitions
      var styleMap = {
        // An existing hedge (V3.75): a solid band in its kind's green.
        'hedge':       { weight: 8, opacity: 0.75, dashArray: null,  fillDots: false },
        'fence':       { weight: 3, opacity: 0.8, dashArray: '8 6',  fillDots: false },
        'wall':        { weight: 5, opacity: 0.85, dashArray: null,   fillDots: false },
        // The stones down its middle; its band and its ticks are 05k-hollows.js's.
        'swale':       { weight: 5, opacity: 1, dashArray: '0.1 8', fillDots: false,
                         color: '#78909c', pane: 'areasPane' },
        // A path drawn along its middle (V3.82): Python keeps its strip.
        'path':        { weight: 10, opacity: 0.5, dashArray: '8 4', fillDots: false }
      };
      var s = styleMap[style] || styleMap['hedge'];

      // Main polyline
      var ink = s.color || color;
      var mainLine = L.polyline(hedgerowPoints, {
        color: ink, pane: s.pane || 'overlayPane',
        weight: s.weight,
        opacity: s.opacity,
        dashArray: s.dashArray,
        lineCap: 'round',
        lineJoin: 'round'
      }).addTo(group);
      mainLine._restStyle = { color: ink, weight: s.weight, opacity: s.opacity };
      group._lineMain = mainLine;
      group._lineCfg = Object.assign({}, cfg, { points: hedgerowPoints.slice(),
                                                hedge_id: id });   // redrawLine
      // A click selects it (V3.78), as a plant's or a shape's modifier click
      // does: with no tool armed a plain click picks it alone, Shift or Ctrl
      // adds or takes it away, and while placing the click goes to the map.
      mainLine.on('click', function(e) {
        L.DomEvent.stop(e);
        var oe = e.originalEvent || {};
        if (oe.shiftKey || oe.ctrlKey || oe.metaKey) {
          toggleSelection({ kind: 'line', id: id });
        } else if (currentMode === 'none') {
          lineClicked(e);              // picks it, or its corners (05e-lines.js)
        } else {
          onMapClick(e);
        }
      });

      // The line's length, for every style. Until V3.11 it was measured only
      // where plants are dotted along it, so a fence (no dots) threw on the
      // tooltip below and was never kept, saved or sent to Python.
      var totalLen = 0, segments = [];
      for (var i = 1; i < hedgerowPoints.length; i++) {
        var from = L.latLng(hedgerowPoints[i-1]);
        var to   = L.latLng(hedgerowPoints[i]);
        var segLen = from.distanceTo(to);
        segments.push({ from: from, to: to, len: segLen });
        totalLen += segLen;
      }
      var numPlants = s.fillDots ? Math.floor(totalLen / spacing) + 1 : 0;

      // Plant markers along the line
      if (s.fillDots) {
        var distAlong = 0;
        var segIdx = 0;
        var segDist = 0;
        for (var p = 0; p < numPlants; p++) {
          var target = p * spacing;
          while (segIdx < segments.length - 1 && segDist + segments[segIdx].len < target) {
            segDist += segments[segIdx].len;
            segIdx++;
          }
          var seg = segments[segIdx];
          var frac = seg.len > 0 ? (target - segDist) / seg.len : 0;
          frac = Math.max(0, Math.min(1, frac));
          var ptLat = seg.from.lat + (seg.to.lat - seg.from.lat) * frac;
          var ptLng = seg.from.lng + (seg.to.lng - seg.from.lng) * frac;

          var dotColor = style === 'living_fence' ?
            (p % 2 === 0 ? color : shiftColor(color, 30)) : color;
          L.circleMarker([ptLat, ptLng], {
            radius: 3.5,
            color: dotColor,
            fillColor: dotColor,
            fillOpacity: 0.8,
            weight: 1
          }).addTo(group);
        }
      }

      // Label at midpoint
      var midIdx = Math.floor(hedgerowPoints.length / 2);
      var styleWords = style.replace(/_/g, ' ').replace(/\b\w/g, function(c) { return c.toUpperCase(); });
      var FENCE_WORDS = { rail: 'Rail fence', board: 'Board fence', chain_link: 'Chain link fence' };
      var HEDGE_WORDS = { cotoneaster: 'Cotoneaster hedge', caragana: 'Caragana hedge',
                          lilac: 'Lilac hedge', cedar: 'Cedar hedge' };
      if (style === 'fence' && FENCE_WORDS[cfg.fence_kind]) styleWords = FENCE_WORDS[cfg.fence_kind];
      if (style === 'hedge' && HEDGE_WORDS[cfg.hedge_kind]) styleWords = HEDGE_WORDS[cfg.hedge_kind];
      var labelText = species || styleWords;
      var labelIcon = L.divIcon({
        className: 'hedgerow-label',
        html: escH(labelText),
        iconSize: [0, 0],
        iconAnchor: [0, 12]
      });
      L.marker(hedgerowPoints[midIdx], { icon: labelIcon, interactive: false }).addTo(group);

      // Tooltip
      var tooltipText = '<b>' + escH(styleWords) + '</b>';
      if (species) tooltipText += '<br>' + escH(species);
      tooltipText += '<br><span style="color:#b0bec5;font-size:12px">' +
        (numPlants ? '~' + Number(numPlants) + ' plants · ' : '') +
        totalLen.toFixed(1) + 'm<br>Click to pick it, again to move its corners' +
        ' · drag it once picked · right-click for more</span>';
      mainLine.bindTooltip(tooltipText, { className: 'plant-marker-label tip-acts' });

      // Store metadata
      mainLine._hedge = {
        id: id,
        points: hedgerowPoints.slice(),
        style: style,
        color: color,
        widthM: widthM,
        spacingM: spacing,
        species: species,
        lengthM: totalLen,
        numPlants: numPlants
      };

      // Right-click: a menu with Remove (V3.74; it removed at once before).
      var linePoints = hedgerowPoints.slice();
      var lineWords = styleWords.toLowerCase();
      function removeLine() {
        map.removeLayer(group);
        delete hedgerowLayers[id];
        if (bridge) bridge.onHedgerowRemoved(id, JSON.stringify(linePoints));
      }
      // Kept on the group so a right-click the map routes here finds it
      // (lineContextMenu below): the plants' canvas covers the line.
      group._lineMenu = function(x, y) {
        if (typeof showContextMenu !== 'function') { removeLine(); return; }
        showContextMenu(x, y, [
          { label: '✎ Move its corners', action: function () {
              clickedOn({ kind: 'line', id: id }, true); editLineCorners(id); } },
          'sep', { label: '🗑 Remove the ' + lineWords, action: removeLine }]);
      };
      mainLine.on('contextmenu', function(e) {
        L.DomEvent.stop(e);
        group._lineMenu(e.originalEvent.clientX, e.originalEvent.clientY);
      });

      hedgerowLayers[id] = group;
      if (style === 'swale') {
        dressSwale(group, mainLine, +widthM || 1.5, color).layers[0]
          .bindTooltip(tooltipText, { className: 'plant-marker-label tip-acts' });
      }

      // Notify Python of a line just drawn, never of a saved one being drawn
      // again (V3.72): that told Python a line had been drawn, so every open
      // added a copy of each hedge and fence and asked to be saved.
      if (cfg._suppressBridge) return;          // loadHedgerow's: no tool's doing
      if (bridge)
        bridge.onHedgerowComplete(id, JSON.stringify(hedgerowPoints.slice()), species, style, totalLen, numPlants);

      setMode('none');
    }

    // Undo helper — remove a hedgerow group by its id. Returns true on hit.
    function undoHedgerowById(hedgeId) {
      var group = hedgerowLayers[hedgeId];
      if (!group) return false;
      try { map.removeLayer(group); } catch (e) {}
      delete hedgerowLayers[hedgeId];
      return true;
    }

    // Load a hedgerow from saved project
    function loadHedgerow(hedgeDef) {
      var inHand = [hedgerowPoints, currentHedgerow];    // as loadShape does
      hedgerowPoints = hedgeDef.points || [];
      currentHedgerow = Object.assign({}, hedgeDef, { _suppressBridge: true });
      if (hedgerowPoints.length >= 2) {
        finishHedgerow();
      }
      hedgerowPoints = inHand[0];
      currentHedgerow = inHand[1];
    }

    // ── Objects: drawn turned, dragged, and turned 45° (V3.72) ──────────────
    // The corners of a rectangle sizeM along its bearing (clockwise from north)
    // by widthM across, about (lat, lng): src/yard_kinds.footprint_ring's.
    function _structureCorners(lat, lng, sizeM, widthM, bearingDeg) {
      var b = (bearingDeg || 0) * Math.PI / 180, cb = Math.cos(b), sb = Math.sin(b);
      var hn = sizeM / 2, he = widthM / 2;
      var kx = 111320 * Math.cos(lat * Math.PI / 180);
      return [[-he, -hn], [he, -hn], [he, hn], [-he, hn]].map(function(p) {
        var e = p[0] * cb + p[1] * sb, n = -p[0] * sb + p[1] * cb;
        return [lat + n / 111320, lng + e / kx];
      });
    }

    var _hoverObject = null;              // the object under the pointer, for R

    function _redrawObject(st) {
      if (st.layer.setLatLng) st.layer.setLatLng([st.lat, st.lng]);
      else if (st.layer.setLatLngs)
        st.layer.setLatLngs(_structureCorners(st.lat, st.lng, st.sizeM,
                                              st.widthM, st.bearing));
      if (st.label && st.label.setLatLng) st.label.setLatLng([st.lat, st.lng]);
      if (st.back) st.back.setLatLngs(_insideLines(st));
      st.group._pdStruct.lat = st.lat; st.group._pdStruct.lng = st.lng;
    }

    // A bench's back (V4.29, F345): the long edge on the left of its bearing,
    // drawn heavier, so the map shows the way it faces, to the bearing's
    // right, as the 3D draws it (html/scene3d/02e-furniture.js).
    function _backEdge(st) {
      var c = _structureCorners(st.lat, st.lng, st.sizeM, st.widthM, st.bearing);
      return [c[0], c[3]];
    }

    // What an object shows of itself inside its outline: a bench's back, a
    // cabana's three walls (V5.21, F528), so that the side with none is its
    // open front, or a pergola's rafters, as far apart as the 3D lays them.
    var RAFTER_M = 0.44;
    function _insideLines(st) {
      if (!st.plan) return _backEdge(st);
      var c = _structureCorners(st.lat, st.lng, st.sizeM, st.widthM, st.bearing);
      if (st.plan === 'room') return [c[1], c[0], c[3], c[2]];
      var n = Math.max(2, Math.round(st.sizeM / RAFTER_M)), out = [];
      function on(a, b, f) { return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
      for (var i = 1; i < n; i++) out.push([on(c[0], c[3], i / n), on(c[1], c[2], i / n)]);
      return out;
    }

    // Turn an object 45° clockwise and tell Python (one undo step there).
    function turnObject(st, degrees) {
      st.bearing = ((st.bearing || 0) + (degrees || 45)) % 360;
      _redrawObject(st);
      if (bridge && bridge.onStructureTurned)
        bridge.onStructureTurned(st.id, st.structId, st.lat, st.lng, st.bearing);
    }

    // R on the map: the object under the pointer, if no tool is on. Returns
    // whether one was turned (the window turns a community being placed first).
    function turnHoveredObject() {
      // A rectangle being placed turns first (05c-areas.js, V3.75).
      if (typeof turnPlacingArea === 'function' && turnPlacingArea()) return true;
      // Two or more things picked turn together (04c-group-turn.js, V4.37).
      if (typeof turnSelectionKey === 'function' && turnSelectionKey()) return true;
      if (!_hoverObject || currentMode !== 'none') return false;
      turnObject(_hoverObject, 45);
      return true;
    }

    // Make a placed object movable and turnable. Its right-click menu has
    // Turn 45° and Remove; it used to remove on a right-click.
    function makeObjectEditable(group, layer, label, id, structDef, lat, lng,
                                sizeM, widthM, name, remove) {
      var st = { id: id, structId: structDef.id, lat: lat, lng: lng,
                 sizeM: sizeM, widthM: widthM, bearing: +structDef.bearing_deg || 0,
                 layer: layer, label: label, group: group, name: name,
                 onWall: !!structDef.on_wall,     // stays with its wall (04b-move.js)
                 ink: layer.options.color,        // when it is not picked (01-core.js)
                 plan: structDef.plan || '' };
      group._pdObject = st;
      if (structDef.has_back || st.plan) {
        var thick = st.plan === 'rafters' ? 1.5 : 5;
        st.back = L.polyline(_insideLines(st), { color: structDef.color || '#4e342e', weight: thick,
                                                 interactive: false }).addTo(group);
        st.back._own = thick;                    // however often a selection changes
      }
      var el = layer.getElement && layer.getElement();
      if (el) el.style.cursor = 'move';
      layer.on('mouseover', function() { _hoverObject = st; });
      layer.on('mouseout', function() { if (_hoverObject === st) _hoverObject = null; });
      layer.on('click', function(e) {             // not the end of a drag (05l-clicked.js)
        if (!held || !held()) thingClicked({ kind: 'structure', structureId: id,
          structId: st.structId, lat: st.lat, lng: st.lng }, e);
      });
      layer.on('contextmenu', function(e) {
        L.DomEvent.stop(e);
        var oe = e.originalEvent;
        if (typeof showContextMenu !== 'function') { remove(); return; }
        showContextMenu(oe.clientX, oe.clientY, groupMenuItems(
          { kind: 'structure', structureId: id, structId: st.structId,
            lat: st.lat, lng: st.lng }).concat([
          { label: '↻ Turn 45°', action: function() { turnObject(st, 45); } },
          'sep',
          { label: '🗑 Remove ' + name, action: remove },
        ]));
      });
      var dragging = false, held = null, base = null, grab = null;
      function onMove(e) {
        if (!held(e.originalEvent)) return;
        st.lat = base[0] + e.latlng.lat - grab.lat;
        st.lng = base[1] + e.latlng.lng - grab.lng;
        _redrawObject(st);
      }
      function onUp() {
        if (!dragging) return;
        dragging = false;
        map.off('mousemove', onMove); map.off('mouseup', onUp);
        try { map.dragging.enable(); } catch (_) {}
        if (held() && bridge && bridge.onExistingFeatureMoved)
          bridge.onExistingFeatureMoved(st.id, st.structId, base[0], base[1],
                                        st.lat, st.lng);
      }
      layer.on('mousedown', function(e) {
        if (currentMode !== 'none' && currentMode !== 'select') return;
        var oe = e.originalEvent;
        if (oe && oe.button !== undefined && oe.button !== 0) return;
        if (oe && (oe.shiftKey || oe.ctrlKey || oe.metaKey)) return;
        L.DomEvent.stop(e);
        dragging = true; held = heldFrom(oe); base = [st.lat, st.lng]; grab = e.latlng;
        try { map.dragging.disable(); } catch (_) {}
        map.on('mousemove', onMove); map.on('mouseup', onUp);
      });
      return st;
    }
