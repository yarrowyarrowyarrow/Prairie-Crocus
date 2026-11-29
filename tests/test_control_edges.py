"""
tests/test_control_edges.py — a field or a button shows its edge (V3.78, F203).

The V3.03 review measured the outline on text fields, dropdowns, spin boxes and
secondary buttons at 1.52:1 against the panels (``#2e4a2e``), so an empty field
was found by its placeholder or not at all. WCAG 1.4.11 asks 3:1 of what
identifies a control. The owner said yes in V3.77; the outline is ``#5a8a5a``
(3.3:1 to 4.2:1 on the panels it sits on), and a hover brightens it, never
dims it. This reads every stylesheet in ``src/`` and fails on a control block
outlined in the old colour, or hovered dimmer than it rests.
"""

import pathlib
import re
import unittest

_SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
CONTROLS = {"QLineEdit", "QComboBox", "QSpinBox", "QDoubleSpinBox", "QTextEdit",
            "QPlainTextEdit", "QPushButton", "QToolButton"}
OLD, EDGE = "#2e4a2e", "#5a8a5a"
_BORDER = re.compile(r"border(?:-color)?:\s*(?:1px solid\s*)?(#[0-9a-fA-F]{6})")


def _blocks(src: str):
    """``(selector, body)`` of every stylesheet block in a module's text."""
    for m in re.finditer(r"\{", src):
        before = src[:m.start()]
        start = max(before.rfind("}"), before.rfind('"'), before.rfind("\n"))
        selector = re.sub(r'["\s]+', " ", before[start + 1:]).strip()
        end = src.find("}", m.end())
        if end < 0:
            continue
        yield selector, src[m.end():end]


def _control(selector: str) -> bool:
    parts = [p.strip() for p in selector.split(",") if p.strip()]
    if not parts:
        return False
    for p in parts:
        bare = p.replace(":hover", "").replace(":focus", "").replace(":enabled", "")
        name = re.match(r"(Q\w+)$", bare)
        if "::" in p or ":disabled" in p or not name or name.group(1) not in CONTROLS:
            return False
    return True


class TheEdgesShow(unittest.TestCase):

    def test_no_control_is_outlined_in_the_old_colour(self):
        bad = []
        for path in sorted(_SRC.glob("*.py")):
            for selector, body in _blocks(path.read_text(encoding="utf-8")):
                if _control(selector) and ":hover" not in selector:
                    for colour in _BORDER.findall(body):
                        if colour.lower() == OLD:
                            bad.append(f"{path.name}: {selector}")
        self.assertEqual(bad, [])

    def test_a_hover_never_dims_the_edge(self):
        """A control resting on the new edge is not hovered darker than it
        (one resting on no outline, the toolbar's, may show any)."""
        dim = {"#2e4a2e", "#3a5a3a", "#4a7a4a"}
        bad = []
        for path in sorted(_SRC.glob("*.py")):
            resting = {}
            for selector, body in _blocks(path.read_text(encoding="utf-8")):
                if not _control(selector):
                    continue
                colours = [c.lower() for c in _BORDER.findall(body)]
                base = selector.replace(":hover", "").replace(":enabled", "")
                if ":hover" not in selector:
                    if colours:
                        resting[base] = colours[0]
                elif resting.get(base) == EDGE and any(c in dim for c in colours):
                    bad.append(f"{path.name}: {selector}")
        self.assertEqual(bad, [])

    def test_the_new_edge_clears_three_to_one_on_the_panels(self):
        def lum(h):
            c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        for panel in ("#1a2a1a", "#1e2e1e", "#16241a", "#142014", "#263238"):
            ratio = (lum(EDGE) + 0.05) / (lum(panel) + 0.05)
            self.assertGreaterEqual(ratio, 3.0, panel)


if __name__ == "__main__":
    unittest.main()
