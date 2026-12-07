"""scripts/lib — modules the scripts, the review tools and the tests share,
which the app itself never imports (V3.91).

They lived in ``src/`` until V3.91, where they read as part of the app. The
3D sprite gallery and its window, the flora readers that fetch flower colours
and plant measurements, the photo importer, the colour-distance maths behind
the ecoregion palette's checks, and the nursery-list reader. Import them as
``scripts.lib.<name>``; run the gallery window with
``python -m scripts.lib.sprite_gallery_window``.

A module moves back into ``src/`` the day the app needs it.
"""
