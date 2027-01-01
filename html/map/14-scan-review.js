// html/map/14-scan-review.js — the scan's review on the map (V3.96, F307).
//
// Classic script, loaded last by map.html: the shared-global model of
// html/map/*.js (see the header of 01-core.js). Nothing here runs at load but
// declarations, so node can load it (tests/test_scan_review.py).
//
// The owner: "it is impossible to know which object is being referred to so
// being able to select which to keep is not yet useful." While *What the scan
// found* is open (src/features_scan_flow.py, the calls src/scan_review_map.py
// writes):
//   - every find carries its row's number, and the words under a number wait
//     (11c-label-room.js, V5.13: "Tree" and "Building" lay beneath them);
//   - the chosen row's find is ringed, the one under the pointer lightly;
//   - an unticked find is off the map until the review closes;
//   - a click on a number is the map's own click at the find's middle
//     (bridge.onMapClick), which the review reads to choose its row;
//   - a find chosen in the list that is out of sight is brought in with the
//     map drawn back, so that the yard stays in the picture, and closing the
//     review puts the map back where it was (V5.13: it went to a neighbour's
//     house, and stayed there);
//   - what is only offered (a driveway, V5.37) is drawn here, broken until its
//     row is ticked: it is in no design yet.
// The rings take no click; a number's click is stopped there.

    var _scanTags = {};          // number -> its tag (an L.marker)
    var _scanRings = { chosen: null, hover: null };
    var _scanHidden = {};        // number -> the layers it took off the map
    var _scanOffers = {};        // number -> the outline of what is offered
    var _scanView = null;        // {home, went}: where the map was, where it was put

    function _scanPane() {
      if (!map.getPane('scanReviewPane')) {
        var pane = map.createPane('scanReviewPane');
        pane.style.zIndex = 645;    // over the runoff (640), under tooltips
      }
      return 'scanReviewPane';
    }

    // A find's own layers: a building's outline by its shape id, a tree (or a
    // building with no outline) by its kind and place, as loadStructure keeps
    // them (05-features.js).
    function scanFindLayers(spot) {
      if (spot.ring) {
        var shape = shapeLayers[spot.shape_id];
        return shape ? [shape] : [];
      }
      var out = [];
      Object.keys(structureMarkers).forEach(function(k) {
        var g = structureMarkers[k], s = g && g._pdStruct;
        if (s && s.structId === spot.struct_id &&
            Math.abs(s.lat - spot.lat) < 1e-7 &&
            Math.abs(s.lng - spot.lng) < 1e-7) out.push(g);
      });
      return out;
    }

    function _scanTagIcon(n, chosen) {
      var bg = chosen ? '#ffd54f' : '#ffffff';
      return L.divIcon({
        className: '', iconSize: [26, 26], iconAnchor: [13, 13],
        html: '<div style="box-sizing:border-box;width:26px;height:26px;' +
              'border-radius:13px;border:2px solid #1b1b1b;background:' + bg +
              ';color:#1b1b1b;font:700 12px \'Segoe UI\',Arial,sans-serif;' +
              'line-height:22px;text-align:center;cursor:pointer;' +
              'box-shadow:0 1px 3px rgba(0,0,0,0.6)">' + n + '</div>'
      });
    }

    function _scanOfferLook(offer, ticked) {
      return { color: ticked ? offer.stroke : '#ffffff', weight: 2,
               dashArray: ticked ? '' : '5 6', fillColor: offer.fill,
               fillOpacity: ticked ? offer.opacity : 0.2 };
    }

    function scanReviewShow(spots) {
      scanReviewClear();
      spots.forEach(function(spot) {
        if (spot.offer) {
          _scanOffers[spot.n] = L.polygon(spot.ring, L.extend(
            { pane: _scanPane(), interactive: false },
            _scanOfferLook(spot.offer, false)));
          _scanOffers[spot.n].addTo(map);
        }
        var tag = L.marker([spot.lat, spot.lng], {
          pane: _scanPane(), icon: _scanTagIcon(spot.n, false),
          keyboard: false, title: 'Row ' + spot.n });
        tag.on('click', function(e) {
          L.DomEvent.stop(e);
          if (bridge) bridge.onMapClick(spot.lat, spot.lng);
        });
        tag.addTo(map);
        _scanTags[spot.n] = tag;
      });
    }

    function _scanAt() {
      return { at: map.getCenter(), zoom: map.getZoom(), box: map.getBounds() };
    }

    // Whether the map still stands where the review put it: moved since, the
    // view is the person's own and is left alone.
    function _scanPutIt() {
      return !!_scanView && (_scanView.going ||
        (map.getZoom() === _scanView.went.zoom &&
         map.distance(map.getCenter(), _scanView.went.at) < 2));
    }

    function _scanGo(at, zoom) {
      _scanView.went = { at: at, zoom: zoom };
      _scanView.going = true;
      map.once('moveend', function() { if (_scanView) _scanView.going = false; });
      map.setView(at, zoom);
    }

    // The find in sight, and what the person was looking at with it.
    function _scanInSight(box) {
      if (!_scanPutIt()) _scanView = null;
      var home = _scanView ? _scanView.home : _scanAt();
      if (!_scanView && home.box.contains(box)) return;
      _scanView = _scanView || { home: home };
      if (home.box.contains(box)) { _scanGo(home.at, home.zoom); return; }
      var both = L.latLngBounds(home.box.getSouthWest(), home.box.getNorthEast())
                  .extend(box);
      _scanGo(both.getCenter(), map.getBoundsZoom(both));
    }

    function scanReviewRing(spot, how, show) {
      var slot = how === 'hover' ? 'hover' : 'chosen';
      if (_scanRings[slot]) {
        map.removeLayer(_scanRings[slot]);
        if (slot === 'chosen' && _scanRings.chosenN !== undefined) {
          var was = _scanTags[_scanRings.chosenN];
          if (was) was.setIcon(_scanTagIcon(_scanRings.chosenN, false));
        }
        _scanRings[slot] = null;
      }
      if (!spot) return;
      var style = slot === 'hover'
        ? { color: '#fff59d', weight: 3, dashArray: '6 5', fill: false }
        : { color: '#ffd54f', weight: 5, fill: false };
      style.pane = _scanPane();
      style.interactive = false;
      var layer = spot.ring ? L.polygon(spot.ring, style)
        : L.circle([spot.lat, spot.lng], L.extend({ radius: spot.radius },
                                                  style));
      layer.addTo(map);
      _scanRings[slot] = layer;
      if (show) _scanInSight(layer.getBounds());
      if (slot === 'chosen') {
        _scanRings.chosenN = spot.n;
        var tag = _scanTags[spot.n];
        if (tag) tag.setIcon(_scanTagIcon(spot.n, true));
      }
    }

    function scanReviewHide(spot, hidden) {
      if (_scanOffers[spot.n]) {
        _scanOffers[spot.n].setStyle(_scanOfferLook(spot.offer, !hidden));
        return;
      }
      var tag = _scanTags[spot.n];
      if (tag) tag.setOpacity(hidden ? 0.5 : 1);
      if (hidden) {
        if (_scanHidden[spot.n]) return;
        var gone = scanFindLayers(spot).filter(function(g) {
          return map.hasLayer(g);
        });
        gone.forEach(function(g) { map.removeLayer(g); });
        _scanHidden[spot.n] = gone;
      } else {
        (_scanHidden[spot.n] || []).forEach(function(g) { g.addTo(map); });
        delete _scanHidden[spot.n];
      }
    }

    function scanReviewClear() {
      Object.keys(_scanHidden).forEach(function(n) {
        _scanHidden[n].forEach(function(g) { g.addTo(map); });
      });
      _scanHidden = {};
      [_scanTags, _scanOffers].forEach(function(had) {
        Object.keys(had).forEach(function(n) { map.removeLayer(had[n]); });
      });
      _scanTags = {};
      _scanOffers = {};
      scanReviewRing(null, 'chosen');
      scanReviewRing(null, 'hover');
      delete _scanRings.chosenN;
      if (_scanPutIt()) map.setView(_scanView.home.at, _scanView.home.zoom);
      _scanView = null;
    }
