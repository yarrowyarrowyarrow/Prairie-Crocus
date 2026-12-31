// html/map/15-bed-preview.js — the beds a plan would lay (V5.29, F567).
//
// Classic script, loaded last by map.html: the shared-global model of
// html/map/*.js (see the header of 01-core.js). Nothing here runs at load but
// declarations, so node can load it (tests/test_bed_preview.py).
//
// *Plan my yard* lays beds in a yard that has none, and shows them here before
// anything is kept (src/bed_preview_flow.py, the calls src/bed_preview.py
// writes). They are not in the design: dashed, see-through and numbered, over
// all that is, so a person can see what is under them in the satellite picture.
//   - A click on a bed leaves it out, or puts it back. It goes to Python as the
//     map's own click at the bed's number (bridge.onMapClick), wherever in the
//     bed it was, which no other click can be.
//   - With a tool in hand the click is the tool's: a driveway can be drawn
//     across a bed, and the beds are then laid round it. The numbers let the
//     pointer through then, for Leaflet gives a marker's click the marker's own
//     place: a corner put down on one landed at its middle.
//   - A plan that is being replaced is faint under them until they close.

    var _bedPreview = [];        // the layers it drew
    var _bedPreviewFaded = [];   // the panes it made faint

    function _bedPreviewPane(name, z) {
      if (!map.getPane(name)) map.createPane(name).style.zIndex = z;
      return name;
    }

    function _bedPreviewTag(n, on) {
      return L.divIcon({
        className: '', iconSize: [28, 28], iconAnchor: [14, 14],
        html: '<div style="box-sizing:border-box;width:28px;height:28px;' +
              'border-radius:14px;border:2px ' + (on ? 'solid #1b1b1b' : 'dashed #ffffff') +
              ';background:' + (on ? '#ffd54f' : 'rgba(27,27,27,0.75)') +
              ';color:' + (on ? '#1b1b1b' : '#ffffff') +
              ';font:700 13px \'Segoe UI\',Arial,sans-serif;line-height:24px;' +
              'text-align:center;cursor:pointer;' +
              'box-shadow:0 1px 3px rgba(0,0,0,0.6)">' + n + '</div>'
      });
    }

    // How a bed is drawn: earth inside a pale dashed line, or the line alone.
    function _bedPreviewStyle(on) {
      return { pane: _bedPreviewPane('bedPreviewPane', 641), interactive: true,
               color: on ? '#fff3c4' : '#cfd8dc', weight: on ? 3 : 2,
               opacity: on ? 1 : 0.8, dashArray: on ? '9 6' : '3 7',
               fillColor: '#6d4c41', fillOpacity: on ? 0.55 : 0.04 };
    }

    function _bedPreviewNumbers() {
      _bedPreview.forEach(function(layer) {
        if (layer.getIcon) layer.getElement().style.pointerEvents = toolInHand() ? 'none' : '';
      });
    }

    function bedPreviewShow(beds, look, fade) {
      bedPreviewClear();
      map.getContainer().addEventListener('mousemove', _bedPreviewNumbers, true);
      beds.forEach(function(bed) {
        function pressed(e) {
          if (toolInHand()) return;
          L.DomEvent.stop(e);
          if (bridge) bridge.onMapClick(bed.lat, bed.lng);
        }
        var area = L.polygon(bed.ring, _bedPreviewStyle(bed.on));
        var tag = L.marker([bed.lat, bed.lng], {
          pane: _bedPreviewPane('bedPreviewTagPane', 646), keyboard: false,
          icon: _bedPreviewTag(bed.n, bed.on), bubblingMouseEvents: true,
          title: 'Bed ' + bed.n + (bed.on ? ': click to leave it out'
                                          : ': click to put it back') });
        [area, tag].forEach(function(layer) {
          layer.on('click', pressed);
          layer.addTo(map);
          _bedPreview.push(layer);
        });
      });
      if (fade) _bedPreviewFaded = ['overlayPane', 'areasPane'].filter(function(name) {
        var pane = map.getPane(name);
        if (pane) pane.style.opacity = 0.35;
        return !!pane;
      });
      if (look && beds.length) _bedPreviewInSight(beds);
    }

    // The beds in sight, with the yard round them; a person who has them all in
    // sight already keeps the view they have. Not at its very edge: the line
    // above the map, on its way in, takes some of it.
    function _bedPreviewInSight(beds) {
      var box = L.latLngBounds([]);
      beds.forEach(function(bed) { box.extend(bed.ring); });
      if (!map.getBounds().pad(-0.1).contains(box) ||
          map.getBoundsZoom(box) - map.getZoom() > 2)
        map.fitBounds(box.pad(0.3), { animate: false });
    }

    function bedPreviewClear() {
      map.getContainer().removeEventListener('mousemove', _bedPreviewNumbers, true);
      _bedPreview.forEach(function(layer) { map.removeLayer(layer); });
      _bedPreview = [];
      _bedPreviewFaded.forEach(function(name) { map.getPane(name).style.opacity = ''; });
      _bedPreviewFaded = [];
    }
