"""RelaxNG validation of the editorial pages against ``schema/ride-pages.rng``.

The page parser and renderer have unit tests, but nothing asserted that the
``pages/*.xml`` sources actually satisfy the page profile they claim to.
This closes that gap: every page must validate against the hand-written
profile, so a malformed page or a construct outside the profile fails the
build's test gate rather than surfacing only at render time.

Pure schema proof, deterministic, independent of network or render output.
"""
from __future__ import annotations

from pathlib import Path

import pytest
from lxml import etree

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGES_DIR = REPO_ROOT / "pages"
PAGES_RNG = REPO_ROOT / "schema" / "ride-pages.rng"

needs_corpus = pytest.mark.skipif(
    not PAGES_DIR.is_dir() or not any(PAGES_DIR.glob("*.xml")),
    reason="page corpus not present",
)
needs_schema = pytest.mark.skipif(
    not PAGES_RNG.exists(), reason="ride-pages.rng not available"
)


def _pages() -> list[Path]:
    # rglob, not glob: nested pages (pages/about/*.xml, pages/reviewers/*.xml)
    # are real editorial pages that discover_pages() renders, so they must pass
    # the same profile gate. A top-level-only glob left half the pages
    # unvalidated against ride-pages.rng.
    return sorted(PAGES_DIR.rglob("*.xml"))


def _page_id(p: Path) -> str:
    return p.relative_to(PAGES_DIR).with_suffix("").as_posix()


@pytest.fixture(scope="module")
def pages_rng() -> etree.RelaxNG:
    return etree.RelaxNG(etree.parse(str(PAGES_RNG)))


@needs_schema
def test_schema_compiles(pages_rng: etree.RelaxNG) -> None:
    """The page profile itself is a well-formed, loadable RelaxNG grammar."""
    assert pages_rng is not None


@needs_corpus
@needs_schema
@pytest.mark.parametrize("page", _pages(), ids=_page_id)
def test_page_validates_against_profile(page: Path, pages_rng: etree.RelaxNG) -> None:
    """Each editorial page satisfies ``schema/ride-pages.rng`` exactly."""
    doc = etree.parse(str(page))
    pages_rng.assertValid(doc)
