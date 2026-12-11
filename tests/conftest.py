"""Shared pytest fixtures.

Two rules for this suite:

* it must run in CI with nothing but ``numpy`` and ``pytest`` — no solver licence, no notebook
  stack (see docs/06-limitations.md);
* it must not depend on ``custom_schedule`` being installed: the fixtures below put the
  repository (and the inner package directory) on ``sys.path`` so a clean clone works.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
for _path in (REPO_ROOT, REPO_ROOT / "custom_schedule"):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

BUNDLED_INSTANCE = REPO_ROOT / "ETL" / "agh-fis-spr17.xml"

#: A miniature but structurally complete ITC2019 instance, used by the fast unit tests.
TINY_INSTANCE = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE problem PUBLIC "-//ITC 2019//DTD Problem Format/EN"
                        "http://www.itc2019.org/competition-format.dtd">
<problem name="tiny" nrDays="5" slotsPerDay="48" nrWeeks="2">
  <optimization time="4" room="1" distribution="15" student="5"/>
  <rooms>
    <room id="1" capacity="40">
      <unavailable days="1000000" start="0" length="12" weeks="11"/>
    </room>
    <room id="2" capacity="80"/>
  </rooms>
  <courses>
    <course id="c1">
      <config id="c1-1">
        <subpart id="c1-1-1">
          <class id="c1-1-1-1" limit="30">
            <room id="1"/>
            <time days="0100000" start="12" length="12" weeks="11"/>
          </class>
        </subpart>
      </config>
    </course>
    <course id="c2">
      <config id="c2-1">
        <subpart id="c2-1-1">
          <class id="c2-1-1-1" limit="25"/>
          <class id="c2-1-1-2" limit="25" parent="c2-1-1-1"/>
        </subpart>
      </config>
    </course>
  </courses>
  <students>
    <student id="1"><course id="c1"/><course id="c2"/></student>
    <student id="2"><course id="c2"/></student>
  </students>
</problem>
"""


@pytest.fixture
def tiny_instance_path(tmp_path: Path) -> Path:
    """The miniature instance written to a temporary file."""
    path = tmp_path / "tiny.xml"
    path.write_text(TINY_INSTANCE, encoding="utf-8")
    return path


@pytest.fixture
def tiny_problem(tiny_instance_path: Path):
    """The miniature instance, parsed."""
    from ETL.problem import parse_problem_instance

    return parse_problem_instance(xml_file_path=tiny_instance_path)


@pytest.fixture(scope="session")
def bundled_instance_path() -> Path:
    """Path to the bundled real-world ITC2019 instance (skips if it was removed)."""
    if not BUNDLED_INSTANCE.is_file():
        pytest.skip(f"bundled instance not present: {BUNDLED_INSTANCE}")
    return BUNDLED_INSTANCE


@pytest.fixture(scope="session")
def bundled_problem(bundled_instance_path: Path):
    """The bundled instance, parsed once per session (it is 15 MB)."""
    from ETL.problem import parse_problem_instance

    return parse_problem_instance(xml_file_path=bundled_instance_path)
