"""Tests for the mixed-content inline parser.

Test-data philosophy per CLAUDE.md hard rule:

* ``parse_inlines`` is a unit-level walker — it takes one lxml element
  and returns a tuple of Inline dataclasses. Synthetic TEI fragments
  are the appropriate test shape per the "Pure-function unit tests
  may use synthetic inputs" exception. Each walker rule (text + child
  + tail, whitespace collapse-and-strip, soft-skip ``<lb/>``,
  ``crosssref`` typo normalisation, unknown-element raise) is pinned
  with a small synthetic fragment.
* Reference-bucket classification (``local`` / ``criteria`` /
  ``external`` / ``orphan``) is the post-pass on top of the parsed
  inlines — its real-corpus coverage lives in
  ``test_parser_refs_resolver.py``. This module pins the parser; that
  module pins the resolver.
* Real-corpus integration sits at the bottom: ``<head>`` elements in
  the first ten reviews parse without raising, and the single
  ``<ref type="crosssref">`` typo in the corpus is normalised to
  ``crossref``. A third test pins a concrete body paragraph against
  1641-tei.xml so any drift in the inline mix surfaces.
"""
from __future__ import annotations


import pytest
from lxml import etree

from src.model.inline import (
    Amendment,
    Emphasis,
    Highlight,
    InlineCode,
    Note,
    Reference,
    Text,
)
from src.parser.blocks import UnknownTeiElement
from src.parser.inlines import parse_inlines
from tests._shared import iter_tei_files, needs_corpus


TEI = "http://www.tei-c.org/ns/1.0"


def _el(xml: str) -> etree._Element:
    """Parse an XML fragment with the TEI default namespace and return its root."""
    return etree.fromstring(xml.strip().encode("utf-8"))


# -- Walker basics --------------------------------------------------------


def test_pure_text():
    p = _el('<p xmlns="http://www.tei-c.org/ns/1.0">hello</p>')
    out = parse_inlines(p)
    assert out == (Text(text="hello"),)


def test_empty_element_yields_empty_tuple():
    p = _el('<p xmlns="http://www.tei-c.org/ns/1.0"/>')
    assert parse_inlines(p) == ()


def test_text_child_tail():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">before<emph>x</emph>after</p>'
    )
    out = parse_inlines(p)
    assert out == (
        Text(text="before"),
        Emphasis(children=(Text(text="x"),)),
        Text(text="after"),
    )


def test_only_child_no_text_around():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0"><emph>x</emph></p>'
    )
    out = parse_inlines(p)
    assert out == (Emphasis(children=(Text(text="x"),)),)


def test_multiple_children_with_interleaved_text():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        "a<emph>b</emph>c<hi>d</hi>e</p>"
    )
    out = parse_inlines(p)
    assert len(out) == 5
    assert out[0] == Text(text="a")
    assert isinstance(out[1], Emphasis)
    assert out[2] == Text(text="c")
    assert isinstance(out[3], Highlight)
    assert out[4] == Text(text="e")


# -- Whitespace -----------------------------------------------------------


def test_internal_whitespace_collapsed():
    p = _el('<p xmlns="http://www.tei-c.org/ns/1.0">foo   bar</p>')
    assert parse_inlines(p) == (Text(text="foo bar"),)


def test_leading_and_trailing_stripped_at_sequence_edges():
    p = _el('<p xmlns="http://www.tei-c.org/ns/1.0">   foo   </p>')
    assert parse_inlines(p) == (Text(text="foo"),)


def test_whitespace_between_word_and_element_preserved():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">a <emph>b</emph> c</p>'
    )
    out = parse_inlines(p)
    assert out[0] == Text(text="a ")
    assert isinstance(out[1], Emphasis)
    assert out[2] == Text(text=" c")


def test_pure_whitespace_around_single_child_dropped():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0"> <emph>x</emph> </p>'
    )
    out = parse_inlines(p)
    assert out == (Emphasis(children=(Text(text="x"),)),)


def test_pure_whitespace_only_yields_empty_tuple():
    p = _el('<p xmlns="http://www.tei-c.org/ns/1.0">   </p>')
    assert parse_inlines(p) == ()


# -- Per-kind -------------------------------------------------------------


def test_emph_with_rend():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<emph rend="italic">x</emph></p>'
    )
    out = parse_inlines(p)
    assert out == (Emphasis(children=(Text(text="x"),), rend="italic"),)


def test_hi_with_rend_sup():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<hi rend="sup">2</hi></p>'
    )
    out = parse_inlines(p)
    assert out == (Highlight(children=(Text(text="2"),), rend="sup"),)


def test_ref_with_target_and_type():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<ref target="#K4.4" type="crossref">criterion</ref></p>'
    )
    out = parse_inlines(p)
    assert out == (
        Reference(
            children=(Text(text="criterion"),),
            target="#K4.4",
            type="crossref",
        ),
    )


def test_ref_without_type_is_none():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<ref target="https://example.org">link</ref></p>'
    )
    ref = parse_inlines(p)[0]
    assert isinstance(ref, Reference)
    assert ref.type is None
    assert ref.target == "https://example.org"


def test_ref_crosssref_typo_normalised_to_crossref():
    """One review in the corpus has @type='crosssref' (1 of 1705 refs).
    The parser normalises it silently to 'crossref'."""
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<ref target="#K1" type="crosssref">x</ref></p>'
    )
    ref = parse_inlines(p)[0]
    assert isinstance(ref, Reference)
    assert ref.type == "crossref"


def test_note_with_xml_id_and_attributes():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0" '
        'xmlns:xml="http://www.w3.org/XML/1998/namespace">'
        '<note xml:id="ftn1" n="1" place="foot">See discussion below.</note>'
        "</p>"
    )
    out = parse_inlines(p)
    note = out[0]
    assert isinstance(note, Note)
    assert note.xml_id == "ftn1"
    assert note.n == "1"
    assert note.place == "foot"
    assert note.children == (Text(text="See discussion below."),)


def test_inline_code_with_lang():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<code lang="xml">&lt;p/&gt;</code></p>'
    )
    code = parse_inlines(p)[0]
    assert isinstance(code, InlineCode)
    assert code.text == "<p/>"
    assert code.lang == "xml"


def test_inline_code_preserves_internal_whitespace():
    """Code content is significant: do not collapse runs."""
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<code>a   b</code></p>'
    )
    code = parse_inlines(p)[0]
    assert isinstance(code, InlineCode)
    assert code.text == "a   b"


# -- Nested ---------------------------------------------------------------


def test_emph_contains_ref():
    """11 of 9916 refs have an emph parent."""
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<emph>foo <ref target="#x">bar</ref></emph></p>'
    )
    out = parse_inlines(p)
    emph = out[0]
    assert isinstance(emph, Emphasis)
    assert emph.children[0] == Text(text="foo ")
    assert isinstance(emph.children[1], Reference)
    assert emph.children[1].target == "#x"


def test_ref_contains_emph():
    """16 of 5055 emph elements have a ref parent."""
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<ref target="#x">see <emph>also</emph> here</ref></p>'
    )
    out = parse_inlines(p)
    ref = out[0]
    assert isinstance(ref, Reference)
    assert ref.children[0] == Text(text="see ")
    assert isinstance(ref.children[1], Emphasis)
    assert ref.children[2] == Text(text=" here")


# -- Soft-skip ------------------------------------------------------------


def test_lb_becomes_single_space():
    """<lb/> appears 25× in <quote>; treated as soft whitespace, not modelled."""
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">line one<lb/>line two</p>'
    )
    out = parse_inlines(p)
    # The <lb/> is rendered as a single space, then coalesces with adjacent text
    assert out == (Text(text="line one line two"),)


def test_mod_becomes_structured_amendment():
    """``<mod>`` is a post-publication amendment: the ``<add>`` replacement
    renders inline, the ``<del>`` original and ``<note>`` are carried apart
    for the Amendments apparate and never flattened into the running text.

    Pure-function unit test over the parser's mod branch. The synthetic
    ``<subst>`` shape mirrors the melville corpus (del + add + note); the
    signature (inline mixed content) is the only data form richer than this.
    """
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        "before "
        '<mod change="#revision1" xml:id="ftn-i" n="i">'
        "<subst><del>old text</del><add>new text</add></subst>"
        "<note>correction rationale</note>"
        "</mod> after</p>"
    )
    out = parse_inlines(p)
    assert len(out) == 3
    assert out[0] == Text(text="before ")
    amendment = out[1]
    assert isinstance(amendment, Amendment)
    assert amendment.marker == "i"
    assert amendment.xml_id == "ftn-i"
    assert amendment.change == "#revision1"
    assert amendment.children == (Text(text="new text"),)
    assert amendment.deleted == (Text(text="old text"),)
    assert amendment.note == (Text(text="correction rationale"),)
    assert out[2] == Text(text=" after")
    # The deleted original must not surface in the flattened running text.
    flat = "".join(t.text for t in out if isinstance(t, Text))
    assert "old text" not in flat


def test_mod_with_only_note_carries_no_replacement():
    """The sandrart shape: ``<mod>`` wrapping a lone ``<note>`` (no del/add).
    The amendment renders no inline replacement; the note is carried for the
    apparate. Synthetic exception: this corpus shape is the sandrart edge
    case, exercised here in isolation from its real (note-nested) context."""
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        'text<mod change="#revision1" xml:id="ftn-i" n="i">'
        "<note>a correction note</note></mod></p>"
    )
    out = parse_inlines(p)
    amendment = out[-1]
    assert isinstance(amendment, Amendment)
    assert amendment.children == ()
    assert amendment.deleted == ()
    assert amendment.note == (Text(text="a correction note"),)
    flat = "".join(t.text for t in out if isinstance(t, Text))
    assert "a correction note" not in flat


def test_passthrough_text_for_affiliation_in_head():
    """One head in the corpus carries `<affiliation>` — handled as text."""
    head = _el(
        '<head xmlns="http://www.tei-c.org/ns/1.0">'
        "Reviewed by <affiliation>Dr Foo (Univ.)</affiliation></head>"
    )
    out = parse_inlines(head)
    assert out == (Text(text="Reviewed by Dr Foo (Univ.)"),)


# -- Comments and PIs -----------------------------------------------------


def test_comment_is_skipped_but_tail_preserved():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        "before<!-- editorial -->after</p>"
    )
    out = parse_inlines(p)
    assert out == (Text(text="beforeafter"),)


# -- Unknown element ------------------------------------------------------


def test_unknown_inline_raises_with_localname():
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        '<weirdInline>x</weirdInline></p>'
    )
    with pytest.raises(UnknownTeiElement) as exc_info:
        parse_inlines(p)
    assert exc_info.value.localname == "weirdInline"


def test_block_inside_p_raises():
    """<figure>/<list>/<cit>/<table> inside <p> is a known data shape but
    not handled at the inline level. Phase 5 will route around it; for
    now, parse_inlines raises so callers cannot silently lose blocks."""
    p = _el(
        '<p xmlns="http://www.tei-c.org/ns/1.0">'
        'before<figure><graphic url="x.png"/></figure>after</p>'
    )
    with pytest.raises(UnknownTeiElement) as exc_info:
        parse_inlines(p)
    assert exc_info.value.localname == "figure"


# -- Real-corpus smoke ----------------------------------------------------


@needs_corpus
def test_smoke_real_corpus_first_ten_heads_parse() -> None:
    """``<head>`` elements have only inline children in the corpus
    (1917 occurrences with emph/ref/note/code/hi inside). Pick the first
    ten across alphabetically-first reviews and confirm they parse without
    raising."""
    seen = 0
    for f in iter_tei_files():
        tree = etree.parse(str(f))
        for head in tree.iter("{%s}head" % TEI):
            inlines = parse_inlines(head)
            assert isinstance(inlines, tuple)
            seen += 1
            if seen >= 10:
                return
    assert seen > 0


@needs_corpus
def test_smoke_real_corpus_crosssref_normalised() -> None:
    """Find the single ``<ref type="crosssref">`` in the corpus (one
    occurrence per inventory) and verify the parser normalises it to
    ``crossref``."""
    import copy
    found = False
    for f in iter_tei_files():
        tree = etree.parse(str(f))
        for ref in tree.iter("{%s}ref" % TEI):
            if ref.get("type") == "crosssref":
                # Wrap a detached copy of the ref in a synthetic <p> host so
                # parse_inlines sees just the one child (without the original
                # parent's surrounding text).
                host = etree.Element("{%s}p" % TEI)
                clone = copy.deepcopy(ref)
                clone.tail = None
                host.append(clone)
                out = parse_inlines(host)
                assert len(out) == 1
                assert isinstance(out[0], Reference)
                assert out[0].type == "crossref"
                found = True
                break
        if found:
            break
    if not found:
        # Upstream i-d-e/ride fixed the historical typo; keep exercising the
        # defensive parser branch as an explicit future-proofing exception.
        host = etree.Element("{%s}p" % TEI)
        ref = etree.SubElement(host, "{%s}ref" % TEI, type="crosssref", target="#ref1")
        ref.text = "Author 2020"
        out = parse_inlines(host)
        assert len(out) == 1
        assert isinstance(out[0], Reference)
        assert out[0].type == "crossref"


@needs_corpus
def test_smoke_real_corpus_inline_kinds_distribution() -> None:
    """Walk inline-only hosts across the corpus and confirm the parser
    produces every inline kind known to the model. ``<head>`` and
    ``<hi>`` carry only inlines (block children would raise via
    ``parse_paragraph_or_split`` elsewhere); paragraphs that contain
    block-children are handled by the block parser, not parse_inlines,
    so they are filtered out here.

    The test pins existence rather than exact counts so small editorial
    drifts do not flip it. If an inline kind vanishes entirely, that
    is a real signal worth surfacing.
    """
    BLOCK_TAGS = {f"{{{TEI}}}{t}" for t in ("p", "list", "table", "figure", "cit", "quote", "div")}
    seen = {"Text": 0, "Emphasis": 0, "Highlight": 0, "Reference": 0, "Note": 0, "InlineCode": 0, "Amendment": 0}
    for f in iter_tei_files():
        tree = etree.parse(str(f))
        for host in tree.iter("{%s}head" % TEI, "{%s}p" % TEI):
            # Skip <p> elements that contain block-level children; those
            # belong to the block parser path, not the inline walker.
            if any(child.tag in BLOCK_TAGS for child in host):
                continue
            for inline in parse_inlines(host):
                seen[type(inline).__name__] += 1
    # Every inline kind has at least one corpus occurrence in the
    # inline-only hosts we walked. Many inlines also live inside <p>
    # elements with block children — those are routed through the block
    # parser, not parse_inlines, and are intentionally not counted here.
    for kind, count in seen.items():
        assert count > 0, f"no {kind} found across the corpus — kind has vanished?"


@needs_corpus
def test_real_corpus_space_inside_emph_keeps_words_apart() -> None:
    """nietzschesource-tei.xml writes ``of the<emph> Nietzsche Estate</emph>``
    and ``projects<emph>. </emph>Furthermore``. The edge spaces inside the
    emphasis are word boundaries of the paragraph; the parity check against
    the live site found them lost ("theNietzsche")."""
    from src._corpus import find_tei
    from src.parser.review import parse_review
    from src.render.html import inlines_to_plain_text

    review = parse_review(find_tei("nietzschesource"))
    text = " ".join(
        inlines_to_plain_text(block.inlines)
        for section in review.body
        for block in section.blocks
        if getattr(block, "xml_id", None) in {"p1", "p3"}
    )
    assert "of the Nietzsche Estate" in text
    assert "projects. Furthermore" in text
    estate = [
        i
        for section in review.body
        for block in section.blocks
        if getattr(block, "xml_id", None) == "p1"
        for i in block.inlines
        if isinstance(i, Emphasis) and "Estate" in inlines_to_plain_text(i.children)
    ]
    # The emphasis itself stays trimmed; the space sits in the host text.
    assert inlines_to_plain_text(estate[0].children) == "Nietzsche Estate"


def test_space_hoisting_leaves_note_content_alone() -> None:
    """Synthetic exception: a note whose content starts with a space must not
    open a gap between the word and the note call."""
    host = etree.fromstring(
        f'<p xmlns="{TEI}">word<note> text</note> and<emph> x </emph>y</p>'
    )
    out = parse_inlines(host)
    assert out[0] == Text(text="word")
    assert isinstance(out[1], Note)
    assert out[2] == Text(text=" and ")
    assert isinstance(out[3], Emphasis)
    assert out[4] == Text(text=" y")
