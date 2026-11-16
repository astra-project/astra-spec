# Evidence certificates Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the evidence certificate to the ASTRA specification: a third kind of document (after `astra.yaml` and the record), its LinkML schema and generated contract, its rules, and the specification's text.

**Architecture:** A new LinkML module `certificate.yaml`, with one tree root `EvidenceCertificate`, generated into `certificate.schema.json` and `certificate.open.schema.json` exactly as `provenance.yaml` is. Its schema-layer codes come from new rows of the specification's codes table, as every code does (`tools/rules.py`). Every place that wires the record's schema in (justfile, tools, tests, wheel) wires the certificate's in beside it. The check, evidence and runner rows, and the specification's prose, follow once the document exists.

**Tech Stack:** LinkML 1.12.1, JSON Schema 2019-09, `just`, `uv`, pytest, markdown-it-py (rules extraction).

**Spec:** `design/2026-11-16-evidence-certificates-design.md` (read it first; this plan argues from it).

## Global Constraints

- Work in the worktree `/home/r/Projects/LightconeResearch/worktrees/evidence-certificates/astra-spec`, branch `evidence-certificates` (stacked on PR #115's `quote-must-be-found`). Never push.
- Every commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- After any schema change: `just gen-schema gen-python gen-doc`, then commit `project/` and `src/astra/datamodel/` (CLAUDE.md). `just check-generated` passes at the end of every task.
- `just test` passes at the end of every task (`uv run python -m pytest` for a quicker loop once the contract is generated).
- The codes table of `docs/specification.md` is a strict format (`tools/rules.py` docstring): one sentence per Rule cell, no RFC 2119 keyword in capitals other than the row's level, check rows with exactly one `→`, the rows of one code consecutive, under one layer row.
- Names, fixed here for every task:
  - LinkML module `src/astra/schema/certificate.yaml`, `name: certificate`, `id: https://w3id.org/astra/certificate`.
  - Classes `EvidenceCertificate` (tree root), `CertifiedEvidence`, `Verifier`.
  - Generated `project/jsonschema/certificate.schema.json` and `certificate.open.schema.json`, `$id` `https://w3id.org/astra/{series}/certificate.schema.json` and `…/certificate.open.schema.json`.
  - Fixtures `tests/data/valid/EvidenceCertificate-<nnn>-<what>.json` (001 up) and `tests/data/invalid/EvidenceCertificate-<nnn>-<what>.json` (301 up), each invalid one with its `.header`.
  - Certificate fields: `spec_version`, `evidence`, `media_type`, `content_hash`, `size`, `pages`, `page`, `verifier` (`id`, `version`), `verified`. (`verifier`/`verified` are kept, not renamed `verified_by`.)
  - New types in `types.yaml`: `doi`, `media_type`.
  - New schema-layer code: `INVALID_PAGES`.
  - New check codes: `MISSING_CERTIFICATE`, `INVALID_CERTIFICATE`, `MISPLACED_CERTIFICATE`. New evidence codes: `PAGE_NOT_FOUND`, `FALSE_CERTIFICATE`.
  - A certificate's place: `.astra/evidence/<hex>.json`.
- No new runtime or dev dependency. No JSON-LD context for certificates. Don't touch `docs/cli.md`, `docs/getting-started.md`, or the classes of `provenance.yaml`.
- `analysis.schema.json` and the record's two schemas keep every constraint they have (only `description` text may change).

## Review Focus

1. **A quote with non-ASCII text** (curly quotes, Greek, `é`): the certificate's name hashes its UTF-8 characters, not `\u` escapes. Pinned in Task 4 (`test_canonical_json_writes_characters_not_escapes`).
2. **`media_type: application/pdf` written out**: refused (`INVALID_VALUE`), so a PDF's certificate has one form. Pinned in Task 2 (invalid fixture 306, and `test_types` rejects it).
3. **A certificate whose evidence cites an `artifact`**: refused (`UNKNOWN_FIELD` at `/evidence`). Pinned in Task 2 (invalid fixture 302).
4. **A certificate of a newer minor version with fields 0.1 doesn't know**: passes the open schema, while every known field is still checked. Pinned in Task 2 (open-variant negative cases, as for records).
5. **`page` or `pages` of 0**: refused (`INVALID_VALUE`); pages count from 1. Pinned in Task 2 (invalid fixture 307 and negative cases).

---

### Task 1: A `doi` type shared by every evidence

The certificate's evidence must check its `doi` exactly as `astra.yaml`'s does. Today `Evidence.doi` writes its own pattern; move it to a named type so both use one.

**Files:**
- Modify: `src/astra/schema/types.yaml` (add type `doi`)
- Modify: `src/astra/schema/insight.yaml` (`Evidence.doi`: `range: doi`, its `pattern` and `annotations` removed)
- Modify: `tests/generator/types_harness.yaml` (a `doi` slot, as `content_hash` has)
- Modify: `tests/test_types.py` (`TABLE["doi"]`)
- Modify: `tests/test_constraints.py` (remove `FACETS[("Evidence", "doi")]`)
- Modify: `tests/test_contract.py` (`TYPED[("Evidence", "doi")] = "doi"`)

**Interfaces:**
- Produces: the type `doi` in `types.yaml`, `typeof: string`, pattern `'^10\.[0-9]+(\.[0-9]+)*/(?!$)'`, annotation `rule: INVALID_VALUE`, with `Evidence.doi`'s current description moved onto it. Task 2's `CertifiedEvidence.doi` uses it.

- [ ] **Step 1: Move the facets.** In `tests/test_types.py`, add `TABLE["doi"] = (accepted, rejected)` with the two value lists of `FACETS[("Evidence", "doi")]` in `tests/test_constraints.py` (accepted first), each rejected list ending with a value plus `"\n"` as the other types do (`"10.1234/x\n"` is already there). Remove that `FACETS` entry. Add `("Evidence", "doi"): "doi"` to `TYPED` in `tests/test_contract.py`. Add a `doi` slot with `range: doi` to `tests/generator/types_harness.yaml`.

- [ ] **Step 2: Run the tests to see them fail.**
Run: `uv run python -m pytest tests/test_types.py tests/test_contract.py tests/test_constraints.py -q`
Expected: FAIL (no type `doi` in the harness's schema; `Evidence.doi` writes a pattern with no facets; `TYPED` names a type the slot doesn't take).

- [ ] **Step 3: Add the type `doi` to `types.yaml` and make `Evidence.doi` take it.**

- [ ] **Step 4: Regenerate and check that the contract keeps its constraints.**
Run: `just gen-schema gen-python gen-doc && git diff --stat project/ src/astra/datamodel/ && git diff project/rules/rules.json`
Expected: `rules.json` has no diff; `analysis.schema.json` has no diff, or only `description` lines. Any other change means the type is generated differently from the slot's own pattern: stop and report.

- [ ] **Step 5: Run the whole suite.**
Run: `just test`
Expected: PASS.

- [ ] **Step 6: Commit.**
```bash
git add src/astra/schema tests project src/astra/datamodel
git commit -m "Schema: a doi type, which evidence takes"
```

---

### Task 2: The certificate document: schema, contract and fixtures

**Files:**
- Create: `src/astra/schema/certificate.yaml`
- Modify: `src/astra/schema/types.yaml` (type `media_type`)
- Modify: `project.justfile` (`gen-schema`: two schemas, and `tools/rules.py`'s arguments)
- Modify: `tools/check_patch.py` (`SCHEMAS`)
- Modify: `docs/specification.md` (parse and schema rows; Schema files table)
- Create: `tests/data/valid/EvidenceCertificate-001-full.json`, `-002-whole-work.json`, `-003-other-media-type.json`
- Create: `tests/data/invalid/EvidenceCertificate-301-…` to `-307-…` (`.json` and `.header` each)
- Modify: `tests/conftest.py` (`_SCHEMA_NAMES`), `tests/test_fixtures.py` (`SUFFIXES`), `tests/test_contract.py` (schema→root map, `CLOSED`, minimal document per root, module list, `TYPED`), `tests/test_rules.py` (`SCHEMAS`, a `CERTIFICATE`/`CERTIFICATE_OPEN` base, `OUTPUT_SCHEMAS`), `tests/test_constraints.py` (`BASES`, `NEGATIVE` cases, `SCHEMAS`, open-variant test), `tests/test_types.py` (`TABLE["media_type"]`), `tests/generator/types_harness.yaml`, `tests/test_package.py` (`ARTEFACTS`), `tests/test_specification.py` (module list at line 58)
- Modify: `conformance/README.md`, `project/README.md`

**Interfaces:**
- Consumes: type `doi` (Task 1); `TextQuoteSelector`, `FragmentSelector` from `insight.yaml`; types `spec_version`, `content_hash`, `timestamp` from `types.yaml`.
- Produces: the committed `certificate.schema.json` and `certificate.open.schema.json`; `validator("EvidenceCertificate", closed=…)` in `tests/conftest.py`; the fixture `EvidenceCertificate-001-full.json`, which Tasks 3 and 4 read.

The schema, as `certificate.yaml` defines it (descriptions in the style of `provenance.yaml`, from the design's field table):

| Class | Field | Range | Required | Constraint |
|---|---|---|---|---|
| `EvidenceCertificate` (`tree_root: true`) | `spec_version` | `spec_version` | yes | |
| | `evidence` | `CertifiedEvidence`, inlined | yes | |
| | `media_type` | `media_type` | no | |
| | `content_hash` | `content_hash` | yes | |
| | `size` | integer | yes | `minimum_value: 0` |
| | `pages` | integer | no | `minimum_value: 1` |
| | `page` | integer | no | `minimum_value: 1` |
| | `verifier` | `Verifier`, inlined | yes | |
| | `verified` | `timestamp` | yes | |
| `CertifiedEvidence` | `doi` | `doi` | yes | |
| | `version` | integer | no | `minimum_value: 1` |
| | `quote` | `TextQuoteSelector`, inlined | no | |
| | `location` | `FragmentSelector`, inlined | no | |
| `Verifier` | `id` | string | yes | |
| | `version` | string | yes | |

Two class rules on `EvidenceCertificate`, each annotated `rule: INVALID_PAGES`: without `media_type`, `pages` is present; with `media_type`, `pages` and `page` are absent.

The type `media_type`: `typeof: string`, pattern `'^(?!application/pdf$)[a-z0-9][a-z0-9!#$&^_.+-]*/[a-z0-9][a-z0-9!#$&^_.+-]*$'`, `rule: INVALID_VALUE`, described as an RFC 6838 type and subtype in lowercase, without parameters, never `application/pdf` (a PDF's certificate leaves `media_type` out).

- [ ] **Step 1: Write the fixtures.**
  - `valid/EvidenceCertificate-001-full.json`: the design's example: `evidence` `{doi: "10.5555/12345678", version: 2, quote: {prefix: "In every experiment, ", exact: "the forest lost less than one point of accuracy"}, location: {value: "page=6"}}`, `content_hash` a `sha256:` + 64 hex, `size` 482113, `pages` 14, `page` 6, `verifier` `{id: "astra-tools", version: "0.3.0"}`, `verified` `"2026-11-16T10:00:00.000Z"`.
  - `valid/EvidenceCertificate-002-whole-work.json`: `evidence` `{doi: "10.978.8889637/173"}`, `pages`, no `page`.
  - `valid/EvidenceCertificate-003-other-media-type.json`: `media_type: "text/html"`, a `quote`, no `pages` or `page`.
  - Invalid, each breaking one rule (header `# rule:` / `# fails at:`):
    | File | Edit of 001 | Rule | Fails at |
    |---|---|---|---|
    | `301-no-evidence` | delete `evidence` | `MISSING_FIELD` | `(root)` |
    | `302-evidence-with-artifact` | add `evidence.artifact: "output1"` | `UNKNOWN_FIELD` | `/evidence` |
    | `303-evidence-without-doi` | delete `evidence.doi` | `MISSING_FIELD` | `/evidence` |
    | `304-pdf-without-pages` | delete `pages` | `INVALID_PAGES` | `(root)` |
    | `305-pages-with-media-type` | add `media_type: "text/html"` | `INVALID_PAGES` | `(root)` |
    | `306-media-type-pdf` | in 003, set `media_type: "application/pdf"` | `INVALID_VALUE` | `/media_type` |
    | `307-page-zero` | set `page: 0` | `INVALID_VALUE` | `/page` |
  - `tests/test_types.py`: `TABLE["media_type"]` accepts `"text/html"`, `"text/plain"`, `"application/epub+zip"`, `"application/vnd.ms-excel"`; rejects `"application/pdf"`, `"Text/HTML"`, `"text"`, `"text/"`, `"/html"`, `"text/html; charset=utf-8"`, `"text/html\n"`. Add a `media_type` slot to `tests/generator/types_harness.yaml`.

- [ ] **Step 2: Wire the tests to the new root.**
`_SCHEMA_NAMES["EvidenceCertificate"] = "certificate"`; `SUFFIXES["EvidenceCertificate"] = ".json"`; in `test_contract.py` map both certificate schemas to `EvidenceCertificate`, add `certificate.schema.json` to `CLOSED`, give `EvidenceCertificate` the minimal document `EvidenceCertificate-002-whole-work.json`, add `"certificate"` to the module list (line 121), and add `TYPED` entries `("EvidenceCertificate", "spec_version"): "spec_version"`, `("EvidenceCertificate", "media_type"): "media_type"`, `("EvidenceCertificate", "content_hash"): "content_hash"`, `("EvidenceCertificate", "verified"): "timestamp"`, `("CertifiedEvidence", "doi"): "doi"`; in `test_rules.py` add both schemas to `SCHEMAS` (module `certificate`), their `$id` bases, and `OUTPUT_SCHEMAS["EvidenceCertificate"]`; in `test_constraints.py` add both schemas to `SCHEMAS` (`("EvidenceCertificate", True/False)`), `BASES["certificate"] = "EvidenceCertificate-001-full.json"`, and run the open-variant test over certificate cases as over `RECORD_CASES`; in `test_package.py` add `astra/schema/certificate.yaml` and the two JSON Schemas to `ARTEFACTS`; add `"certificate"` to the module tuple in `test_specification.py` line 58.

- [ ] **Step 3: Run the tests to see them fail.**
Run: `uv run python -m pytest tests -q -x`
Expected: FAIL, first on the missing `project/jsonschema/certificate.schema.json`.

- [ ] **Step 4: Write `certificate.yaml` and the type `media_type`** as the table above says.

- [ ] **Step 5: Add the parse and schema rows**, so `tools/rules.py` accepts the codes the new schema gives. In `docs/specification.md`'s codes table:
  - parse: the record row becomes `A record or a certificate is UTF-8 JSON text, no object repeating a name`.
  - schema, after the record's `MISSING_FIELD` row: `` `MISSING_FIELD` | MUST | A certificate has every field but `media_type`, `pages` and `page`, and its `evidence` a `doi` ``.
  - schema, the `INVALID_VALUE` rows: add `media type` to the forms (`Every `spec_version`, hash, IRI, time, `doi`, `url`, location `value` and media type has its form`), and `` `pages` and `page` ≥ 1 `` to the minimums.
  - schema, after `INVALID_EVIDENCE_SOURCE`: `` `INVALID_PAGES` | MUST | A certificate without `media_type` has `pages`, and one with `media_type` has neither `pages` nor `page` ``.
  - Schema files table: `certificate.schema.json` (the JSON Schema of a certificate) and `certificate.open.schema.json` (the same, but allowing fields it doesn't define, for certificates of a newer minor version).

- [ ] **Step 6: Generate the contract.** In `project.justfile`'s `gen-schema`, add the two `jsonschema_generator.py` lines for `certificate.yaml` (closed, and `--not-closed`), and pass `{{staged_schema_dir}}/certificate.yaml` and both new JSON Schemas to `tools/rules.py`. Add both names to `tools/check_patch.py`'s `SCHEMAS`.
Run: `just gen-schema`
Expected: `project/jsonschema/certificate.schema.json` and `certificate.open.schema.json` exist; `rules.json` has `INVALID_PAGES` and error-map keys under the certificate schemas' `$id`s.

- [ ] **Step 7: Write the negative cases.** In `tests/test_constraints.py`, under `# --- A certificate (`EvidenceCertificate`) ---`, add `Case("certificate", …)` rows, as the record's are, until both meta-tests pass for the two certificate schemas: at least the root as `[]` (`WRONG_TYPE`); each required field deleted (`MISSING_FIELD`), `evidence/doi`, `verifier/id`, `verifier/version` included; an unknown field at the root and in `evidence` and `verifier` (`UNKNOWN_FIELD`); a wrong type for each field; an invalid value for `spec_version`, `content_hash`, `verified`, `media_type`, `evidence/doi`, and `-1` for `size`, `0` for `pages`, `page` and `evidence/version`; and both `INVALID_PAGES` rules.
Run: `uv run python -m pytest tests/test_constraints.py -q -k "certificate or every"`
Expected: PASS, `test_every_keyword_of_the_error_map_is_reached[certificate.schema.json]` and `test_every_required_field_is_reached[…certificate…]` included.

- [ ] **Step 8: Describe the new document kind** in `conformance/README.md` (a certificate, named `EvidenceCertificate-<nnn>-<what>.json`, checked against `certificate.schema.json`) and `project/README.md` (the third root and its two JSON Schemas).

- [ ] **Step 9: Run the whole suite.**
Run: `just gen-schema gen-python gen-doc && just test && just check-generated`
Expected: PASS. (The field reference and datamodels don't include the certificate yet: Task 3.)

- [ ] **Step 10: Commit.**
```bash
git add src/astra/schema project tools/check_patch.py project.justfile docs/specification.md tests conformance/README.md
git commit -m "Schema: the evidence certificate, its JSON Schemas and fixtures"
```

---

### Task 3: The certificate in the field reference, the datamodels and the wheel

`gen-doc` takes one `--include` (LinkML's `Generator.include`, merged into the view with `schemaview.merge_schema`), and the index template lists that schema's classes under its own heading. The certificate is a second such schema.

**Files:**
- Modify: `justfile` (`gen-doc`, `gen-python`, `gen-project`, `_test-schema`, `_gen-yaml`, and their comments)
- Modify: `tools/docgen.py` (a further included schema)
- Modify: `linkml-templates/index.md.jinja2` (one heading per included schema)
- Create (generated): `src/astra/datamodel/certificate.py`, `certificate_pydantic.py`
- Modify: `tests/test_models.py`, `tests/test_package.py`, `tests/test_site.py`
- Modify: `README.md` (line 97: the datamodels of the three documents), `src/astra/schema/README.md` (if it lists the modules), `docs/community.md` line 50 (`{types,analysis,insight,provenance,certificate}.yaml`)

**Interfaces:**
- Consumes: `certificate.yaml` (Task 2).
- Produces: `astra.datamodel.certificate.EvidenceCertificate`, `astra.datamodel.certificate_pydantic.EvidenceCertificate`; `docs/schema/certificate.yaml` (merged model).

- [ ] **Step 1: Write the failing tests.**
  - `tests/test_models.py`: `MODELS["EvidenceCertificate"] = certificate_pydantic.EvidenceCertificate`, `DATACLASSES["EvidenceCertificate"] = certificate.EvidenceCertificate`, the compiled-file list gains `certificate.py` and `certificate_pydantic.py`, and the root of a fixture comes from its file name's prefix (`path.name.split("-")[0]`), not its suffix.
  - `tests/test_package.py`: `ARTEFACTS` gains `astra/datamodel/certificate.py` and `astra/datamodel/certificate_pydantic.py`.
  - `tests/test_site.py`: `test_index_lists_the_record_classes_apart` also expects the certificate schema's title (or name) as a heading holding `classes_of("certificate")`; the merged-models test expects `"certificate.yaml": (classes_of("certificate"), "EvidenceCertificate")`.

- [ ] **Step 2: Run them to see them fail.**
Run: `uv run python -m pytest tests/test_models.py tests/test_package.py -q`
Expected: FAIL (`ImportError: cannot import name 'certificate'`). (`test_site.py` is skipped without `site/`; it is checked in Step 5.)

- [ ] **Step 3: Wire the justfile.** In each of `gen-python`, `gen-project` (dataclasses, Pydantic, Java, TypeScript, OWL), `_test-schema` and `_gen-yaml`, repeat the `provenance.yaml` line for `certificate.yaml` (Pydantic output `certificate_pydantic.py`, merged model `certificate.yaml`), and update the comments that say "both roots" to name three.

- [ ] **Step 4: Let `gen-doc` include the certificate schema.** `tools/docgen.py` accepts `--include` more than once: LinkML's generator takes the first, and the wrapper merges each further one into the view the same way and exposes all of them to the template (for example as `gen.includes`). In `index.md.jinja2`, `class_rows` takes the included schema and lists its classes, and the template writes one heading per included schema, in the order given. The analysis document's table keeps only classes in no included schema. `gen-doc` passes `--include …/provenance.yaml --include …/certificate.yaml`.

- [ ] **Step 5: Regenerate, build the site and run the tests.**
Run: `just gen-schema gen-python gen-doc && just test && just check-generated && just docs-strict && uv run python -m pytest tests/test_site.py -q`
Expected: PASS, `test_site.py` not skipped (`docs-strict` builds `site/`).

- [ ] **Step 6: Commit.**
```bash
git add justfile tools/docgen.py linkml-templates src/astra/datamodel tests README.md src/astra/schema/README.md docs/community.md
git commit -m "Docs and models: the certificate in the field reference, the datamodels and the wheel"
```

---

### Task 4: The specification: certificates, their statuses and their rules

**Files:**
- Modify: `docs/specification.md`
- Modify: `tests/conftest.py` (`canonical_json`, `certificate_name`)
- Modify: `tests/test_specification.py` (whole examples of two JSON roots; the worked example's name)
- Modify (generated): `project/rules/rules.json`

**Interfaces:**
- Consumes: `validator("EvidenceCertificate")` (Task 2).
- Produces, in `tests/conftest.py`:
  - `canonical_json(value: Any) -> bytes`: `json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")`. Its docstring says why this is RFC 8785 for an evidence item: its names are ASCII (so code-point order is UTF-16 order), its numbers integers, and Python escapes exactly the characters RFC 8785 escapes, control characters as lowercase `\u00xx`.
  - `certificate_name(evidence: dict[str, Any]) -> str`: `hashlib.sha256(canonical_json(evidence)).hexdigest()`.

- [ ] **Step 1: Write the failing tests.**
```python
def test_canonical_json_orders_names_and_drops_white_space():
    assert canonical_json({"version": 2, "doi": "10.5555/12345678"}) == b'{"doi":"10.5555/12345678","version":2}'

def test_canonical_json_writes_characters_not_escapes():
    assert canonical_json({"exact": "a’b é α"}) == '{"exact":"a’b é α"}'.encode("utf-8")

def test_canonical_json_escapes_control_characters_in_lowercase():
    assert canonical_json({"exact": "a\u001fb\n"}) == b'{"exact":"a\\u001fb\\n"}'

def test_the_worked_example_is_named_by_its_evidence():
    """The certificate the specification shows whole is at `.astra/evidence/<hex>.json`, `<hex>` its evidence's name."""
    (example,) = [e for e in WHOLE_EXAMPLES if root(e) == "EvidenceCertificate"]
    assert f".astra/evidence/{certificate_name(example.document['evidence'])}.json" in SPECIFICATION.read_text(encoding="utf-8")
```
In `test_specification.py`, replace `EXAMPLE_ROOTS` by `root(example) -> str`: `"Analysis"` for YAML, `"EvidenceCertificate"` for a JSON object with `evidence`, else `"ProvenanceRecord"`; validate each whole example with `validator(root(example))`; `test_specification_has_whole_examples` expects all three roots.

- [ ] **Step 2: Run them to see them fail.**
Run: `uv run python -m pytest tests/test_specification.py -q`
Expected: FAIL (`canonical_json` not defined; no certificate example).

- [ ] **Step 3: Add `canonical_json` and `certificate_name` to `tests/conftest.py`.**

- [ ] **Step 4: Write the certificates passage**, in the specification's own style (short declarative bullets, bold for a defined term, a worked example), after the records and checker bullets of `## Results`. It says, each in a sentence or two:
  - A **verifier**, holding a copy it takes to be the work of a `doi` at its `version`, writes a **certificate** for an evidence item citing that `doi` that breaks no evidence rule against the copy: a record of the work, as a record is of a result.
  - Its **place**, in the folder of the analysis whose `astra.yaml` holds the item: `.astra/evidence/<hex>.json`, `<hex>` the lowercase hex SHA-256 of the item's RFC 8785 canonical JSON, the item read as the parse layer reads YAML.
  - Its fields, by reference to the field reference, and that it holds no text of the work but the item's own quote.
  - What it vouches for: a whole work was seen; a `page=N` location is a page of a PDF copy; a quote is found as defined below. Other fragment parameters and syntaxes are hashed, not checked.
  - **The text of a work**: what a verifier extracts from the copy, a PDF's page by page, another copy whole; extractors differ, and so may verifiers on a passage they render differently.
  - **Normalisation**: the design's five steps, listed in full, applied alike to the quote (`prefix`, `exact` and `suffix` joined as written) and the text; case kept. A quote is found where its normalised joined text occurs in the normalised text of the page its location gives, else of the whole work, its pages joined by a line break.
  - A worked JSON example: a certificate whose `evidence` is exactly `insight2`'s item in the Elements snippet, to which that snippet gains a `quote` (`exact` only); its `content_hash` `sha256:<hash>`; its place written with the real `<hex>` that `certificate_name` gives for that `evidence` (compute it with `uv run python -c` importing `tests/conftest.py`'s function).
  - A media type: absent for a PDF; another copy names its type and has no pages.

- [ ] **Step 5: Update what the passage changes elsewhere.**
  - The opening paragraph: after the checker, "and a **verifier**, which has a work that evidence cites, writes a **certificate** of what it found in it".
  - The Rules preamble: `also records and results (check)` becomes `also records, certificates and results (check)`.
  - The evidence status bullet: "Evidence citing a `doi` takes `unchanged` where its certificate is in order, else `missing`. A check covers the driving analysis's evidence citing a `doi`; a declared analysis's is checked when that analysis is."
  - The codes table, check layer, after `STALE_EVIDENCE`, in this order (the three `INVALID_CERTIFICATE` rows consecutive):
    | Code | Level | Rule |
    |---|---|---|
    | `MISSING_CERTIFICATE` | MUST | Evidence citing a `doi` has a certificate at its place → `missing` |
    | `INVALID_CERTIFICATE` | MUST | The certificate parses; its minor version has a certificate schema or exceeds the checker's → `missing` |
    | `INVALID_CERTIFICATE` | MUST | It meets that certificate schema or, if newer, the checker's open variant → `missing` |
    | `INVALID_CERTIFICATE` | MUST | Without `media_type`, it has `page` exactly when its evidence has a `quote`, that page being the one its `location` gives, if any, and no more than `pages` → `missing` |
    | `MISPLACED_CERTIFICATE` | MUST | Its `evidence` hashes to its place's name → `missing` |
  - Evidence layer: `QUOTE_NOT_FOUND` becomes `` A `quote` in evidence citing a `doi`, its `prefix`, `exact` and `suffix` joined and normalised, is in that work's normalised text, within the page its `location` gives, if any ``; then `` `PAGE_NOT_FOUND` | MUST | The page a `location` gives, in evidence citing a `doi`, is a page of that work ``; then `` `FALSE_CERTIFICATE` | MUST | A certificate whose `content_hash` is that of the copy read is true of it, as is every certificate a verifier writes ``.
  - Runner layer: `UNCOMMITTED_CHANGES`'s first row becomes `Each recipe runs in a commit's checkout changed only by records, certificates and recorded results`.

- [ ] **Step 6: Regenerate and run the tests.**
Run: `just gen-schema && uv run python -m pytest tests/test_specification.py tests/test_rules.py -q && just test && just check-generated`
Expected: PASS; `rules.json` has the five new codes and the reworded rows.

- [ ] **Step 7: Commit.**
```bash
git add docs/specification.md tests project/rules/rules.json
git commit -m "Specification: certificates, the statuses they give evidence, and their rules"
```

---

### Task 5: The briefing and landing pages

**Files:**
- Modify: `docs/llms.txt` (the Insight / Evidence concept line 15, the layout at lines 55–64, evidence guidance at lines 89–93)
- Modify: `docs/index.md`, `README.md` only where they describe `.astra/`, records, or how evidence is verified (CLAUDE.md)

- [ ] **Step 1: Update `docs/llms.txt`.** The layout gains `.astra/evidence/ # a verifier's certificate of each evidence item citing a doi`; the evidence guidance says a verifier with the paper writes a certificate once, that `astra check` then judges the quote from it with no paper, and that editing a quote, `prefix`, `suffix`, `location`, `doi` or `version` needs a new certificate.
- [ ] **Step 2: Check `docs/index.md` and `README.md`** for any description of `.astra/` or of verifying evidence, and add certificates beside records where there is one. Change nothing else.
- [ ] **Step 3: Run the suite.**
Run: `just test`
Expected: PASS (`test_package.py` ships `docs/llms.txt`).
- [ ] **Step 4: Commit.**
```bash
git add docs/llms.txt docs/index.md README.md
git commit -m "Docs: certificates in the agent briefing"
```

---

### Task 6: Close out the design

- [ ] **Step 1: Record the builder's calls in the design doc.** In `design/2026-11-16-evidence-certificates-design.md`, replace "Left to the builder" with what was decided: field names kept; the passage's place; the `page` consistency row kept in the check layer (it reads `evidence.quote`, which a LinkML class rule can't); `application/pdf` refused by the `media_type` pattern; `null` fields can't reach the hash, as the schema refuses null; the `doi` type; the check rows' order.
- [ ] **Step 2: Final checks.**
Run: `just test && just check-generated && just lint`
Expected: PASS.
- [ ] **Step 3: Commit.**
```bash
git add design/2026-11-16-evidence-certificates-design.md
git commit -m "Design: the builder's calls on evidence certificates"
```
