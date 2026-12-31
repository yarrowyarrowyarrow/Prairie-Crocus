"""
services.py — every outside service the app asks, credited, and what it is
sent (FN-5, V3.31; docs/homeowner/10-finishing.md §4).

Design principle P9 — see docs/DESIGN_PHILOSOPHY.md.

One table. *Where Prairie Crocus's data comes from* lists it (credit is the
licence condition on most of these: Open-Meteo's and SoilGrids' CC BY 4.0,
OpenStreetMap's ODbL), and ``tests/test_services.py`` reads every host a URL in
``src/`` or the map's scripts points at and fails on one that is neither here
nor in :data:`NOT_ASKED`, so a new service cannot arrive uncredited.

:data:`PRIVACY` is the promise: what leaves the computer, and that nothing else
does, in words the owner approved (V5.06, F423). About and *Where Prairie
Crocus's data comes from* show it through :func:`privacy_html`; the README, the
guide and the page the installers come from each hold a copy, which
``tests/test_public_pages.py`` keeps the same word for word.

Qt-free.
"""

from __future__ import annotations

import html
import re
from typing import NamedTuple


class Service(NamedTuple):
    name: str
    hosts: tuple
    used_for: str
    credit: str           # what the provider asks to be said, or the licence
    sent: str             # what the app sends it
    said_as: str = ""     # what PRIVACY calls it ("": sent nothing about you)


SERVICES: tuple = (
    Service("Open-Meteo", ("api.open-meteo.com", "archive-api.open-meteo.com"),
            "elevation, climate history, wind",
            "Weather data by Open-Meteo.com (CC BY 4.0)",
            "the pin's coordinates; and, for the height of the ground, points "
            "round the pin and across the yard",
            "Open-Meteo"),
    Service("OpenStreetMap address search (Nominatim)",
            ("nominatim.openstreetmap.org",),
            "finding your address",
            "© OpenStreetMap contributors (ODbL)",
            "the address you type, when you press Find; and a yard you click "
            "on the map, to look up its address",
            "yard you click → OpenStreetMap"),
    Service("OpenStreetMap map tiles", ("tile.openstreetmap.org",),
            "the street map",
            "© OpenStreetMap contributors (ODbL)",
            "the part of the map on screen",
            "the map's tile servers"),
    Service("Overpass API", ("overpass-api.de", "overpass.private.coffee",
                             "overpass.kumi.systems"),
            "buildings, trees and roads near the yard (Scan this area, when "
            "the map tiles do not answer)",
            "© OpenStreetMap contributors (ODbL)",
            "a box around the yard, when you ask",
            "Overpass"),
    Service("OpenFreeMap", ("tiles.openfreemap.org",),
            "buildings and streets for Scan this area (asked first since "
            "V3.95), read off OpenStreetMap's map tiles",
            "OpenFreeMap © OpenMapTiles, data © OpenStreetMap contributors "
            "(ODbL)",
            "which map tiles hold the yard, when you ask",
            "OpenFreeMap"),
    Service("Esri basemaps (World Topographic Map, World Imagery)",
            ("server.arcgisonline.com",),
            "the street map and the satellite view; for Scan this area where "
            "no city survey measured the trees, the satellite photo of the "
            "yard, to tell its evergreens from the rest",
            "Powered by Esri. Imagery: Esri, Maxar, Earthstar Geographics and "
            "the GIS User Community",
            "the part of the map on screen; for that scan, which tiles of the "
            "photo hold the yard",
            "the map's tile servers"),
    Service("ISRIC SoilGrids", ("rest.isric.org",),
            "soil, when the offline soil pack is not downloaded",
            "SoilGrids by ISRIC – World Soil Information (CC BY 4.0)",
            "the pin's coordinates",
            "SoilGrids"),
    Service("Agriculture and Agri-Food Canada",
            ("agriculture.canada.ca",),
            "the offline soil pack (Soil Landscapes of Canada), when you "
            "download it",
            "Open Government Licence – Canada",
            "nothing about you: one download"),
    Service("Natural Resources Canada (HRDEM)", ("datacube.services.geo.ca",),
            "the height of the ground in detail, where it has surveyed it",
            "Open Government Licence – Canada",
            "a box around the yard",
            "Natural Resources Canada"),
    Service("City of Edmonton Open Data",
            ("data.edmonton.ca", "api.us.socrata.com"),
            "the height of the ground in Edmonton: the bare ground of the "
            "City's LiDAR survey of June 2025, and its older 0.5 m contours "
            "where that does not answer; for Scan this area, the same survey (roof "
            "heights, tree crowns), its tree inventory (names) and its tree "
            "canopy map (evergreen or not). Its list of addresses comes with "
            "the app, so an address in it is found without asking anyone",
            "Contains information licensed under the Open Government Licence "
            "– City of Edmonton",
            "a box around the yard (for the LiDAR, which 512 m square of the "
            "survey holds it)",
            "City of Edmonton"),
    Service("Meta and WRI canopy height", (
                "dataforgood-fb-data.s3.amazonaws.com",),
            "trees for Scan this area where no city LiDAR measured them",
            "High Resolution Canopy Height Maps by Meta and WRI (CC BY 4.0)",
            "which part of its map holds the yard, when you ask",
            "Meta's canopy map"),
    Service("iNaturalist", ("inaturalist-open-data.s3.amazonaws.com",),
            "photographs of the plants and the animals",
            "each photograph's own credit and licence, shown with it",
            "which photographs you are shown",
            "iNaturalist's photo store"),
    Service("Mapbox", ("api.mapbox.com",),
            "satellite imagery with your own token (advanced, off unless "
            "you add one)",
            "© Mapbox, © OpenStreetMap",
            "the part of the map on screen, under your own account",
            "the map's tile servers"),
    Service("GitHub", ("api.github.com",),
            "Check for Updates",
            "",
            "nothing about you: asks for the latest release",
            "GitHub"),
)

#: Hosts a URL in the code names that the app does not ask while you use it:
#: ``host: why``.
NOT_ASKED: dict = {
    "github.com": "a link to the app's page, opened in your browser if you click",
    "www.openstreetmap.org": "a link in the map's credit line",
    "www.esri.com": "a link in the map's credit line",
    "www.mapbox.com": "a link in the map's credit line",
    "account.mapbox.com": "a link in Preferences, for your own token",
    "www.w3.org": "a name in an SVG drawing, never fetched",
    "www.sitemaps.org": "a name in the website's sitemap, never fetched",
    "localhost": "the computer itself",
    "127.0.0.1": "the computer itself",
    "grownativeplants.ca": "the website's own address, in its pages",
    "www.gbif.org": "links on the website's species pages",
    "www.inaturalist.org": "links on the website's species pages",
    "data.canadensys.net": "a link naming the flora checklist (VASCAN)",
    "cloud.umami.is": "website analytics, off unless the site is built with it",
    "eu.umami.is": "website analytics, off unless the site is built with it",
    "static.cloudflareinsights": "website analytics, off unless asked for",
    "plants.usda.gov": "a developer's import script, never the app",
    "plantsservices.sc.egov.usda.gov": "a developer's import script, never "
                                       "the app (growth rates, V4.19)",
}

#: The title of the words below, wherever they stand.
PRIVACY_TITLE = "What leaves your computer"

#: What leaves the computer: the words the owner approved on 26 and 27 December
#: 2026, as the list they chose on the 31st
#: (docs/feedback/2026-12-31-use-all-suggestions.txt). It is their promise: ask before changing a word of it, and change every copy with
#: it (the README, data/guide.md, both release workflows). In Markdown, as the
#: copies are, so that they can be the same.
PRIVACY = (
    "Your design stays on your computer. There is no account and no "
    "analytics. To look things up, the app sends:\n"
    "\n"
    "- The address you type or yard you click → OpenStreetMap\n"
    "- Your yard's pin → Open-Meteo and SoilGrids, for climate, wind and "
    "soil\n"
    "- A box around your yard → the City of Edmonton, Natural Resources "
    "Canada or Open-Meteo, for the height of its ground\n"
    "- **Scan this area**, the same box → OpenFreeMap (or Overpass, when "
    "that does not answer), and Meta's canopy map and Esri's satellite "
    "photos where the City has no survey\n"
    "- The part of the map on screen → the map's tile servers\n"
    "- Which photographs you are shown → iNaturalist's photo store\n"
    "- **Check for Updates** → GitHub, for the newest version\n"
    "\n"
    "Nothing else is sent, and feedback goes only when you send it. A "
    "photograph you add has its location removed.")


def privacy_html() -> str:
    """The title and the words for a window that shows rich text: what is bold
    in them bold, and their list a list."""
    words = html.escape(f"**{PRIVACY_TITLE}.** {PRIVACY}", quote=False)
    words = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", words)
    first, listed, last = words.split("\n\n")
    rows = "".join(f"<li>{row.removeprefix('- ')}</li>"
                   for row in listed.split("\n"))
    return f"{first}<ul>{rows}</ul>{last}"


def hosts() -> set:
    return {h for s in SERVICES for h in s.hosts}


