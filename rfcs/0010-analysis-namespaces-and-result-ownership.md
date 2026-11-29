---
rfc: "0010"
title: Repository roots, analysis namespaces and result ownership
status: Active
authors:
  - Francois Lanusse (@EiffL)
created: 2026-11-29
tracking-issue: https://github.com/astra-project/astra-spec/issues/126
superseded-by:
---

## Context

In the Iris example, the root chooses a classifier in its `baseline` universe,
and `classification/astra.yaml` defines the recipe that measures accuracy.
Earlier RFCs put the result under the analysis that chose the universe. Two
declarations of the same stage could give the same measurement two names and
two places on disk. [Iris example](../examples/iris_pipeline/)

The `v0.1.0rc2` release gave the repository root sole responsibility for
universe names. PR #128 uses that decision to let every stage keep its own
results. For each output, its folder supplies one place for the result in
each universe, however a reader spells its address. [Tagged rc2 specification](https://github.com/astra-project/astra-spec/blob/v0.1.0rc2/docs/specification.md) · [PR #128](https://github.com/astra-project/astra-spec/pull/128)

## Proposal

### What shipped in rc2

- **One set of universes per repository.** RFC 0004 let each analysis in a
  directory define universes and drive other analyses. RFC 0008 allowed a
  single declaration both to drive a stage and to read its own universes. In
  rc2 each repository has a regular `astra.yaml` at its root. Only that file
  defines or imports universes. Local stages still define decisions and
  options. The root selects the options its work uses. [RFC 0004 §§1–4](0004-composition.md) · [RFC 0008](0008-settling-the-schema-for-v0.1.md) · [PR #127](https://github.com/astra-project/astra-spec/pull/127)
- **A commit supplies recorded work.** RFC 0007 §7 allowed a consumer to
  run another revision's recipes with its own selections. An explicit commit
  now fixes the producer's inputs, selections and recorded results. A
  consumer can read tracked inputs, outputs built once and results pinned
  to a producer universe. To use another selection, build and record it in
  the producing repository, then reference that revision. This applies to
  an earlier commit of the same repository as well. [RFC 0007 §§3–7](0007-analyses-in-other-repositories.md) · [PR #127](https://github.com/astra-project/astra-spec/pull/127)
- **A stand-in can occupy a result's default location.** RFC 0005 envisaged
  large-file pointers for results, and RFC 0006 described them for inputs.
  rc2 makes the working-tree check explicit. A pointer for the recorded
  bytes satisfies the location rule even before the bytes are fetched.
  Their availability and the provenance record's status are separate
  questions. [RFC 0005 §§1, 4](0005-result-provenance-and-layout.md) · [RFC 0006 §1](0006-data-inputs.md) · [PR #118](https://github.com/astra-project/astra-spec/pull/118)
- **Output types describe the payload.** rc2 clarified the existing five
  types. In particular, a `metric` represents one quantity. In JSON it can
  be a number, a string or an object with `value` and optional
  `uncertainty`, `unit` and `label`. A whole fit with several quantities is
  `data` or, if arranged in rows and columns, a `table`. A plot is a
  `figure` and prose for a reader is a `report`. [Output type definitions](../src/astra/schema/analysis.yaml) · [PR #121](https://github.com/astra-project/astra-spec/pull/121)

### What PR #128 adds after rc2

- **Folders give elements their addresses.** The dotted paths used in
  reports and analysis files now follow the directory tree. A directory
  without an `astra.yaml` can supply an intermediate name, like a Python
  namespace package. Each component is an ordinary ASTRA id, so
  `data_stages/model_fit/astra.yaml` gives the stage the canonical address
  `data_stages.model_fit`. An optional `analyses` entry gives a folder a
  name local to the declaring file. Reached siblings must have distinct names
  ignoring ASCII case. An alias matching an addressable child folder by that
  comparison must identify the same folder in the same working tree or
  snapshot. Resolving the address first gives validation and planning one
  decision or output however it is spelled. [RFC 0002 §2](0002-decouple-reports.md) · [RFC 0004 §2](0004-composition.md)
- **One name grammar serves every component.** Use snake_case by convention.
  An existing stage such as `2MASS/model-fit/` can keep its name. The output
  reference `2MASS.model-fit.chi2#DR-2` uses dots between components and a
  hash for the universe pin. ASCII letters, digits, underscores and hyphens
  make the resulting URL path directly usable in HTML, as in
  `2MASS/model-fit/results/DR-2/chi2.json`. A name can't start with a
  hyphen, which YAML or a command could read as syntax. A label can
  display `χ²`.
  Lookups match exact spelling. Keys within every map are unique ignoring
  ASCII case, even for options, where the distinction is for readers. For
  example, `millivolt` and `megavolt` can carry the labels `mV` and `MV`.
  [Specification](../docs/specification.md#elements) · [Case 141](../conformance/analyses/141-folders-and-ids-not-in-snake-case/) · [Case 148](../conformance/analyses/148-outputs-differ-only-in-case/)
- **Pins use repository roots.** For an output reference ending in `#u`,
  first look for `u` at the root of the repository containing the reference,
  then at the producer's root at the referenced revision. If both roots define
  `baseline`, the consumer can name the producer's universe with an import
  such as `upstream_baseline: {analysis: upstream, universe: baseline}` and
  read `upstream.fit#upstream_baseline`. The producer's record still says
  `fit#baseline`. A per-universe output can be read only in a universe
  belonging to its producing repository and revision. [RFC 0003 §§1–3](0003-cross-universe-artifact-references.md) · [RFC 0008](0008-settling-the-schema-for-v0.1.md)
- **A Git submodule supplies a read-only snapshot.** Its gitlink is the
  entry in the containing repository that fixes the submodule revision,
  including for paths below its root.
  In a working tree the committed gitlink in `HEAD` supplies that revision.
  The rule also works with an absent checkout or one at a different commit.
  Build and commit a changed result in the submodule, then update the
  containing repository's gitlink. An alias can use `..` to reach a parent
  or sibling within one repository. At the submodule root that path would
  leave its repository. To read the containing repository, declare its
  hosted or `file://` Git URL and a full commit ID. [RFC 0007 §§1–4](0007-analyses-in-other-repositories.md)
- **Results live beside their recipes.** RFC 0004 already ran each recipe
  in the folder containing its `astra.yaml`. Paths supplied to the command
  work from there. The same folder now holds the result under `results/`
  and its record under `.astra/records/`, using the local output id. A
  per-universe result adds the producer's universe id as a directory in
  both places. An output built once omits that directory. [RFC 0004 §5](0004-composition.md) · [RFC 0005 §§1–3](0005-result-provenance-and-layout.md)

## Examples

In this conformance case, `stage/` is an ordinary directory.
`stage/inner/astra.yaml` defines `output1`, which uses `decision1`. The
root compares results from two universes. [Case 056](../conformance/analyses/056-one-result-through-two-addresses/)

```yaml
spec_version: "0.1.0"
analyses:
  inner: {path: stage/inner}
outputs:
  comparison:
    type: report
    format: txt
    inputs: [inner.output1#u1, stage.inner.output1#u1, inner.output1#u2]
    recipe:
      command: cat {inputs} > '{output}'
universes:
  u1: {decisions: {stage.inner.decision1: a}}
  u2: {derived_from: u1, decisions: {inner.decision1: b}}
```

The first two inputs read the same file, `stage/inner/results/u1/output1.txt`.
The third reads the result made with option `b` in `u2`. The comparison's
record keeps all three input entries as written. The derived universe can
override the inherited selection through the alias. Giving both spellings in
one universe's own `decisions` breaks `DUPLICATE_ELEMENT`, even if the
options agree.

## Implementation implications & migration

- For an older analysis with universes in a local stage, move them to the
  repository root, qualify the decision keys and update pins to the chosen
  universe names. A stage that needs independent universes can have its own
  repository. Declarations that merely repeat a child folder's name can be
  removed. Rename a stage or grouping folder containing a reserved character
  (for example, `data.stages/` to `data_stages/`) and update paths that use
  it, including any alias's `path`. For an element named `χ²`, use an id
  such as `chi2`, keep `χ²` in its label and update references to the id.
  If a pinned tree has such a folder, publish the rename in its repository
  and update the pin. Give an alias a distinct name if it hides a different
  folder or revision.
- A validator can compare resolved elements directly. A missing selection
  for a used local decision is `MISSING_DECISION` at the root. The
  driven-chain and looping-key checks (`UNDRIVEN_DECLARATION`, `LOOPING_KEY`)
  go away. An output that depends on itself still breaks `OUTPUT_CYCLE`.
  One storage location per result also retires `RESULT_IN_TWO_PLACES` and
  `CLASHING_RESULT_NAME`.
- For Iris, the root still reads `classification.accuracy#baseline`. Where
  rc2 wrote `results/baseline/classification.accuracy.json`, a new build
  writes `classification/results/baseline/accuracy.json` and
  `classification/.astra/records/baseline/accuracy.json`. The new record's
  address is `accuracy#baseline`. At a pinned commit, read the per-universe
  record in the producer's folder first. If that record is absent, use the
  record and byte locations from the producing revision, including any alias
  that formed part of the filename.
  Both layouts use `spec_version: "0.1.0"`. [Case 138](../conformance/analyses/138-read-results-across-the-layout-change/)

## Questions or objections

**How much of the tree does validation inspect?** A validator reads the
manifests along the paths reached from the root and the starting file by
declarations and addresses, and checks the folder names on those paths. It
can check whether another manifest exists to determine an input's owner
or spot an alias that hides a grouping folder. A tracked, unfinished stage
can stay outside the stack just like a package's example under `.venv/`.
The root plans builds from its outputs, switches and evidence,
following their dependencies. [Specification](../docs/specification.md#rules)

## References

- The original composition question and the release decision. [Issue #126](https://github.com/astra-project/astra-spec/issues/126) · [rc1 to rc2](https://github.com/astra-project/astra-spec/compare/v0.1.0rc1...v0.1.0rc2)
- The producer-local layout, submodule boundary and folder-addressing discussion. [PR #128](https://github.com/astra-project/astra-spec/pull/128) · [PR #129](https://github.com/astra-project/astra-spec/pull/129)
