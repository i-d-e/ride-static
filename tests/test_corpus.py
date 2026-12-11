"""Corpus discovery tests for i-d-e/ride reviews and local review bundles."""

from __future__ import annotations

from src._corpus import find_tei, iter_tei_files, ride_pdf_url, ride_tei_url
from tests._shared import needs_corpus


@needs_corpus
def test_bundle_review_is_discovered_by_folder_slug() -> None:
    """The teiCrafter pilot is the real-corpus fixture for the bundle layout."""
    path = find_tei("teicrafter-pilot")

    assert path.name == "review.xml"
    assert path.parent.name == "teicrafter-pilot"
    assert path in tuple(iter_tei_files())
    assert ride_tei_url(path) is None
    assert ride_pdf_url(path) is None


@needs_corpus
def test_published_review_resolves_raw_ride_urls() -> None:
    """Published reviews in i-d-e/ride link directly to their master TEI and PDF."""
    path = find_tei("nietzschesource")

    assert ride_tei_url(path) == (
        "https://raw.githubusercontent.com/i-d-e/ride/master/"
        "issues/issue01/nietzschesource/nietzschesource-tei.xml"
    )
    assert ride_pdf_url(path) == (
        "https://raw.githubusercontent.com/i-d-e/ride/master/"
        "issues/issue01/nietzschesource/nietzschesource.pdf"
    )
