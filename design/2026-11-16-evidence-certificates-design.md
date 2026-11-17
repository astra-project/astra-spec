# Evidence certificates: design

2026-11-16. Branch `evidence-certificates`, based on PR #115
(`quote-must-be-found`), which adds the evidence layer and `QUOTE_NOT_FOUND`.
This design goes in a separate PR stacked on #115, so #115 can merge first.

## Intent

Evidence that cites a work by `doi` can only be checked by someone who has the
work, and works are often paywalled and can't be redistributed. A
**certificate** is a record of a work, as a record is of a result: someone
who had the work checked the evidence once, and wrote down, as hashes, what
they saw, into `.astra/evidence/`. From then on a checker trusts the
certificate, as it trusts a result's record without pulling its bytes, and
nobody needs the work again unless the evidence changes.

The DOI (and `version`) is the work's provenance: it says which work. It
doesn't fix bytes: an arXiv DOI names every version, a journal's download is
often stamped per reader, an open-access copy is often the accepted
manuscript with other pages, and a PDF can be re-issued under the same DOI.
So the certificate records which copy was seen, and the quote is what carries
over to another copy.

## Goals

- Every evidence item citing a `doi` can be certified: a whole work, a
  `location`, or a `quote`.
- A checker judges such evidence from its certificate alone, with no work and
  no network, and gives it a status, as it does evidence citing a result.
- What a certificate vouches for is defined by the specification, closely
  enough that any tool holding a copy reaches the same verdict, bar
  differences in how text is extracted from a PDF.
- A certificate holds nothing of the work beyond what `astra.yaml` already
  quotes.
- Later tooling can re-check a certificate against any copy of the work.

## Non-goals

- Storing, fetching or redistributing works, or promising one can be got.
- Proving that a copy is the DOI's work (no Crossref or title check): that
  rests on the verifier's word, as a record rests on its runner's.
- Signing certificates (in-toto, Sigstore). RFC 0005 left signing out for
  records, and this leaves it out for certificates.
- A JSON-LD context for certificates. Records have one (PROV-O); a
  certificate could later map onto Web Annotation.
- astra-tools: writing certificates, checking them, re-checking them. That is
  a follow-up (below). `docs/cli.md` and `docs/getting-started.md` change
  with it, not here.
- Conformance analysis cases for the check layer: none exist yet for any
  check rule.
- Evidence citing an `artifact`: unchanged.
- Works of several files (a dataset record, say): the copy is the one file
  the verifier read, and nothing in the evidence says which file is meant.
  A known limit for now.
- Promoting works other than PDFs: the specification's prose and examples,
  and astra-tools, are about PDFs. The schema only leaves room for others
  (decision 6).

## Anti-goals

- A certificate earned by a near miss. Fuzzy matching never certifies. A
  person's sign-off, recorded as one, may later stand in for a match (left
  to an issue, below).
- Reordering evidence, or moving it to another insight, forcing a new
  verification, which would need the work again.
- Any text of a work in the repository beyond the quote its author wrote.

## Decisions made with Tom

1. **Exact, not fuzzy.** A quote is verified when it is found exactly, after a
   normalisation the specification defines. astra-tools' fuzzy match
   (RapidFuzz `partial_ratio` ≥ 70) may remain as a hint ("closest passage on
   page 7"), never as a verdict.
2. **A certificate is about the work, and a quote is a bonus.** Its core
   claim is that the work was seen; a `location` or `quote` adds what was
   found in it. Every evidence item citing a `doi` needs one, a whole-work
   citation included.
3. **One certificate per evidence item**, in `.astra/evidence/`, like a
   record per result.
4. **Named by content hash** (approach A below).
5. **The DOI is provenance**, naming the work, not bytes.
6. **PDFs are the path; other works are possible behind the scenes.** A
   certificate has an optional `media_type`: without it the copy is a PDF,
   as a `location` without `conforms_to` is a PDF fragment identifier. A
   PDF's certificate never shows it; another kind of copy names its type,
   so the 0.1 schema needn't change to certify one later. (Tom leaned to
   recording what the copy was, kept out of sight for PDFs; this reading of
   it is Claude's.)

## Approaches

**How an evidence item names its certificate.** Evidence has no id (RFC 0008
removed `Evidence.id`, since "nothing refers to one item of an insight's
evidence"; a certificate is the first thing that does).

- **A. By content hash** (chosen):
  `.astra/evidence/<sha256 of the evidence item>.json`. Reordering or moving
  evidence keeps its certificate; editing it gives a new name, so it is
  `missing` until verified again, with no comparison. Evidence cited by two
  insights shares a certificate. Costs: unreadable names; the specification
  must define the hashed form (RFC 8785); an edited item leaves its old
  certificate behind for a tool to remove.
- **B. By position**: `.astra/evidence/findings/insight1/0.json`. Readable,
  placed as records are. Inserting or reordering evidence shifts every later
  certificate, which must then be verified again, with the work: what this
  design exists to avoid.
- **C. Evidence ids again**: `.astra/evidence/insight1/smith2020.json`.
  Readable and stable under reordering. Reverses RFC 0008, changes
  `astra.yaml`'s schema, makes every author name every item, and a rename
  orphans its certificate.

Earlier choices, settled in conversation:

- **Exact or fuzzy**: exact, as above. Fuzzy would make a certificate mean
  "astra-tools found something close", and at 70 a quote with two digits
  swapped passes. Tested on real quotes below: fuzzy matching passed every
  quote turned into its negation.
- **One certificate per work, listing what was found in it, or one per
  evidence item**: per item (Tom), to stay close to records.
- **Whole-work evidence**: exempt it, warn, or require a quote; superseded by
  decision 2, as a certificate covers it too.
- **Works that aren't PDFs** (raised by the builder check). (a) PDF only:
  simplest, but DOI evidence for a dataset or an HTML-only article could
  never pass a check, and allowing it later changes required fields, which
  a 0.1 patch can't (`tools/check_patch.py`). (b) An unpaged work is one
  page: no new field, but a checker can't tell a PDF, so `pages` can't be
  required of one. (c) Record the copy's media type: every work can be
  certified and a PDF keeps its checks. Chosen: (c), with the field
  optional and meaning PDF when absent (decision 6).

### Quote matching, tested on real evidence (2026-11-17)

The test took the 66 evidence items that cite a `doi` with a `quote` in
`unions-bmodes-mystra`, an ASTRA project reproducing UNIONS-3500 Paper II.
They cite 24 works. astra-tools main's `astra paper add` fetched each work's
arXiv version. Most items cite the journal's DOI, but of the 46 quotes found
anywhere in the arXiv versions, 45 were on the page the item gives, so the
quotes were likely taken from those versions. Every matcher read the same
text, extracted by pypdf as astra-tools does. Each quote was also altered in
two ways that change its meaning. An altered quote should not be found.

- **"not" inserted**: after the first of *is, are, was, were, can, do,
  does, will, would, should, could, has, have* in `exact`; 46 items have
  one.
- **A digit changed**: the first digit in `exact`, d to d + 1 (mod 10); 9
  items have one.

| Matching | Real quotes found | "not" inserted, rejected | A digit changed, rejected |
|---|---|---|---|
| astra-tools today: fuzzy, `partial_ratio` ≥ 70 on a page | 63, and 3 more on another page | 0 of 46 | 0 of 9 |
| The specification as written | 30 | 46 of 46 | 9 of 9 |
| As written, but removing white space | 42 | 46 of 46 | 9 of 9 |
| As written, but removing white space and each hyphen between letters | 45 | 46 of 46 | 9 of 9 |

Neither fuzzy matching nor the specification as written found a quote taken
from another of the 24 works (66 of 66 rejected by each). Fuzzy matching
refuses unrelated text, then, but can't tell a passage from its negation or
from a changed number.

The specification as written misses most quotes for three reasons, none of
them the author's error:

- **pypdf glues words together or splits them**: "Amongvarious approaches
  toobtainingthecovariance", "alwa ys".
- **A `prefix` or `suffix` without the space between it and `exact`**:
  joined as written, "it." and "The" give "it.The".
- **A hyphenated word broken at its own hyphen**: "B-" at a line's end and
  "modes" on the next give "Bmodes".

Removing white space settles the first two, and removing each hyphen
between letters settles the third. It also replaces normalisation step 3,
and matches a `--` typed for a dash, as in "positions -- a common
situation". A second extractor, PyMuPDF, reached a different verdict from
pypdf on 7 of the 66 quotes under the specification as written. It reached
the same verdict on all 66 once white space is removed.

The 21 quotes still not found are the author's errors, or the maths':

- **10: a `prefix` or `suffix` not next to `exact`**. In at least 5, the
  author left out a maths symbol between them, as in a `suffix` of "-mode
  power spectra." whose "B" is missing.
- **7: maths typed in TeX**, such as `H_0`, `Ω_m` and `$C_\ell$`, where the
  PDF's text has "H0", "Ωm" and "Cl".
- **3: wording that differs from the arXiv version**: "Gaussian errors" for
  "Gaussian noise". This may be a paraphrase, or the journal's version.
- **1: on another page.**

Were only `exact` checked, with `prefix` and `suffix` only telling repeated
passages apart, as in W3C Web Annotation, 54 of the 66 would be found.

Tom agreed on 2026-11-17 to change the normalisation to remove white space,
and each hyphen between letters in prose. The specification doesn't say so
yet. Maths in quotes is covered next. Two questions are still open:

- **How `prefix` and `suffix` are checked.** Claude suggests keeping the
  strict join, since maths in quotes removes the main reason authors broke
  it.
- **A person's sign-off for a quote no rule can match.** Left to an issue,
  building on the attribution RFC (#122) if it's accepted (below).

### Maths in quotes, tested (2026-11-17)

Research quotes carry maths, and a quote keeps it in LaTeX so that it
renders (Tom). A PDF's text keeps an equation's symbols but not its layout.
pypdf gives `\xi_\pm^{E/B}(\theta)` as "ξE/B±(θ)", `C_\ell` as "Cl" and
`H_0` as "H0". No normalisation makes LaTeX equal to that text, so maths is
matched differently from prose. The rule tested:

- **Marking maths.** A quote marks inline maths as MyST does, with `$…$`.
- **Prose.** Outside maths, prose is normalised as agreed above and matched
  exactly, piece by piece, in order.
- **What a maths span shows.** Each span is turned into the characters it
  shows, through a table of about 150 standard LaTeX commands:
  - Greek letters, operators and relations;
  - accents as combining marks;
  - `\frac` as its numerator, then its denominator;
  - `_`, `^`, braces and spacing commands dropped.

  About nine folds apply to both sides, where PDFs vary, such as ′ to ' and
  ǫ to ε.
- **Order.** Those characters must be the paper's text between the
  neighbouring pieces of prose, in the order TeX sets them:
  - a base, then its superscript, then its subscript, whichever order the
    LaTeX writes them in;
  - an accent's mark before its letter;
  - a negated relation's stroke before its relation.

  No other reordering is allowed. Tom ruled out matching the characters in
  any order, which would let a/b pass for b/a.
- **The minus sign.** Maths is compared in the paper's text before the
  hyphen rule, so a minus sign between two letters (a−b) counts. A hyphen
  where prose meets maths belongs to the prose if the quote has one there
  (`pseudo-$C_\ell$`, `$N$-body`), and otherwise to the maths (`$-b$`).
- **Extraction order.** Text is extracted in the order the PDF draws it, as
  pypdf and PyMuPDF do by default. With text sorted by its position on the
  page, only 114 of the 345 quotes were found, even with maths unchecked.

The test took 345 sentences with inline maths from the arXiv LaTeX sources
of 23 of the 24 works above, 15 from each, keeping those whose maths uses
only standard commands. Each sentence was altered in the ways below, and
every version was matched against the text of both extractors.

| Matching | Found, pypdf / PyMuPDF | A digit, letter or operator changed, rejected | Order changed, rejected | A minus sign added or removed, rejected | "not" inserted, rejected |
|---|---|---|---|---|---|
| In TeX's order (the rule above) | 314 / 321 | 477 of 477 | 154 of 154 | 146 of 146 | 210 of 210 |
| In any order | 314 / 321 | 477 of 477 | 2 of 154 | 146 of 146 | 210 of 210 |
| Maths unchecked | 327 / 327 | 0 of 502 | 0 of 164 | 0 of 154 | 220 of 220 |
| astra-tools' fuzzy matching | 331 / 332 | 1 of 505 | 0 of 166 | 0 of 156 | 2 of 227 |

The order changes are operands swapped (a−b to b−a), a subscript swapped
with a superscript (x_a^b to x_b^a), and two adjacent characters swapped
(67.4 to 76.4). A row's rejected counts are of the altered versions of the
quotes it found with pypdf.

- **TeX's order costs nothing over any order.** Both extractors always give
  a superscript before its subscript. About 5% of maths spans need that
  rule, because their LaTeX writes the subscript first (`x_i^2`). Allowing
  either order was never needed, and would let x_a^b pass for x_b^a.
- **The 13 quotes that only unchecked maths finds come from how the PDFs'
  fonts extract** (with pypdf). TeX's large-symbol font comes out as
  letters: √ as "q", ∑ as "P", large brackets as "D" and "E". In a further
  test, quotes with large operators with limits were found in 3 of 27
  cases, and quotes with ≠ in 1 of 6. There a verifier can say "maths
  unreadable in this copy" rather than "not found".
- **One work's fonts defeat pypdf**, whose commas and full stops come out as
  control characters. PyMuPDF reads it.
- **Authors' own macros** appear in 13% of these sources' sentences with
  maths. A quote has to spell them out in standard LaTeX.
- **Display maths** (`$$…$$`) wasn't tested.

### A person's sign-off, left to an issue (2026-11-17)

Some quotes no rule will match, such as maths a PDF's fonts garble. Then a
person could compare the quote with the work, side by side, and sign it off.
Tom wants this as a last resort, not a way round the check.

It isn't part of this change (Tom, 2026-11-17). This change stays strict
and stands alone, without waiting on #122. An issue sets out the problem and
the fix below, to build on #122 if it's accepted. Until then, a quote no rule
matches stays uncertified. Its author can quote another passage, or keep the
evidence with its `location` alone, whose certificate vouches that the work
was seen and has that page. Loosening the matching instead would let changed
values through: with maths unchecked, no quote with a changed digit, letter
or operator was rejected.

The fix the issue proposes goes through the attribution RFC (#122):

- **Evidence items join the elements that carry `proposed_by` and
  `reviewed_by`.** #122 lists decisions, options, universes and insights.
  On an evidence item, `reviewed_by` is who checked it against its work; for
  a quote, who compared it with the passage. An insight's `reviewed_by`
  signs off its claim, not each quote, so it can't serve.
- **A certificate records that its quote was accepted by review.** Such a
  certificate is in order only if its evidence's `reviewed_by` names a
  person, not an agent. `QUOTE_NOT_FOUND` and `FALSE_CERTIFICATE` gain the
  same exception. With another copy of the work, a tool judges the quote
  afresh.
- **A sign-off covers one exact evidence item.** A certificate is named by
  its evidence item's hash, so editing the quote, or who signed it off,
  needs a new review.
- **Tooling keeps it a last resort** (astra-tools, not the specification):
  - a verifier offers a review only after the automatic check fails, and
    says why ("maths unreadable in this copy" or "not found");
  - it shows the rendered quote beside the closest passage, with fuzzy
    matching as a pointer (decision 1), and the PDF's page;
  - it writes a review into a certificate only from that comparison;
  - `astra status` reports quotes accepted by review apart from those
    found.
- **One consequence:** attribution added later to an evidence item changes
  its hash. The work is read again, and a quote signed off needs signing
  off again.

Adding sign-offs after 0.1.0 needs 0.2, since `tools/check_patch.py` freezes
the certificate schema and the rules in a patch release.

## The design

### The certificate's place

An evidence item citing a `doi` has one place for its certificate, in the
folder of the analysis whose `astra.yaml` holds it:

```text
.astra/evidence/<hex>.json
```

`<hex>` is the lowercase hexadecimal SHA-256 digest of the item's canonical
JSON: the item as `astra.yaml` gives it, read as the parse layer reads YAML
1.2 (a `version` is a number, a `doi` a string), serialised by RFC 8785 (JSON
Canonicalization Scheme), in UTF-8. The schema allows no unknown field in an
item, so the item is exactly its `doi` and any of `version`, `quote`
(`exact`, `prefix`, `suffix`) and `location` (`value`, `conforms_to`). Any
change to any of them, `prefix` and `suffix` included, gives another place.
`.astra/` is already reserved (`RESERVED_PATH`).

### The certificate's content

A UTF-8 JSON object, as a record is:

```json
{
  "spec_version": "0.1.0",
  "evidence": {
    "doi": "10.5555/12345678",
    "version": 2,
    "quote": {"exact": "the forest lost less than one point of accuracy"},
    "location": {"value": "page=6"}
  },
  "content_hash": "sha256:<hash>",
  "size": 482113,
  "pages": 14,
  "page": 6,
  "verifier": {"id": "astra-tools", "version": "0.3.0"},
  "verified": "2026-11-16T10:00:00.000Z"
}
```

| Field | Required | Meaning |
|---|---|---|
| `spec_version` | yes | The version of the specification it follows; it fixes the normalisation that was applied |
| `evidence` | yes | The evidence item, as `astra.yaml` gives it; its canonical JSON hashes to the file's name, as a record's `address` gives its place |
| `media_type` | no | The copy's media type (RFC 6838, such as `text/html`) where it isn't a PDF; without it, the copy is a PDF |
| `content_hash` | yes | SHA-256 of the copy of the work that was read (one file), `sha256:<hex>`, as a record gives a hash |
| `size` | yes | That copy's size in bytes |
| `pages` | for a PDF | That copy's page count; required without `media_type`, absent with it |
| `page` | for a PDF, with a `quote` | The page the quote was found on, from 1: the one its `location` gives, if it gives one, else the page that holds the first character of the quote's first occurrence; absent with `media_type` |
| `verifier` | yes | The tool that wrote it, `id` and `version`, as a record's `runner` |
| `verified` | yes | When, in UTC to the millisecond, as a record's times |

It holds no text of the work. `evidence.quote` is the author's own quote,
already in `astra.yaml`.

### What a certificate vouches for

A **verifier** holds a copy it takes to be the work of `doi` at `version`.
It writes a certificate only for an evidence item that breaks no rule of the
evidence layer against that copy, and every field it writes is true of that
copy. By the item's shape, it vouches that:

- **whole work** (`doi` and maybe `version` only): the work was seen;
- **`location`**: also, where it is a PDF fragment identifier (RFC 8118: no
  `conforms_to`, or `http://tools.ietf.org/rfc/rfc8118` or
  `http://tools.ietf.org/rfc/rfc3778`) with a `page=N` parameter, that the
  copy is a PDF and has page N. Other parameters and other fragment
  syntaxes are hashed with the item but not checked;
- **`quote`**: also, that the normalised `prefix + exact + suffix`, joined as
  written before normalising (W3C: the prefix is immediately before, the
  suffix immediately after), is non-empty and occurs in the normalised text
  of page N where the location gives one, else in the normalised text of the
  whole work: a PDF's pages joined by a line feed, then normalised, so a
  quote can span pages.

**The text of a work** is the text a verifier extracts from its copy, each
line break written as one line feed (U+000A): for a PDF, page by page in
reading order; for a copy of another media type, its whole text, unpaged.
The specification can't fix an extractor, and says so: two verifiers may
disagree on a passage that two extractors render differently.

**Normalisation**, applied the same way to the quote and to the text. Case is
kept; nothing is transliterated.

1. Unicode NFKC (ligatures such as `ﬁ`, full-width forms, compatibility
   superscripts and subscripts).
2. Remove each soft hyphen (U+00AD), with the line feeds right after it, if
   any, and zero-width characters (U+200B, U+200C, U+200D, U+FEFF).
3. Join a word broken across lines or pages: a hyphen (U+002D or U+2010)
   between a letter (Unicode general category L) and one or more line feeds
   that are followed by a letter is removed, with the line feeds. A word
   with a real hyphen that falls at a line end loses it; a quote can avoid
   that passage.
4. Fold typographic quotes (U+2018, U+2019, U+201A to `'`; U+201C, U+201D,
   U+201E to `"`), dashes (U+2010 to U+2015) and the minus sign (U+2212) to
   ASCII `-`.
5. Replace every run of whitespace (Unicode `White_Space`) with one space,
   and trim both ends.

### How a checker uses certificates

The check layer now sees certificates too ("also records, certificates and
results").

A check covers each evidence item citing a `doi` in the driving analysis's
`prior_insights` and `findings`. As now, a check covers a declared
analysis's evidence only where it cites a planned result: a declared
analysis's DOI evidence is checked when that analysis is checked.

Such evidence takes the status `unchanged` when its certificate is in order
(it breaks no check rule), else `missing`. Being check-layer MUSTs, both
make an error: `astra status` fails on uncertified DOI evidence, with no work
in sight.

### Rules

New and changed rows in the codes table of `docs/specification.md`
(`rules.json` follows from it).

| Layer | Code | Level | Rule |
|---|---|---|---|
| parse | `INVALID_SYNTAX` | MUST | A record **or certificate** is UTF-8 JSON text, no object repeating a name (an existing row, widened) |
| schema | `INVALID_PAGES` | MUST | A certificate without `media_type` has `pages`, and `page` exactly when its evidence has a `quote`; one with `media_type` has neither `pages` nor `page` |
| check | `MISSING_CERTIFICATE` | MUST | Evidence citing a `doi` has a certificate at its place → `missing` |
| check | `INVALID_CERTIFICATE` | MUST | The certificate parses; its minor version has a certificate schema or exceeds the checker's → `missing` |
| check | `INVALID_CERTIFICATE` | MUST | It meets that certificate schema or, if newer, the checker's open variant → `missing` |
| check | `INVALID_CERTIFICATE` | MUST | Where it has a `page` and its evidence's `location` gives a page, the two are the same → `missing` |
| check | `INVALID_CERTIFICATE` | MUST | Neither its `page` nor the page its evidence's `location` gives is more than `pages`, and with `media_type` its evidence's `location` gives no page → `missing` |
| check | `MISPLACED_CERTIFICATE` | MUST | Its `evidence` hashes to its place's name → `missing` |
| evidence | `QUOTE_NOT_FOUND` | MUST | A `quote` in evidence citing a `doi`, its `prefix`, `exact` and `suffix` joined and normalised, is non-empty and in that work's normalised text, within the page its `location` gives, if any (#115's row, reworded) |
| evidence | `PAGE_NOT_FOUND` | MUST | The page a `location` gives, in evidence citing a `doi`, is a page of that work |
| evidence | `FALSE_CERTIFICATE` | MUST | A certificate whose `content_hash` is that of the copy read is true of it, as is every certificate a verifier writes |
| runner | `UNCOMMITTED_CHANGES` | MUST | Each recipe runs in a commit's checkout changed only by records, **certificates** and recorded results (an existing row, widened) |

Why `FALSE_CERTIFICATE` is in the evidence layer: a tool holding the very
copy a certificate names can check it, so the verifier's word is checkable by
anyone with that copy. A tool holding another copy (another hash) can't, and
judges the evidence afresh by `QUOTE_NOT_FOUND` and `PAGE_NOT_FOUND`; the
differing hash is information, not an error.

Why uncommitted certificates may sit in a runner's checkout: a certificate
can't change any result, so it shouldn't block a run.

No rule covers a certificate that no evidence names (left behind by an edit):
nothing reads it, and a verifier may remove it.

### Schema and files

- `src/astra/schema/certificate.yaml`: a LinkML schema with one tree root,
  `EvidenceCertificate`, its `evidence` a class of its own,
  `CertifiedEvidence`, with a `doi` required (below).
- Generated, as for records: `project/jsonschema/certificate.schema.json` and
  `certificate.open.schema.json` (for a newer minor version), and the new
  rows in `project/rules/rules.json`. The Schema files table in the
  specification gains the two files. No JSON-LD context.
- `tools/check_patch.py`: its `SCHEMAS` gains the two certificate schemas, so
  a 0.1 patch can't change what a valid certificate is.
- `docs/specification.md`:
  - the opening paragraph names the verifier and the certificate beside the
    validator, runner, record and checker;
  - a passage on certificates (place, content, what it vouches for,
    normalisation, statuses) with a whole JSON example, near records;
  - the evidence status passage covers evidence citing a `doi`;
  - the rows above, and the layer sentence ("also records, certificates and
    results").
- `docs/llms.txt`, `docs/index.md`, `README.md`: updated where they describe
  records, `.astra/` or evidence verification (CLAUDE.md requires it).
- Tests:
  - documents `tests/data/valid/EvidenceCertificate-<nnn>-<what>.json` and
    `tests/data/invalid/…` with their `.header` files, a case for each
    schema-level rule;
  - `tests/test_specification.py` assumes one JSON root (`EXAMPLE_ROOTS`
    maps `json` to `ProvenanceRecord`): it must tell a certificate example
    from a record example;
  - a test that the specification's worked example is named by the hash of
    its evidence, computed as specified.

### The builder's calls

What was left to the builder, and how it was decided.

- **Field names** are the table's. `verifier` and `verified` stay:
  `verifier` is a tool with an `id` and a `version`, as a record's `runner`
  is, and `verified_by` would read as `generated_by`, which holds a whole
  run.
- **`evidence` is a class of its own**, `CertifiedEvidence`, not of range
  `Evidence`: a `doi`, required, and `version`, `quote` and `location` as
  `Evidence` has them, but no `artifact`. A certificate whose evidence cites
  an `artifact` is refused (`UNKNOWN_FIELD`).
- **A `doi` type.** `Evidence.doi`'s pattern moved to a type `doi` in
  `types.yaml`, which both classes take, so they check a DOI alike
  (`INVALID_VALUE`). `analysis.schema.json` keeps its constraints.
- **`pages` follows `media_type` by a schema rule**, `INVALID_PAGES`, not a
  check row: without `media_type`, a certificate has `pages`; with it, no
  `pages` and no `page`. With the two rules of the next bullet,
  `INVALID_PAGES` is five LinkML class rules. Each absent field has a rule
  of its own, as one postcondition with two absent fields would mean only
  "not both".
- **`page` follows the evidence's `quote` by a schema rule too.** The
  first `page` row's first clause, `page` exactly when the evidence has a
  `quote`, was a check row. On Tom's call of 2026-11-17 it moved into the
  schema, as two `INVALID_PAGES` class rules that reach `evidence.quote`
  through a `range_expression`: without `media_type`, a certificate whose
  evidence has a `quote` has a `page`; one whose evidence has no `quote` has
  no `page`. So any JSON Schema validator catches it, as the design prefers
  the schema where LinkML can express a rule. The move was free before
  0.1.0: after that, `tools/check_patch.py` bars a 0.1 patch from changing
  what a valid certificate is. For these rules, the generator does for the
  `quote` what it does for a field of the certificate itself. Each rule's
  guard gives the `quote` its type, so that a `quote` of the wrong type is
  reported by its type alone. Each `required` that names it has its
  `properties` beside it, so that Ajv compiles the schema under
  `strict: true`. The `page` rows left in the check layer compare
  values, which JSON Schema can't: `page` with `pages`, and with the page
  the evidence's `location` gives.
- **The `page` rows were widened** after the whole-branch review, which
  found the check layer passing a PDF's certificate whose evidence's
  `location` gives a page past `pages`, with no `quote`, and one with
  `media_type` whose evidence's `location` gives a page. A fourth
  `INVALID_CERTIFICATE` row bars both.
- **The check rows' order**: `MISSING_CERTIFICATE`, the four
  `INVALID_CERTIFICATE` rows, then `MISPLACED_CERTIFICATE`. The rows of one
  code are consecutive (`tools/rules.py`), so the `page` rows come before
  `MISPLACED_CERTIFICATE`, as `INVALID_RECORD`'s rows come before
  `MISPLACED_RECORD`.
- **`media_type: application/pdf` is refused**: the `media_type` type's
  pattern excludes it (`INVALID_VALUE`), so a PDF's certificate has one form,
  without `media_type`. The pattern is RFC 6838's type and subtype, in
  lowercase, with no parameters.
- **A `null` field can't reach the hash**: the schema refuses null in every
  field (`WRONG_TYPE`), so a valid evidence item has none to drop.
- **The normalisation** is as listed above, pinned after the whole-branch
  review so that verifiers implement it one way: a line break is a line
  feed (U+000A), a verifier writing each one it extracts as one; a letter
  is a character of Unicode general category L; a whole work's text is the
  text of its pages joined by a line feed, then normalised, so a quote can
  span pages. Step 2 takes a soft hyphen with the line feeds right after
  it: taken alone, a soft hyphen breaking `example` at a line end would
  leave `exam ple`. Steps 2 and 3 take any number of line feeds, so a word
  broken across pages rejoins even where the extractor ends each page with
  a line feed.
- **A `location` gives a page** only as a PDF fragment identifier
  (RFC 8118): one with no `conforms_to`, or with
  `http://tools.ietf.org/rfc/rfc8118` or `http://tools.ietf.org/rfc/rfc3778`
  (W3C Web Annotation's IRI for PDF). Every row that names "the page its
  `location` gives" reads it so. Were the two IRIs not listed, a `location`
  that names its PDF syntax in `conforms_to` would escape the page checks.
  The IRIs are matched exactly as written: any other IRI, even another
  spelling for RFC 8118 such as `https://www.rfc-editor.org/rfc/rfc8118`,
  is another syntax, hashed but unchecked.
- **An empty quote is never found**: a quote whose joined text, normalised,
  is empty (white space only, say) would be in any text, so the "found"
  definition and the `QUOTE_NOT_FOUND` row refuse it.
- **`prefix` and `suffix` are strict**, as W3C Web Annotation has them: the
  text right before and after `exact`, spaces included, joined to it with
  nothing between. A `prefix` without its trailing space gives a quote that
  isn't found; that is accepted as the W3C's meaning, and the field
  reference and the briefing say so.
- **"In order"** means breaking no check rule, and the Rules preamble binds
  a verifier as it binds a runner, which gives `FALSE_CERTIFICATE`'s second
  clause its force.
- **The passage** sits at the end of `## Results`, after the bullet on a
  result's name and place, so a certificate's place comes after a result's,
  which it echoes, and the bullets on results run unbroken. The evidence
  status bullet points to it with "(below)", and the runner bullet says
  "records, certificates and results", as the widened
  `UNCOMMITTED_CHANGES` row does. It gives each point a bullet of its own,
  and gives the fields by a link to the field reference, which the
  specification doesn't restate. Its example is the certificate of
  `insight2`'s evidence, which gains a `quote` for it, at the place its hash
  gives; a test recomputes the hash.
- **Datamodels and field reference**: the certificate's datamodels
  (`certificate`, `certificate_pydantic`) are generated with its schema, and
  its classes are in the field reference under their own heading
  (`tools/docgen.py` takes `--include` more than once).

## Follow-up in astra-tools

The follow-up targets astra-tools `main`, which took in the `v0.1-rebuild`
line. It verifies quotes with `astra validate --verify-evidence` (one with
`astra paper verify-quote`, several with `verify-quotes`), and its checker is
`astra status`. It has no `astra paper verify` and no `astra check`.

- The verifier judges exactly, as specified, and writes or refreshes each
  certificate it earns; the fuzzy search stays only as a hint for a quote
  not found. It removes certificates no evidence names. It could be
  `astra validate --verify-evidence` or a new `astra paper` subcommand.
- `astra status` gives evidence citing a `doi` its certificate status.
- Re-checking: the verifier, on an item that has a certificate, with a copy
  in the cache: the same hash judges `FALSE_CERTIFICATE`; another hash
  reports the difference and judges the evidence afresh.
- `EVIDENCE_PAPER_MISSING` applies only to evidence without a certificate in
  order.
- Then `docs/cli.md` and `docs/getting-started.md` here.
