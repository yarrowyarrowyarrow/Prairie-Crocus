"""
tests/_support.py — what more than one test module needs (V3.90).

The slow tier
-------------
A test that takes ten seconds or more is marked ``@slow("why")`` and skipped
unless ``RUN_SLOW=1`` is set, which ``scripts/run_tests.py --all`` does and CI
runs. At a desk the everyday run leaves them out: the website builds, the
re-derivations from the 18 MB point cache, and the 3D render probes, which
between them were half of the suite's time (V3.90 plan, T3).

What is slow was measured, not guessed: a test or a class whose setup took
ten seconds or more on the V3.90 measurement. A cheap test stays in the fast
tier even when it drives a browser, and an expensive one moves out even when
it reads only data. When one gets slow, mark it here rather than leaving the
everyday run to absorb it; when one gets fast, take the mark off.

The skip reason begins ``slow tier``, which is how ``run_tests.py`` counts these
apart from the skips ``--max-skips`` guards: a missing dependency must still
fail CI, and leaving the slow tier out at a desk is not one.
"""

from __future__ import annotations

import os
import unittest

SLOW_TIER = "slow tier"


def run_slow() -> bool:
    """Whether this run includes the slow tier."""
    return os.environ.get("RUN_SLOW") == "1"


def slow(why: str):
    """Mark a test, or a class, as slow tier. A marked class runs neither its
    tests nor its ``setUpClass``, which is usually where the time is."""
    return unittest.skipUnless(
        run_slow(),
        f"{SLOW_TIER}: {why} (RUN_SLOW=1 or scripts/run_tests.py --all)")
