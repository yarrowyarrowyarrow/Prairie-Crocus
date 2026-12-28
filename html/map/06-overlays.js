// html/map/06-overlays.js — sun path, contours/terrain, shade overlays, wind, site pin, QWebChannel bootstrap.
//
// Split from the former single map.html <script> (V1.64). These are
// CLASSIC scripts loaded sequentially by map.html — NOT ES modules —
// so the shared-global execution model (and order) is byte-for-byte
// what the monolith had; ES modules can't load from file:// in
// Chromium without CORS flags. Cross-file calls resolve at call time
// through the shared global scope. The Python↔JS contract over these
// globals is pinned by tests/test_map_js.py + tests/test_bridge_contract.py.
    // ── A1: Sun path / shadow overlay ──────────────────────────────────────
    var sunPathLayer   = null;   // L.layerGroup
    var _sunPathData   = null;   // last drawSunPath payload (for redraw on zoom)
    var _sunPathAnchor = null;   // {lat, lng}

    function _viewportRadiusMetres(lat) {
      // Returns a radius that is ~22% of the shorter viewport dimension, in metres.
      // This keeps the arc legible at any zoom level.
      var size = map.getSize();
      var pxRadius = Math.min(size.x, size.y) * 0.22;
      // Metres per pixel at current zoom and latitude
      var metersPerPx = 40075016.686 * Math.cos(lat * Math.PI / 180) / Math.pow(2, map.getZoom() + 8);
      return pxRadius * metersPerPx;
    }

    function drawSunPath(data, anchorLat, anchorLng) {
      clearSunPath();
      _sunPathData = data;
      sunPathLayer = L.layerGroup().addTo(map);

      var lat = (anchorLat !== undefined) ? anchorLat
              : (_sunPathAnchor ? _sunPathAnchor.lat : map.getCenter().lat);
      var lng = (anchorLng !== undefined) ? anchorLng
              : (_sunPathAnchor ? _sunPathAnchor.lng : map.getCenter().lng);
      if (anchorLat !== undefined) _sunPathAnchor = { lat: lat, lng: lng };

      var positions = data.positions || [];  // [{altitude, azimuth, hour}, ...]
      var dateLabel = data.date_label || '';
      var showShadows = data.show_shadows !== false;
      var showShadowLength = data.show_shadow_length || false;
      var sunriseHour = data.sunrise_hour || 6;
      var sunsetHour = data.sunset_hour || 18;

      if (positions.length < 2) return;

      // Arc radius: viewport-relative so arc is always legible regardless of zoom.
      // The user-supplied arc_radius (metres) is still honoured if explicitly provided
      // and larger than the auto value, giving them override capability.
      var autoRadius = _viewportRadiusMetres(lat);
      var arcRadius  = data.arc_radius ? Math.max(data.arc_radius, autoRadius * 0.5)
                                       : autoRadius;

      var arcPoints = [];
      var positionMap = {}; // index -> {ptLat, ptLng, pos}

      positions.forEach(function(pos, i) {
        if (pos.altitude < 0) return;
        var azRad = (pos.azimuth) * Math.PI / 180;
        var dist = arcRadius * (1 - pos.altitude / 90 * 0.3);
        var dLat = dist * Math.cos(azRad) / 111320;
        var dLng = dist * Math.sin(azRad) / (111320 * Math.cos(lat * Math.PI / 180));
        var ptLat = lat + dLat;
        var ptLng = lng + dLng;
        arcPoints.push([ptLat, ptLng]);
        positionMap[arcPoints.length - 1] = { ptLat: ptLat, ptLng: ptLng, pos: pos };
      });

      // Single polyline for the arc (replaces ~48 individual circleMarkers)
      if (arcPoints.length >= 2) {
        L.polyline(arcPoints, {
          color: '#ffb300',
          weight: 3,
          opacity: 0.8,
          interactive: false
        }).addTo(sunPathLayer);
      }

      // Only place markers at key times: sunrise, solar noon, sunset (~3 markers)
      positions.forEach(function(pos, i) {
        if (pos.altitude < 0) return;
        var isKey = Math.abs(pos.hour - sunriseHour) < 0.5 ||
                    Math.abs(pos.hour - 12) < 0.3 ||
                    Math.abs(pos.hour - sunsetHour) < 0.5;
        if (!isKey) return;

        var azRad = (pos.azimuth) * Math.PI / 180;
        var dist = arcRadius * (1 - pos.altitude / 90 * 0.3);
        var dLat = dist * Math.cos(azRad) / 111320;
        var dLng = dist * Math.sin(azRad) / (111320 * Math.cos(lat * Math.PI / 180));
        var ptLat = lat + dLat;
        var ptLng = lng + dLng;

        L.circleMarker([ptLat, ptLng], {
          radius: 5, color: '#ffb300', fillColor: '#ffb300',
          fillOpacity: 0.9, weight: 1.5, interactive: false
        }).addTo(sunPathLayer);

        var timeStr = Math.floor(pos.hour) + ':' + ('0' + Math.round((pos.hour % 1) * 60)).slice(-2);
        var altStr = pos.altitude.toFixed(0) + '°';
        var labelIcon = L.divIcon({
          className: 'measure-label',
          html: '<span style="font-size:12px">' + timeStr + ' ☀ ' + altStr + '</span>',
          iconSize: [0, 0],
          iconAnchor: [0, 14]
        });
        L.marker([ptLat, ptLng], { icon: labelIcon, interactive: false }).addTo(sunPathLayer);
      });

      // Shadow direction arrows at key times
      if (showShadows) {
        var shadowTimes = [
          { hour: sunriseHour + 1, label: 'Morning' },
          { hour: 12, label: 'Noon' },
          { hour: sunsetHour - 1, label: 'Evening' }
        ];
        shadowTimes.forEach(function(st) {
          var closest = null;
          var minDiff = 999;
          positions.forEach(function(p) {
            var diff = Math.abs(p.hour - st.hour);
            if (diff < minDiff && p.altitude > 0) { minDiff = diff; closest = p; }
          });
          if (!closest) return;

          // Shadow goes opposite to sun
          var shadowAz = (closest.azimuth + 180) % 360;
          var shadowRad = shadowAz * Math.PI / 180;
          var arrowLen = arcRadius * 0.5; // shadow arrow length proportional to arc
          if (showShadowLength && closest.altitude > 0) {
            arrowLen = Math.min(arcRadius, (arcRadius * 0.25) / Math.tan(closest.altitude * Math.PI / 180));
          }
          var dLat = arrowLen * Math.cos(shadowRad) / 111320;
          var dLng = arrowLen * Math.sin(shadowRad) / (111320 * Math.cos(lat * Math.PI / 180));

          // Draw shadow arrow
          var arrowLine = L.polyline(
            [[lat, lng], [lat + dLat, lng + dLng]],
            { color: '#455a64', weight: 3, opacity: 0.6, interactive: false }
          ).addTo(sunPathLayer);

          // Arrowhead
          var headLen = 8 / 111320;
          var headAngle = Math.PI / 6;
          var endLat = lat + dLat;
          var endLng = lng + dLng;
          var angle = Math.atan2(dLng, dLat);
          L.polyline([
            [endLat - headLen * Math.cos(angle - headAngle),
             endLng - headLen * Math.sin(angle - headAngle)],
            [endLat, endLng],
            [endLat - headLen * Math.cos(angle + headAngle),
             endLng - headLen * Math.sin(angle + headAngle)]
          ], { color: '#455a64', weight: 2.5, opacity: 0.6, interactive: false }).addTo(sunPathLayer);

          // Label
          var labelIcon = L.divIcon({
            className: 'structure-label',
            html: '<span style="font-size:12px">' + st.label + ' shadow</span>',
            iconSize: [0, 0],
            iconAnchor: [0, -4]
          });
          L.marker([lat + dLat, lng + dLng], { icon: labelIcon, interactive: false }).addTo(sunPathLayer);
        });
      }

      // Centre marker — interactive for right-click remove
      var centerMk = L.circleMarker([lat, lng], {
        radius: 6, color: '#ff6f00', fillColor: '#ffb300', fillOpacity: 1,
        weight: 2, interactive: true
      }).addTo(sunPathLayer);
      centerMk.bindTooltip('Sun path · right-click to remove · shift+click to select', { sticky: true, offset: [10, 0] });
      centerMk.on('click', function(e) {
        var oe = e.originalEvent;
        if (oe && (oe.shiftKey || oe.ctrlKey || oe.metaKey)) {
          L.DomEvent.stop(e);
          toggleSelection({ kind: 'sunpath' });
        }
      });
      centerMk.on('contextmenu', function(e) {
        L.DomEvent.stop(e);
        showContextMenu(e.originalEvent.clientX, e.originalEvent.clientY, [
          { label: 'Remove Sun Path', action: function() {
            clearSunPath();
            if (bridge) bridge.onSunPathRemoved();
          }}
        ]);
      });

      // Title label
      var titleIcon = L.divIcon({
        className: 'measure-label',
        html: '☀ ' + escH(dateLabel),
        iconSize: [0, 0],
        iconAnchor: [0, 24]
      });
      L.marker([lat, lng], { icon: titleIcon, interactive: false }).addTo(sunPathLayer);
    }

    function clearSunPath() {
      if (sunPathLayer) { map.removeLayer(sunPathLayer); sunPathLayer = null; }
      if (_sunNowLayer) { map.removeLayer(_sunNowLayer); _sunNowLayer = null; }
      _sunPathData   = null;
      _sunPathAnchor = null;
    }

    // ── The sun at a time of day (V2.37) ───────────────────────────────────
    // The arc was drawn once and never moved: three fixed markers, no "now",
    // and no way to sweep the day. Seeing the sun travel — and the shadow swing
    // with it — is the whole reason to look at a sun path, and it was a Python
    // round-trip and a full layer teardown away.
    //
    // This moves ONE marker and ONE shadow ray over the payload already cached
    // for redraw-on-zoom, so scrubbing is cheap enough to be continuous.
    var _sunNowLayer = null;

    function _sunPointAt(lat, lng, pos, arcRadius) {
      var azRad = pos.azimuth * Math.PI / 180;
      var dist  = arcRadius * (1 - pos.altitude / 90 * 0.3);
      return [lat + dist * Math.cos(azRad) / 111320,
              lng + dist * Math.sin(azRad) / (111320 * Math.cos(lat * Math.PI / 180))];
    }

    function setSunPathTime(minutes) {
      if (!_sunPathData || !_sunPathAnchor) return;
      if (_sunNowLayer) { map.removeLayer(_sunNowLayer); _sunNowLayer = null; }
      if (minutes === null || minutes === undefined || minutes < 0) return;

      var hour = minutes / 60.0;
      var lat = _sunPathAnchor.lat, lng = _sunPathAnchor.lng;
      var positions = (_sunPathData.positions || []).filter(function (p) {
        return p.altitude > 0;
      });
      if (!positions.length) return;

      // Nearest sampled position. The path is sampled every ~20 minutes, which
      // is finer than the eye can follow at yard scale — interpolating azimuth
      // across the sample would be false precision, not extra accuracy (P9).
      var best = positions[0], bestGap = Math.abs(positions[0].hour - hour);
      for (var i = 1; i < positions.length; i++) {
        var gap = Math.abs(positions[i].hour - hour);
        if (gap < bestGap) { best = positions[i]; bestGap = gap; }
      }
      // Before sunrise or after sunset there is no sun to draw. Saying nothing
      // is the honest answer; drawing a sun below the horizon is not.
      if (bestGap > 0.75) return;

      var autoRadius = _viewportRadiusMetres(lat);
      var arcRadius  = _sunPathData.arc_radius
        ? Math.max(_sunPathData.arc_radius, autoRadius) : autoRadius;
      var pt = _sunPointAt(lat, lng, best, arcRadius);

      _sunNowLayer = L.layerGroup().addTo(map);
      // The shadow ray runs from the anchor directly away from the sun, and
      // lengthens as the sun drops — the thing you are actually trying to see.
      var shadowLen = arcRadius * 0.45 /
                      Math.max(0.18, Math.tan(best.altitude * Math.PI / 180));
      shadowLen = Math.min(shadowLen, arcRadius * 1.1);
      var shadowAz = (best.azimuth + 180) * Math.PI / 180;
      L.polyline([[lat, lng],
                  [lat + shadowLen * Math.cos(shadowAz) / 111320,
                   lng + shadowLen * Math.sin(shadowAz) /
                         (111320 * Math.cos(lat * Math.PI / 180))]], {
        color: '#37474f', weight: 4, opacity: 0.55, interactive: false,
        dashArray: '2 6'
      }).addTo(_sunNowLayer);

      L.circleMarker(pt, {
        radius: 9, color: '#fff8e1', fillColor: '#ffd54f',
        fillOpacity: 1, weight: 2, interactive: false
      }).addTo(_sunNowLayer);

      var mm = ('0' + Math.round((best.hour % 1) * 60)).slice(-2);
      L.marker(pt, {
        icon: L.divIcon({
          className: 'measure-label',
          html: '<span style="font-size:12px;font-weight:700">☀ ' +
                Math.floor(best.hour) + ':' + mm + ' · ' +
                best.altitude.toFixed(0) + '°</span>',
          iconSize: [0, 0], iconAnchor: [0, -12]
        }), interactive: false
      }).addTo(_sunNowLayer);
    }

    // ── A3: Contour lines ───────────────────────────────────────────────────
    var contourLayers = [];  // array of L.layerGroup (one per contour line)

    // Contour drawing state (its line and dots are 05i-drawing.js's)
    var contourPoints  = [];
    var currentContour = null;

    function handleContourClick(lat, lng) {
      contourPoints.push([lat, lng]);
      showCorners();
    }

    function finishContour() {
      if (contourPoints.length < 2) return;

      var cfg = currentContour || {};
      var color = cfg.color || '#795548';
      var elevation = cfg.elevation_m || 0;
      var showLabels = cfg.show_labels !== false;
      var showSlope = cfg.show_slope_arrows || false;

      var group = L.layerGroup().addTo(map);

      // Main contour line (interactive for right-click delete)
      var line = L.polyline(contourPoints, {
        color: color,
        weight: 2.5,
        opacity: 0.7,
        interactive: true
      }).addTo(group);

      // Elevation labels along the line
      if (showLabels && contourPoints.length >= 2) {
        var labelPositions = [0, Math.floor(contourPoints.length / 2), contourPoints.length - 1];
        labelPositions.forEach(function(idx) {
          if (idx >= contourPoints.length) return;
          var pt = contourPoints[idx];
          var labelIcon = L.divIcon({
            className: 'structure-label',
            html: '<span style="font-size:12px;color:' + String(color).replace(/[^#\w]/g, '') + '">' + elevation.toFixed(1) + 'm</span>',
            iconSize: [0, 0],
            iconAnchor: [0, 8]
          });
          L.marker(pt, { icon: labelIcon, interactive: false }).addTo(group);
        });
      }

      // Slope arrows (perpendicular to contour, pointing downhill)
      if (showSlope && contourPoints.length >= 2) {
        var midIdx = Math.floor(contourPoints.length / 2);
        var p1 = contourPoints[Math.max(0, midIdx - 1)];
        var p2 = contourPoints[Math.min(contourPoints.length - 1, midIdx + 1)];
        // Perpendicular direction (right-hand rule → downhill assumed to the right)
        var dx = p2[1] - p1[1];
        var dy = p2[0] - p1[0];
        var perpAngle = Math.atan2(dx, dy) - Math.PI / 2;
        var arrowLen = 15; // metres
        var mid = contourPoints[midIdx];
        var dLat = arrowLen * Math.cos(perpAngle) / 111320;
        var dLng = arrowLen * Math.sin(perpAngle) / (111320 * Math.cos(mid[0] * Math.PI / 180));

        L.polyline(
          [mid, [mid[0] + dLat, mid[1] + dLng]],
          { color: color, weight: 2, opacity: 0.5, dashArray: '4 2', interactive: false }
        ).addTo(group);
        // Small arrowhead
        var endLat = mid[0] + dLat;
        var endLng = mid[1] + dLng;
        var headLen = 5 / 111320;
        var headAngle = Math.PI / 5;
        L.polyline([
          [endLat - headLen * Math.cos(perpAngle - headAngle),
           endLng - headLen * Math.sin(perpAngle - headAngle)],
          [endLat, endLng],
          [endLat - headLen * Math.cos(perpAngle + headAngle),
           endLng - headLen * Math.sin(perpAngle + headAngle)]
        ], { color: color, weight: 2, opacity: 0.5, interactive: false }).addTo(group);

        var arrowLabel = L.divIcon({
          className: 'structure-label',
          html: '<span style="font-size:12px;color:' + String(color).replace(/[^#\w]/g, '') + '">▼ downhill</span>',
          iconSize: [0, 0],
          iconAnchor: [0, -2]
        });
        L.marker([endLat, endLng], { icon: arrowLabel, interactive: false }).addTo(group);
      }

      // Save a copy of points for the removal signal
      var savedPoints = contourPoints.slice();

      // Right-click to delete individual contour
      line.bindTooltip(
        '<b>Contour: ' + elevation.toFixed(1) + 'm</b>' +
        '<br><span style="color:#b0bec5;font-size:12px">Right-click to remove</span>',
        { className: 'plant-marker-label tip-acts' }
      );
      line.on('contextmenu', function(e) {
        L.DomEvent.stop(e);
        map.removeLayer(group);
        var idx = contourLayers.indexOf(group);
        if (idx >= 0) contourLayers.splice(idx, 1);
        if (bridge) bridge.onContourRemoved(
          JSON.stringify(savedPoints), elevation, color
        );
      });

      // Stash elevation on the group so undoLastContour can pop the
      // matching layer.
      group._pdContour = { elevation: elevation };
      contourLayers.push(group);

      // Notify Python
      if (bridge) bridge.onContourComplete(
        JSON.stringify(contourPoints.slice()),
        elevation, color
      );

      setMode('none');
    }

    // Undo helper — remove the most recently placed contour layer
    // matching the given elevation. Returns true if a layer was removed.
    function undoLastContour(elevation) {
      for (var i = contourLayers.length - 1; i >= 0; i--) {
        var g = contourLayers[i];
        var meta = g && g._pdContour;
        if (!meta) continue;
        if (Math.abs((meta.elevation || 0) - elevation) > 1e-3) continue;
        try { map.removeLayer(g); } catch (e) {}
        contourLayers.splice(i, 1);
        return true;
      }
      // Fallback: just pop the most recent layer.
      if (contourLayers.length > 0) {
        var last = contourLayers.pop();
        try { map.removeLayer(last); } catch (e) {}
        return true;
      }
      return false;
    }

    function clearContours() {
      contourLayers.forEach(function(g) { map.removeLayer(g); });
      contourLayers = [];
    }

    // ── A3b: Auto-generated terrain (slope contours + ramp overlay) ─────────
    var autoContourLayer = null;
    var slopeOverlayLayer = null;
    var _terrainRectStart = null;
    var _terrainRectPreview = null;

    function emitTerrainBboxFromViewport() {
      var b = map.getBounds();
      if (bridge) bridge.onTerrainBboxReady(
        b.getSouth(), b.getNorth(), b.getWest(), b.getEast()
      );
    }

    function emitTerrainBboxFromBoundary() {
      // Use the first boundary in `boundaries` (matches current single-property
      // workflow). If multiple boundaries exist, the user can switch to
      // free-draw or viewport.
      if (!boundaries || boundaries.length === 0) {
        if (bridge) bridge.onTerrainBboxCancelled();
        return;
      }
      var b = boundaries[0].layer;
      if (!b || !b.getBounds) {
        if (bridge) bridge.onTerrainBboxCancelled();
        return;
      }
      var bnds = b.getBounds();
      if (bridge) bridge.onTerrainBboxReady(
        bnds.getSouth(), bnds.getNorth(), bnds.getWest(), bnds.getEast()
      );
    }

    function _terrainRectOnMouseDown(e) {
      if (currentMode !== 'terrain_rect') return;
      L.DomEvent.stop(e);
      _terrainRectStart = e.latlng;
      map.dragging.disable();
    }

    function _terrainRectOnMouseMove(e) {
      if (currentMode !== 'terrain_rect' || !_terrainRectStart) return;
      var bnds = L.latLngBounds(_terrainRectStart, e.latlng);
      if (_terrainRectPreview) {
        _terrainRectPreview.setBounds(bnds);
      } else {
        _terrainRectPreview = L.rectangle(bnds, {
          color: '#2e7d32', weight: 2, dashArray: '6 4',
          fillOpacity: 0.08, interactive: false
        }).addTo(map);
      }
    }

    function _terrainRectOnMouseUp(e) {
      if (currentMode !== 'terrain_rect' || !_terrainRectStart) return;
      L.DomEvent.stop(e);
      var bnds = L.latLngBounds(_terrainRectStart, e.latlng);
      _terrainRectStart = null;
      map.dragging.enable();
      if (_terrainRectPreview) {
        map.removeLayer(_terrainRectPreview);
        _terrainRectPreview = null;
      }
      setMode('none');
      // A degenerate (single-pixel) rectangle is treated as cancelled.
      var w = Math.abs(bnds.getEast()  - bnds.getWest());
      var h = Math.abs(bnds.getNorth() - bnds.getSouth());
      if (w < 1e-6 || h < 1e-6) {
        if (bridge) bridge.onTerrainBboxCancelled();
        return;
      }
      if (bridge) bridge.onTerrainBboxReady(
        bnds.getSouth(), bnds.getNorth(), bnds.getWest(), bnds.getEast()
      );
    }

    function drawAutoContours(payload) {
      // payload: {contours: [{elevation_m, segments: [[[lat,lng],...], ...]}],
      //           color: hex, show_labels: bool, interval_m?: m,
      //           bbox?: {south, north, west, east}, the area asked for}
      if (autoContourLayer) {
        map.removeLayer(autoContourLayer);
        autoContourLayer = null;
      }
      if (!payload || !payload.contours || payload.contours.length === 0) {
        clearContourLabels();
        return;
      }
      // The contour-count log below is the safest of the diagnostics
      // to remove (no observed effect on the maximise-resize fix), but
      // it's handy when sizing complaints land -- 246k vertices on
      // canvas is the difference between "snappy" and "freeze". If you
      // do trim it, keep the canvas renderer on the L.polyline call
      // below; that's the load-bearing piece for the freeze fix.
      var _segCount = 0, _vertCount = 0;
      payload.contours.forEach(function(c) {
        c.segments.forEach(function(s) { _segCount++; _vertCount += s.length; });
      });
      console.log('[dbg] drawAutoContours: ' + payload.contours.length +
                  ' contours, ' + _segCount + ' segments, ' +
                  _vertCount + ' vertices');
      autoContourLayer = L.layerGroup().addTo(map);

      var color = payload.color || '#5d4037';
      // Every 5th line counted from round heights is an index line, drawn a
      // little heavier and labelled (06b-contours.js, V3.78). Until V3.78 the
      // index lines were every 5 m above the lowest line in the data.
      var interval = payload.interval_m || contourStep(
        payload.contours.map(function(c) { return c.elevation_m; }));

      payload.contours.forEach(function(c) {
        var isIndex = isIndexContour(c.elevation_m, interval);
        var weight  = isIndex ? 2.0 : 1.2;
        var opacity = isIndex ? 0.85 : 0.55;

        c.segments.forEach(function(seg) {
          L.polyline(seg, {
            renderer: canvasRenderer,
            color: color, weight: weight, opacity: opacity,
            interactive: false
          }).addTo(autoContourLayer);
        });
      });
      // The heights go where the lines run inside the boundary, else the
      // area asked for, else the view (06b-contours.js).
      setContourLabels(payload);
    }

    function drawSlopeOverlay(payload) {
      // payload: {image: data-url, bbox: {south, north, west, east}, opacity: 0..1,
      //           key: [{colour, label}, …], what the legend says of it (F458)}
      if (slopeOverlayLayer) {
        map.removeLayer(slopeOverlayLayer);
        slopeOverlayLayer = null;
      }
      if (!payload || !payload.image || !payload.bbox) return;
      var b = payload.bbox;
      var bnds = L.latLngBounds([b.south, b.west], [b.north, b.east]);
      slopeOverlayLayer = L.imageOverlay(payload.image, bnds, {
        opacity: typeof payload.opacity === 'number' ? payload.opacity : 0.6,
        interactive: false, pane: 'terrainPane'
      }).addTo(map);
      slopeOverlayLayer._key = payload.key || [];
      // Under the outline and the design, over the tiles (01-core.js, F342).
    }

    function setSlopeOverlayOpacity(opacity) {
      if (slopeOverlayLayer && slopeOverlayLayer.setOpacity) {
        slopeOverlayLayer.setOpacity(opacity);
      }
    }

    function clearAutoTerrain() {
      if (autoContourLayer) {
        map.removeLayer(autoContourLayer);
        autoContourLayer = null;
      }
      clearContourLabels();                          // 06b-contours.js
      if (slopeOverlayLayer) {
        map.removeLayer(slopeOverlayLayer);
        slopeOverlayLayer = null;
      }
      if (waterOverlayLayer) {
        map.removeLayer(waterOverlayLayer);
        waterOverlayLayer = null;
      }
    }

    // ── Water flow & accumulation (V2.13) — a layerGroup holding the blue
    // accumulation raster plus sparse downhill arrows, so it composes with
    // the slope ramp and clears with the rest of the auto terrain.
    var waterOverlayLayer = null;

    function drawWaterOverlay(payload) {
      // payload: {image: data-url, bbox: {south,north,west,east},
      //   opacity: 0..1, arrows: [{lat,lng,bearing,strength}, …], stands: bool}
      if (waterOverlayLayer) {
        map.removeLayer(waterOverlayLayer);
        waterOverlayLayer = null;
      }
      if (!payload || !payload.image || !payload.bbox) return;
      var b = payload.bbox;
      waterOverlayLayer = L.layerGroup().addTo(map);
      waterOverlayLayer._stands = !!payload.stands;
      L.imageOverlay(payload.image,
        L.latLngBounds([b.south, b.west], [b.north, b.east]),
        { opacity: typeof payload.opacity === 'number' ? payload.opacity : 0.65,
          interactive: false, pane: 'terrainPane' }
      ).addTo(waterOverlayLayer);

      // Downhill arrows: length/weight scale with log-accumulation strength.
      var arrows = payload.arrows || [];
      var spanM = (b.north - b.south) * 111320;
      var baseLen = Math.max(1.5, spanM * 0.03);   // metres
      for (var i = 0; i < arrows.length; i++) {
        var a = arrows[i];
        var rad = a.bearing * Math.PI / 180;
        var len = baseLen * (0.5 + a.strength);
        var cosLat = Math.cos(a.lat * Math.PI / 180);
        var dLat = len * Math.cos(rad) / 111320;
        var dLng = len * Math.sin(rad) / (111320 * cosLat);
        var endLat = a.lat + dLat, endLng = a.lng + dLng;
        var weight = 1 + a.strength * 1.5;
        var opacity = 0.35 + a.strength * 0.45;
        var style = { color: '#1976d2', weight: weight, opacity: opacity,
                      interactive: false };
        L.polyline([[a.lat, a.lng], [endLat, endLng]], style)
          .addTo(waterOverlayLayer);
        var headLen = (len * 0.35) / 111320;
        var headAngle = Math.PI / 5;
        L.polyline([
          [endLat - headLen * Math.cos(rad - headAngle),
           endLng - headLen * Math.sin(rad - headAngle) / cosLat],
          [endLat, endLng],
          [endLat - headLen * Math.cos(rad + headAngle),
           endLng - headLen * Math.sin(rad + headAngle) / cosLat]
        ], style).addTo(waterOverlayLayer);
      }
    }

    // ── Shade overlay (V1.51) — a SEPARATE image layer from the slope
    // overlay so the two can be shown at once. Mirrors drawSlopeOverlay.
    var shadeOverlayLayer = null;

    function drawShadeOverlay(payload) {
      // payload: {image: data-url, bbox: {south, north, west, east}, opacity}
      if (shadeOverlayLayer) {
        map.removeLayer(shadeOverlayLayer);
        shadeOverlayLayer = null;
      }
      if (!payload || !payload.image || !payload.bbox) return;
      var b = payload.bbox;
      var bnds = L.latLngBounds([b.south, b.west], [b.north, b.east]);
      shadeOverlayLayer = L.imageOverlay(payload.image, bnds, {
        opacity: typeof payload.opacity === 'number' ? payload.opacity : 0.5,
        interactive: false
      }).addTo(map);
    }

    function setShadeOverlayOpacity(opacity) {
      if (shadeOverlayLayer && shadeOverlayLayer.setOpacity) {
        shadeOverlayLayer.setOpacity(opacity);
      }
    }

    function clearShadeOverlay() {
      if (shadeOverlayLayer) {
        map.removeLayer(shadeOverlayLayer);
        shadeOverlayLayer = null;
      }
    }

    // ── Site photo overlay (F24) — a user yard/drone photo dropped on the map
    // as a georeferenced underlay, its own image layer like the slope and
    // shade overlays; bbox is computed Python-side (src/site_photo.py).
    var sitePhotoLayer = null;

    function drawSitePhotoOverlay(payload) {
      clearSitePhoto();
      if (!payload || !payload.image || !payload.bbox) return;
      var b = payload.bbox;
      sitePhotoLayer = L.imageOverlay(payload.image,
        L.latLngBounds([b.south, b.west], [b.north, b.east]),
        { opacity: typeof payload.opacity === 'number' ? payload.opacity : 1.0,
          interactive: false }).addTo(map);
    }

    function setSitePhotoVisible(visible) {
      if (!sitePhotoLayer) return;
      if (visible) { sitePhotoLayer.addTo(map); } else { map.removeLayer(sitePhotoLayer); }
    }

    function setSitePhotoOpacity(opacity) {
      if (sitePhotoLayer && sitePhotoLayer.setOpacity) sitePhotoLayer.setOpacity(opacity);
    }

    function clearSitePhoto() {
      if (sitePhotoLayer) { map.removeLayer(sitePhotoLayer); sitePhotoLayer = null; }
    }

    // ── Planting-zone shade map (discrete sun/partial/shade cells) ──────────
    // The "Classify planting zones" result drawn as a coloured grid so you can
    // see, at a glance, where full-sun / partial / full-shade planting spots
    // are. Toggleable via setShadeZonesVisible.
    var shadeZonesLayer = null;
    var SHADE_ZONE_COLORS = {
      full_sun:      '#ffd54f',   // gold
      partial_shade: '#fb8c00',   // orange
      full_shade:    '#5c6bc0'    // indigo
    };

    function drawShadeZones(payload) {
      // payload: {cells: [{lat,lng,tag}], dLat, dLng, opacity}
      clearShadeZones();
      if (!payload || !payload.cells || !payload.cells.length) return;
      var op = (typeof payload.opacity === 'number') ? payload.opacity : 0.45;
      var hLat = (payload.dLat || 0.00004) / 2;
      var hLng = (payload.dLng || 0.00006) / 2;
      shadeZonesLayer = L.layerGroup();
      payload.cells.forEach(function (z) {
        var color = SHADE_ZONE_COLORS[z.tag] || '#90a4ae';
        L.rectangle(
          [[z.lat - hLat, z.lng - hLng], [z.lat + hLat, z.lng + hLng]],
          { stroke: false, fill: true, fillColor: color, fillOpacity: op,
            interactive: false, renderer: canvasRenderer }
        ).addTo(shadeZonesLayer);
      });
      shadeZonesLayer.addTo(map);
    }

    function setShadeZonesVisible(visible) {
      if (!shadeZonesLayer) return;
      if (visible) { shadeZonesLayer.addTo(map); }
      else { map.removeLayer(shadeZonesLayer); }
    }

    function clearShadeZones() {
      if (shadeZonesLayer) { map.removeLayer(shadeZonesLayer); shadeZonesLayer = null; }
    }

    // ── Vector shadow overlay (true-shape polygons) ─────────────────────────
    // Preferred over the raster shade overlay when shapely is available: real
    // footprint shadows drawn as crisp polygons that stay sharp at any zoom and
    // don't get dropped by the coarse elevation grid.
    var shadowPolyLayer = null;

    function _shadowStyle(opacity) {
      return {
        stroke: true, color: '#283593',
        weight: 1, opacity: Math.min(1, opacity + 0.2),
        fill: true, fillColor: '#3f51b5', fillOpacity: opacity,
        interactive: false
      };
    }

    function drawShadowPolygons(payload) {
      // payload: {polygons: [ [ringLatLng, hole...], ... ], opacity}
      clearShadowPolygons();
      if (!payload || !payload.polygons || !payload.polygons.length) return;
      var opacity = (typeof payload.opacity === 'number') ? payload.opacity : 0.5;
      shadowPolyLayer = L.layerGroup();
      payload.polygons.forEach(function (rings) {
        // rings = [exterior, hole1, ...]; L.polygon takes [lat,lng] pairs and
        // treats trailing rings as holes.
        L.polygon(rings, _shadowStyle(opacity)).addTo(shadowPolyLayer);
      });
      shadowPolyLayer.addTo(map);
    }

    function setShadowPolygonOpacity(opacity) {
      if (!shadowPolyLayer) return;
      shadowPolyLayer.eachLayer(function (l) {
        if (l.setStyle) l.setStyle(_shadowStyle(opacity));
      });
    }

    function clearShadowPolygons() {
      if (shadowPolyLayer) {
        map.removeLayer(shadowPolyLayer);
        shadowPolyLayer = null;
      }
    }

    // ── Which way the wind blows ────────────────────────────────────────────
    // Arrows over the picture while the Wind page's tick is on (V5.13, F438;
    // until then a button's, drawn once and left behind when the map moved).
    var windLayer = null, _windArrows = null;   // {direction_from, speed_label, words}
    var _windArrowsFollow = false;

    function drawWindOverlay(data) {
      _windArrows = data;
      _drawWindArrows();
      if (_windArrowsFollow) return;            // (there is no map while this file loads)
      _windArrowsFollow = true;
      map.on('moveend resize', function () { if (_windArrows) _drawWindArrows(); });
    }

    function clearWindOverlay() { _windArrows = null; _drawWindArrows(); }

    function _drawWindArrows() {
      if (windLayer) { map.removeLayer(windLayer); windLayer = null; }
      if (!_windArrows) return;
      windLayer = L.layerGroup().addTo(map);
      var size = map.getSize(), to = (_windArrows.direction_from + 180) * Math.PI / 180;
      var level = { 'Light': 1, 'Moderate': 2, 'Strong': 3, 'Very Strong': 4 }[
        _windArrows.speed_label] || 2;
      var ink = 1.5 + level * 0.5;
      function stroke(pts) {                  // seen on a photograph and on the sheltered ground
        [['#ffffff', ink + 2.5, 0.75], ['#0d47a1', ink, 0.95]].forEach(function (s) {
          L.polyline(pts, { color: s[0], weight: s[1], opacity: s[2],
                            interactive: false }).addTo(windLayer);
        });
      }
      var long = Math.min(size.x, size.y) * 0.11, east = Math.sin(to), north = Math.cos(to);
      function at(x, y) { return map.containerPointToLatLng([x, y]); }
      function wing(x, y, side) {                    // of the arrow's head
        var turn = to + Math.PI + side * Math.PI / 6;
        return at(x + Math.sin(turn) * long * 0.3, y - Math.cos(turn) * long * 0.3);
      }
      for (var r = 1; r < 4; r++) {
        for (var c = 1; c < 4; c++) {
          var x = size.x * c / 4, y = size.y * r / 4;
          var tx = x + east * long, ty = y - north * long;
          stroke([[at(x - east * long, y + north * long), at(tx, ty)],
                  [wing(tx, ty, -1), at(tx, ty), wing(tx, ty, 1)]]);
        }
      }
      L.marker(at(size.x / 2, 14), { interactive: false, icon: L.divIcon({
        className: 'structure-label', iconSize: null, html: escH(_windArrows.words || '') })
      }).addTo(windLayer);
    }

    // ── Dynamic wind shadow (V1.68) ─────────────────────────────────────────
    // Two layers: a quick ghost (JS-computed, redrawn live as the dial turns
    // / a plant drags — zero Python round-trips) and the authoritative merged,
    // porosity-banded shelter that Python pushes on commit. The geometry is
    // src/wind_shadow.py's, word for word: tests/test_wind_shadow.py holds it.
    var windShadowLayer = null;   // merged (idle view)
    var windGhostLayer  = null;   // each thing's own (during interaction)
    var _windCasters = [];        // [{id,lat,lng,height_m,half_width_m,porosity,ring?}]
    var _windAngle   = 270;       // wind FROM, degrees
    var _windShadowOn = false;
    var _WIND_BANDS = [[0.70, 1.00, 'weak'], [0.40, 0.70, 'moderate'],
                       [0.0, 0.40, 'strong']];
    var _WIND_ENDS = 1.5, _WIND_ROUND = 0.2, _WIND_GAP = 1.0, _WIND_LEVEL = 3.0, _WIND_SIDES = 12;
    var _WIND_STYLE = {
      strong:   { color: '#0277bd', weight: 0, fillColor: '#0277bd', fillOpacity: 0.34 },
      moderate: { color: '#0288d1', weight: 0, fillColor: '#0288d1', fillOpacity: 0.20 },
      weak:     { color: '#4fc3f7', weight: 0, fillColor: '#4fc3f7', fillOpacity: 0.11 }
    };

    function _windReachH(p) {
      p = Math.max(0, Math.min(1, p));
      return 15.0 - 14.0 * Math.abs(p - 0.5);
    }

    // One metre downwind and one across it, east and north.
    function _windAxes() {
      var t = (_windAngle + 180) * Math.PI / 180;
      return { ux: Math.sin(t), uy: Math.cos(t), px: Math.cos(t), py: -Math.sin(t) };
    }

    // What a thing stands on, in metres east and north of its own middle.
    function _windOutline(c) {
      var cosLat = Math.cos(c.lat * Math.PI / 180) || 1e-9;
      if (c.ring && c.ring.length >= 3) {
        return c.ring.map(function (p) {
          return [(p[1] - c.lng) * 111320 * cosLat, (p[0] - c.lat) * 111320];
        });
      }
      var r = Math.max(0.3, c.half_width_m), out = [];
      for (var i = 0; i < _WIND_SIDES; i++) {
        var t = i * 2 * Math.PI / _WIND_SIDES;
        out.push([r * Math.sin(t), r * Math.cos(t)]);
      }
      return out;
    }

    // How wide what each is part of stands across the wind, either side of its
    // own middle: itself, and whatever is beside it in one unbroken row.
    function _windBelts(casters) {
      if (!casters.length) return [];
      var a = _windAxes(), o = casters[0], cosLat = Math.cos(o.lat * Math.PI / 180) || 1e-9;
      var widest = 0, out = [];
      var row = casters.map(function (c, i) {
        var x = (c.lng - o.lng) * 111320 * cosLat, y = (c.lat - o.lat) * 111320;
        var side = _windOutline(c).map(function (p) { return p[0] * a.px + p[1] * a.py; });
        var at = x * a.px + y * a.py;
        var b = { at: at, along: x * a.ux + y * a.uy, i: i,
                  lo: at + Math.min.apply(null, side), hi: at + Math.max.apply(null, side) };
        widest = Math.max(widest, b.hi - b.lo);
        return b;
      }).sort(function (p, q) { return p.at - q.at || p.along - q.along; });
      row.forEach(function (me, k) {
        var lo = me.lo, hi = me.hi;
        [1, -1].forEach(function (step) {
          for (var j = k + step; j >= 0 && j < row.length; j += step) {
            var b = row[j], gap = step > 0 ? b.lo - hi : lo - b.hi;
            if (gap <= _WIND_GAP) {
              if (Math.abs(b.along - me.along) <= Math.max(_WIND_LEVEL, Math.abs(b.at - me.at))) {
                lo = Math.min(lo, b.lo); hi = Math.max(hi, b.hi);
              }
            } else if (gap > _WIND_GAP + widest) { break; }
          }
        });
        out[me.i] = [lo - me.at, hi - me.at];
      });
      return out;
    }

    // The side of a thing away from the wind, from one end to the other:
    // [across, downwind] about its own middle.
    function _windLeeEdge(c, a) {
      var tops = [], edge = [];
      _windOutline(c).map(function (p) {
        return [p[0] * a.px + p[1] * a.py, p[0] * a.ux + p[1] * a.uy];
      }).sort(function (p, q) { return p[0] - q[0] || p[1] - q[1]; }).forEach(function (p) {
        var t = tops[tops.length - 1];
        if (t && p[0] - t[0] < 1e-6) t[1] = Math.max(t[1], p[1]); else tops.push(p);
      });
      tops.forEach(function (p) {
        for (;;) {
          var n = edge.length, l = edge[n - 1], k = edge[n - 2];
          if (n < 2 || (l[0] - k[0]) * (p[1] - k[1]) < (l[1] - k[1]) * (p[0] - k[0])) break;
          edge.pop();
        }
        edge.push(p);
      });
      return edge;
    }

    function _windBetween(edge, lo, hi) {            // the part of it from lo to hi
      function at(s) {
        for (var i = 1; i < edge.length; i++) {
          var p = edge[i - 1], q = edge[i];
          if (s <= q[0]) return p[1] + (q[1] - p[1]) * Math.max(0, s - p[0]) / (q[0] - p[0]);
        }
        return edge[edge.length - 1][1];
      }
      return [[lo, at(lo)]].concat(edge.filter(function (p) { return lo < p[0] && p[0] < hi; }),
                                   [[hi, at(hi)]]);
    }

    // One thing's shelter at the current angle, each band a polygon.
    function _windWedges(c, belt) {
      var a = _windAxes(), cosLat = Math.cos(c.lat * Math.PI / 180) || 1e-9, out = [];
      var reach = Math.min(250, _WIND_ENDS * (belt[1] - belt[0]), _windReachH(c.porosity) * c.height_m);
      var edge = _windLeeEdge(c, a), lo = edge[0][0], hi = edge[edge.length - 1][0];
      var shut = Math.min(hi - belt[0], belt[1] - lo) / _WIND_ROUND - 1e-6;
      _WIND_BANDS.forEach(function (b) {
        var r0 = b[0] * reach, r1 = Math.min(b[1] * reach, shut);
        if (r1 - r0 < 0.1 || hi - lo < 1e-6) return;
        var sides = [r0, r1].map(function (r) {
          return _windBetween(edge, Math.max(lo, belt[0] + _WIND_ROUND * r),
                              Math.min(hi, belt[1] - _WIND_ROUND * r)).map(function (p) {
            var s = p[0], d = p[1] + r;
            return [c.lat + (d * a.uy + s * a.py) / 111320,
                    c.lng + (d * a.ux + s * a.px) / (111320 * cosLat)];
          });
        });
        out.push({ strength: b[2], poly: sides[0].concat(sides[1].reverse()) });
      });
      return out;
    }

    function _drawWindGhost() {
      if (!windGhostLayer) windGhostLayer = L.layerGroup();
      windGhostLayer.clearLayers();
      var belts = _windBelts(_windCasters);
      var all = _windCasters.map(function (c, i) { return _windWedges(c, belts[i]); });
      // Weak first so strong paints on top (matches merged draw order).
      ['weak', 'moderate', 'strong'].forEach(function (strength) {
        all.forEach(function (wedges) {
          wedges.forEach(function (w) {
            if (w.strength !== strength) return;
            L.polygon(w.poly, Object.assign({ interactive: false },
                      _WIND_STYLE[strength])).addTo(windGhostLayer);
          });
        });
      });
      if (_windShadowOn && !map.hasLayer(windGhostLayer)) windGhostLayer.addTo(map);
    }

    function setWindCasters(list) { _windCasters = list || []; }

    function setWindAngleLive(deg) {
      _windAngle = deg;
      if (!_windShadowOn) return;
      // Live: show the fast ghost, hide the now-stale merged shape.
      if (windShadowLayer && map.hasLayer(windShadowLayer)) map.removeLayer(windShadowLayer);
      _drawWindGhost();
    }

    function drawMergedWindShelter(payload) {
      if (!windShadowLayer) windShadowLayer = L.layerGroup();
      windShadowLayer.clearLayers();
      (payload && payload.bands || []).forEach(function (band) {
        (band.rings || []).forEach(function (polyRings) {
          L.polygon(polyRings, Object.assign({ interactive: false },
                    _WIND_STYLE[band.strength] || _WIND_STYLE.moderate))
            .addTo(windShadowLayer);
        });
      });
      if (typeof payload.wind_from_deg === 'number') _windAngle = payload.wind_from_deg;
      // Authoritative result in — drop the ghost, show the clean merged layer.
      if (windGhostLayer) windGhostLayer.clearLayers();
      if (_windShadowOn && !map.hasLayer(windShadowLayer)) windShadowLayer.addTo(map);
    }

    function setWindShadowVisible(v) {
      _windShadowOn = !!v;
      if (_windShadowOn) {
        if (windShadowLayer && windShadowLayer.getLayers().length) windShadowLayer.addTo(map);
        else _drawWindGhost();
      } else {
        if (windShadowLayer) map.removeLayer(windShadowLayer);
        if (windGhostLayer) map.removeLayer(windGhostLayer);
      }
    }

    function clearWindShadow() {
      if (windShadowLayer) windShadowLayer.clearLayers();
      if (windGhostLayer) windGhostLayer.clearLayers();
    }

    // ── Snow-catch microsites (Step 3) — winter snow drifts into the lee of
    // windbreaks (same geometry as wind shelter, snow framing). Cool palette,
    // deeper catch = more saturated. Its own layer so it composes with the rest.
    var snowCatchLayer = null;
    var _SNOW_STYLE = {
      deep:     { color: '#1565c0', weight: 1, opacity: 0.6, fill: true,
                  fillColor: '#42a5f5', fillOpacity: 0.32 },
      moderate: { color: '#1976d2', weight: 1, opacity: 0.5, fill: true,
                  fillColor: '#90caf9', fillOpacity: 0.22 },
      light:    { color: '#90caf9', weight: 1, opacity: 0.4, fill: true,
                  fillColor: '#bbdefb', fillOpacity: 0.14 }
    };

    function drawSnowCatch(payload) {
      if (!snowCatchLayer) snowCatchLayer = L.layerGroup();
      snowCatchLayer.clearLayers();
      (payload && payload.bands || []).forEach(function (band) {
        (band.rings || []).forEach(function (polyRings) {
          L.polygon(polyRings, Object.assign({ interactive: false },
                    _SNOW_STYLE[band.catch] || _SNOW_STYLE.moderate))
            .addTo(snowCatchLayer);
        });
      });
      if (!map.hasLayer(snowCatchLayer)) snowCatchLayer.addTo(map);
    }

    function setSnowCatchVisible(v) {
      if (!snowCatchLayer) return;
      if (v) { snowCatchLayer.addTo(map); } else { map.removeLayer(snowCatchLayer); }
    }

    function clearSnowCatch() {
      if (snowCatchLayer) { snowCatchLayer.clearLayers(); map.removeLayer(snowCatchLayer); }
    }

    // Called from the plant drag handler (03-plants.js) so dragged plants'
    // shelter follows live. Match casters→markers ONCE at drag start (positions
    // drift each frame), then update by markerId per frame.
    var _windDrag = null;   // [{c: caster, markerId}]

    function windShadowDragStart(origins) {
      _windDrag = null;
      if (!_windShadowOn || !_windCasters.length || !origins) return;
      _windDrag = [];
      origins.forEach(function (o) {
        var best = null, bd = Infinity;
        _windCasters.forEach(function (c) {
          if (c.id == null) return;                // the house is not dragged
          var d = (c.lat - o.lat) * (c.lat - o.lat) + (c.lng - o.lng) * (c.lng - o.lng);
          if (d < bd) { bd = d; best = c; }
        });
        if (best) _windDrag.push({ c: best, markerId: o.markerId });
      });
      if (windShadowLayer && map.hasLayer(windShadowLayer)) map.removeLayer(windShadowLayer);
    }

    function windShadowApplyDrag(currentByMarkerId) {
      if (!_windDrag) return;
      _windDrag.forEach(function (e) {
        var cur = currentByMarkerId[e.markerId];
        if (cur) { e.c.lat = cur.lat; e.c.lng = cur.lng; }
      });
      _drawWindGhost();
    }

    function windShadowDragEnd() { _windDrag = null; }

    // The legend's toggle moved to 12-legend.js in V3.11, with the legend.

    // ── Site pin ──────────────────────────────────────────────────────────
    // Geocoding is the Site panel's (src/site_panel.py, src/property_data.py
    // geocode_alberta), which calls placeSitePin / clearSitePin with an address.
    // The pin is draggable; right-click to remove. Placing, dragging and removing
    // it notify Python (bridge.onSitePinPlaced / onSitePinRemoved). One that a
    // redraw puts back is `quiet`, or the site's data is asked for again (V4.90).
    var sitePinMarker = null;

    function placeSitePin(lat, lng, label, quiet) {
      if (sitePinMarker) {
        try { map.removeLayer(sitePinMarker); } catch (e) {}
        sitePinMarker = null;
      }
      sitePinMarker = L.marker([lat, lng], {
        title: label || 'Site',
        draggable: true,
        zIndexOffset: 1000,
        icon: L.icon({
          // Vendored (V2.83): relative to map.html. From unpkg the site pin,
          // step 1 of getting started, drew as nothing with no internet.
          iconUrl:    'vendor/leaflet/images/marker-icon.png',
          iconRetinaUrl: 'vendor/leaflet/images/marker-icon-2x.png',
          shadowUrl:  'vendor/leaflet/images/marker-shadow.png',
          iconSize:   [25, 41],
          iconAnchor: [12, 41],
          popupAnchor:[1, -34],
          shadowSize: [41, 41]
        })
      }).addTo(map);
      if (label) {
        sitePinMarker.bindPopup('<div class="site-pin-popup">' +
          label.replace(/</g,'&lt;') + '</div>');
      }
      sitePinMarker.on('dragend', function(){
        var p = sitePinMarker.getLatLng();
        if (bridge && bridge.onSitePinPlaced) {
          bridge.onSitePinPlaced(p.lat, p.lng, '');
        }
      });
      sitePinMarker.on('contextmenu', function(ev){
        L.DomEvent.stop(ev);
        clearSitePin(true);
      });
      if (!quiet && bridge && bridge.onSitePinPlaced) {
        bridge.onSitePinPlaced(lat, lng, label || '');
      }
    }

    function clearSitePin(notify) {
      if (sitePinMarker) {
        try { map.removeLayer(sitePinMarker); } catch (e) {}
        sitePinMarker = null;
      }
      if (notify && bridge && bridge.onSitePinRemoved) {
        bridge.onSitePinRemoved();
      }
    }

    // A pin a person just set brings the yard into view (V3.19, QF-2, R7):
    // after Pin Drop the map stayed at city scale, seven zoom levels from the
    // yard the next step draws round. Python asks for this only after a Pin
    // Drop click or a chosen address; placeSitePin never moves the map, so an
    // open or an undo does not. It never zooms out: closer than `wanted`, the
    // view stays, and only pans when the pin is off screen. The page decides,
    // because only the page knows the zoom it is at now.
    function sitePinView(current, wanted, pinInView) {
      if (!(current >= wanted)) return {move: 'zoom', zoom: wanted};
      return {move: pinInView ? 'stay' : 'pan', zoom: current};
    }

    function zoomToSitePin(lat, lng, wanted) {
      var inView = false;
      try { inView = map.getBounds().contains([lat, lng]); } catch (e) {}
      var v = sitePinView(map.getZoom(), wanted, inView);
      if (v.move === 'zoom') map.setView([lat, lng], v.zoom);
      else if (v.move === 'pan') map.panTo([lat, lng]);
    }

    function setSitePinVisible(visible) {
      if (!sitePinMarker) return;
      if (visible) sitePinMarker.addTo(map);
      else map.removeLayer(sitePinMarker);
    }

    // While pin-drop mode is armed, give the map a crosshair cursor so
    // the user has a visual "you are placing a point" affordance.
    // The pin drop leaves the mode at 'none' (Python takes the next click), so
    // the boundary asks this before treating a click as a press (V3.11).
    var _sitePinDropArmed = false;
    function setSitePinDropMode(active) {
      _sitePinDropArmed = !!active;
      try {
        map.getContainer().style.cursor = active ? 'crosshair' : '';
      } catch (e) {}
    }

    function _initSiteSearchHandlers() {
      // Site search bar moved to the Python-side Site panel; no DOM
      // handlers to wire up here. Kept as a no-op so the bootstrap
      // call sites below don't need to be conditional.
    }

    // ── QWebChannel bootstrap ─────────────────────────────────────────────────
    function initChannel() {
      if (typeof QWebChannel === 'undefined') {
        // Running outside Qt (browser dev) — skip channel
        initMap();
        _initSiteSearchHandlers();
        return;
      }
      new QWebChannel(qt.webChannelTransport, function(channel) {
        bridge = channel.objects.bridge;
        initMap();
        _initSiteSearchHandlers();
        if (bridge && bridge.onMapReady) bridge.onMapReady();
      });
    }

    window.addEventListener('load', initChannel);
