// html/map/06c-one-picture.js — one coloured picture of the ground at a time
// (V5.13, F460).
//
// Classic script, after 06b-contours.js (see the header of 01-core.js for the
// shared-global model). Nothing here runs at load but declarations.
//
// The slope's colours, the shade, the planting zones and the ground out of the
// wind each colour the whole yard, and each stayed until its own Clear was
// found: after a walk through the Site tab four lay on one another and none
// could be read. Now one is on the map, the one asked for last.
//
// So a layer of one of these pictures is never added to the map or taken off
// it directly (tests/test_ground_picture.py reads the scripts for it): it goes
// through groundOn and groundOff, which keep what is wanted beside what is
// shown. Which picture is in front is told by Python (src/ground_picture.py),
// which knows what a person asked for and what an undo puts back; until it has
// told, every picture shows.

    var _GROUND_PICTURES = ['slope', 'shade', 'zones', 'wind'];
    var groundPicture = '';        // the one in front, or '' for any
    var _groundWanted = {};        // name → its layers, on the map or put aside

    function groundOn(name, layer) {
      var its = _groundWanted[name] || (_groundWanted[name] = []);
      if (its.indexOf(layer) < 0) its.push(layer);
      if ((!groundPicture || groundPicture === name) && !map.hasLayer(layer)) {
        layer.addTo(map);
      }
      return layer;
    }

    function groundOff(name, layer) {
      if (!layer) return;
      _groundWanted[name] = (_groundWanted[name] || []).filter(function (l) {
        return l !== layer;
      });
      map.removeLayer(layer);
    }

    // `name` in front and the others put aside: kept as they are, drawn again
    // when the design changes, and seen when they are asked for.
    function showGroundPicture(name) {
      groundPicture = _GROUND_PICTURES.indexOf(name) < 0 ? '' : name;
      _GROUND_PICTURES.forEach(function (n) {
        var front = !groundPicture || groundPicture === n;
        (_groundWanted[n] || []).forEach(function (layer) {
          if (!front) map.removeLayer(layer);
          else if (!map.hasLayer(layer)) layer.addTo(map);
        });
      });
    }
