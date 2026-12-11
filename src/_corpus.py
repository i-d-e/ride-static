"""Corpus path helpers — central location for TEI/schema lookups.

Published TEI reviews, PDFs, and per-issue pictures live in the master
data repository ``i-d-e/ride`` checked out alongside this repository at
``REPO_ROOT.parent / "ride"``:

    ../ride/issues/issue{NN}/{slug}/{slug}-tei.xml   published review TEI
    ../ride/issues/issue{NN}/{slug}/{slug}.pdf       published review PDF
    ../ride/issues/issue{NN}/{slug}/pictures/        review figures
    ../ride/issues/issue{NN}/metadata.yaml           issue metadata (optional)

Local draft bundles and fallback issue metadata may remain under
``issues/`` in this repository:

    issues/{N}/metadata.yaml                         fallback issue metadata
    issues/{N}/reviews/{slug}/review.xml             local draft bundle
    schema/ride.odd                                  RIDE TEI ODD customisation
    schema/ride.rng                                  compiled RelaxNG

``iter_tei_files()`` yields every review in document order (by issue
number, then by slug). ``find_tei(slug)`` resolves a slug like
``"anemoskala"`` to the file in whichever issue it sits.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterator, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
RIDE_ROOT = Path(os.environ.get("RIDE_ROOT", REPO_ROOT.parent / "ride"))
RIDE_ISSUES_ROOT = RIDE_ROOT / "issues"
LOCAL_ISSUES_ROOT = REPO_ROOT / "issues"
CORPUS_ROOT = RIDE_ISSUES_ROOT
SCHEMA_DIR = REPO_ROOT / "schema"
SCHEMA_ODD = SCHEMA_DIR / "ride.odd"
SCHEMA_RNG = SCHEMA_DIR / "ride.rng"
RIDE_RAW_BASE = "https://raw.githubusercontent.com/i-d-e/ride/master"


def _parse_issue_folder(name: str) -> int:
    if name.startswith("issue") and name[5:].isdigit():
        return int(name[5:])
    return int(name)


def _issue_sort_key(p: Path, root: Path) -> tuple[int, str]:
    try:
        relative = p.relative_to(root)
        return (_parse_issue_folder(relative.parts[0]), review_slug(p))
    except (ValueError, IndexError):
        return (10**6, p.as_posix())


def is_review_bundle(path: Path) -> bool:
    """Return whether ``path`` is ``reviews/{slug}/review.xml``."""
    return path.name == "review.xml" and path.parent.parent.name == "reviews"


def review_slug(path: Path) -> str:
    """Return the editorial slug represented by a legacy file or bundle."""
    if is_review_bundle(path):
        return path.parent.name
    return path.stem.removesuffix("-tei")


def iter_tei_files(root: Path = CORPUS_ROOT) -> Iterator[Path]:
    """Yield every published TEI review and bundle under ``root`` in editorial order.

    When called with the default ``CORPUS_ROOT`` (``../ride/issues``), local
    draft review bundles under ``issues/{N}/reviews/{slug}/review.xml`` are
    included alongside published reviews.
    """
    files: list[Path] = []
    if root.exists():
        files.extend(root.glob("issue*/*/*-tei.xml"))
        files.extend(root.glob("*/reviews/*-tei.xml"))
        files.extend(root.glob("*/reviews/*/review.xml"))
    if root.resolve() == CORPUS_ROOT.resolve() and LOCAL_ISSUES_ROOT.exists():
        seen = {p.resolve() for p in files}
        for bundle in LOCAL_ISSUES_ROOT.glob("*/reviews/*/review.xml"):
            if bundle.resolve() not in seen:
                files.append(bundle)
    yield from sorted(
        files,
        key=lambda path: _issue_sort_key(
            path,
            LOCAL_ISSUES_ROOT
            if is_review_bundle(path) and root.resolve() == CORPUS_ROOT.resolve()
            else root,
        ),
    )


def iter_draft_bundles(root: Path = LOCAL_ISSUES_ROOT) -> Iterator[Path]:
    """Yield local review bundles (``issues/{N}/reviews/{slug}/review.xml``)."""
    if not root.exists():
        return
    files = list(root.glob("*/reviews/*/review.xml"))
    yield from sorted(files, key=lambda path: _issue_sort_key(path, root))


def list_tei_files(root: Path = CORPUS_ROOT) -> list[Path]:
    return list(iter_tei_files(root))


def find_tei(slug: str, root: Path = CORPUS_ROOT) -> Path:
    """Resolve a review slug or legacy filename to its TEI source."""
    matches = [
        path for path in iter_tei_files(root) if review_slug(path) == slug or path.name == slug
    ]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        raise ValueError(f"Review slug is ambiguous in corpus: {slug}")
    raise FileNotFoundError(f"TEI review not found in corpus: {slug}")


def corpus_available(root: Path = CORPUS_ROOT) -> bool:
    """True iff at least one TEI file exists under ``root``."""
    return any(iter_tei_files(root))


def is_ride_corpus_file(path: Path, *, ride_root: Path = RIDE_ROOT) -> bool:
    """Return whether ``path`` sits inside ``ride_root / 'issues'``."""
    try:
        path.resolve().relative_to((ride_root / "issues").resolve())
        return True
    except ValueError:
        return False


def ride_raw_url(
    path: Path,
    filename: Optional[str] = None,
    *,
    ride_root: Path = RIDE_ROOT,
    raw_base: str = RIDE_RAW_BASE,
) -> Optional[str]:
    """Return the raw GitHub URL in ``i-d-e/ride`` for ``path`` or a sibling file."""
    target = path.parent / filename if filename else path
    try:
        rel = target.resolve().relative_to(ride_root.resolve())
    except ValueError:
        return None
    return f"{raw_base.rstrip('/')}/{rel.as_posix()}"


def ride_tei_url(
    path: Path,
    *,
    ride_root: Path = RIDE_ROOT,
    raw_base: str = RIDE_RAW_BASE,
) -> Optional[str]:
    """Return the raw GitHub URL for a TEI file hosted in ``i-d-e/ride``."""
    if not is_ride_corpus_file(path, ride_root=ride_root):
        return None
    return ride_raw_url(path, ride_root=ride_root, raw_base=raw_base)


def ride_pdf_url(
    path: Path,
    *,
    ride_root: Path = RIDE_ROOT,
    raw_base: str = RIDE_RAW_BASE,
) -> Optional[str]:
    """Return the raw GitHub URL for a review's sibling PDF in ``i-d-e/ride``."""
    if not is_ride_corpus_file(path, ride_root=ride_root):
        return None
    pdf_name = f"{review_slug(path)}.pdf"
    if not (path.parent / pdf_name).is_file():
        return None
    return ride_raw_url(path, pdf_name, ride_root=ride_root, raw_base=raw_base)
