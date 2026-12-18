"""A short story column is only a note, never an error: `check` must not push a writer to add detail
(docs/CRAFT_RULES.md). An overflowing column is still an error."""
import datetime as dt
import json
import os

from ygc import checks, edition

ROOT = edition.ROOT
GCP = os.path.join(ROOT, "editions", "global-citizen-plus", "issues", "2026", "2026-10-28.json")
FULL = os.path.join(ROOT, "editions", "junior-daily", "issues", "2026", "2026-10-28.json")
TODAY = dt.date(2026, 12, 18)


def short():
    """A filled paper with its lead story cut to one paragraph, leaving that column half empty."""
    issue = json.load(open(GCP, encoding="utf-8"))
    issue["blocks"]["lead"]["body"] = issue["blocks"]["lead"]["body"][:1]
    return issue


def fit(eid, issue, d, archive=False):
    r = checks.Report()
    checks.check_fit(edition.load(eid), issue, r, d, archive)
    return r


def test_a_half_empty_story_column_is_only_a_note():
    for d, archive in ((TODAY, False), (TODAY, True), (None, False)):
        r = fit("global-citizen-plus", short(), d, archive)
        assert not [e for e in r.errors if "lines short" in e]
        notes = [n for n in r.notes if "lines short" in n]
        assert notes and any("(lead)" in n for n in notes) and all("never pad" in n for n in notes)


def test_a_full_paper_passes():
    assert not fit("global-citizen-plus", json.load(open(GCP, encoding="utf-8")), TODAY).errors
    assert not fit("junior-daily", json.load(open(FULL, encoding="utf-8")), TODAY).errors


def test_an_overflowing_column_is_still_an_error():
    issue = json.load(open(GCP, encoding="utf-8"))
    issue["blocks"]["lead"]["body"] = issue["blocks"]["lead"]["body"] * 3
    assert [e for e in fit("global-citizen-plus", issue, TODAY).errors if "OVER" in e]
