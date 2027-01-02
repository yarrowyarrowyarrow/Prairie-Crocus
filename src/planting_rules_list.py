"""
planting_rules_list.py: the rules of ``planting_rules.py`` read, and written out
as ``docs/PLANTING_RULES.md`` (a file of its own since V5.48). Qt-free.
"""

from __future__ import annotations

import importlib
import string

from src.planting_rules import GROUPS, MODULES, RULES, Rule


def _module(short: str):
    return importlib.import_module(MODULES[short])


def fields(rule: Rule) -> list:
    """The names a rule's sentence reads, ``module.NAME``, an index dropped:
    ``rules.DRIFT_MAX[tree]`` is ``rules.DRIFT_MAX``."""
    out = []
    for _, field, _, _ in string.Formatter().parse(rule.says):
        if field:
            out.append(field.split("[")[0])
    return out


def names(rule: Rule) -> list:
    """Every ``module.NAME`` a rule rests on, its sentence's and ``also``'s,
    each once, in order."""
    seen: list = []
    for n in fields(rule) + list(rule.also):
        if n not in seen:
            seen.append(n)
    return seen


def resolve(name: str):
    """The live object ``module.NAME`` names."""
    short, attr = name.split(".", 1)
    return getattr(_module(short), attr)


def say(rule: Rule) -> str:
    """The rule's sentence with its numbers as the code has them now."""
    shorts = {n.split(".")[0] for n in fields(rule)}
    mods = {short: _module(short) for short in shorts}
    return string.Formatter().vformat(rule.says, (), mods)


def _code(name: str) -> str:
    short, attr = name.split(".", 1)
    return f"`{MODULES[short].split('.')[-1]}.{attr}`"


def markdown() -> str:
    """``docs/PLANTING_RULES.md``: every rule by group, with its reason,
    when it was set and where its numbers live."""
    out = [
        "# The rules Plan My Yard plans by",
        "",
        "*Made from `src/planting_rules.py` (F23, V4.42) by "
        "`python -m src.planting_rules > docs/PLANTING_RULES.md`: change a "
        "rule there, never here. `tests/test_planting_rules.py` fails when "
        "this file and the code differ.*",
        "",
        "A plan is what these rules make of a yard: its ground, its beds and "
        "the plants that fit it (principle 1, *encode generative rules, not "
        "fixed layouts*). Every number below is read from the code that "
        "plans. Each is a judgement with its reason, not a measurement, and "
        "each is the owner's to change. A plan cannot yet be made by other "
        "rules than these (F380).",
        "",
    ]
    for group in GROUPS:
        out += [f"## {group}", ""]
        for rule in (r for r in RULES if r.group == group):
            where = ", ".join(_code(n) for n in names(rule))
            out += [f"- **{say(rule)}**",
                    f"  {rule.why} *{rule.since}. In {where}.*", ""]
    return "\n".join(out).rstrip() + "\n"
