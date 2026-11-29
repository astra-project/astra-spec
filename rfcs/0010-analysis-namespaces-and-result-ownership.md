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

An analysis can divide its work into stages such as feature extraction and
classification. Each stage describes its own methods and produces outputs that
other stages can use. A universe brings those choices together across stages.
This RFC defines how to refer to a stage, select its options in a universe,
and find the resulting files and provenance.
[Issue #126](https://github.com/astra-project/astra-spec/issues/126)

## Proposal

### 1. Analysis tree

An analysis repository has a regular `astra.yaml` at its Git root. To add a
sub-analysis, put a regular `astra.yaml` in a folder in the same repository
and declare the stage's inputs, decisions, outputs and evidence there.
Sub-analyses can be siblings or nested inside one another. As with Python
packages, an intermediate folder can contribute a namespace. A folder used
only to group stages can omit the manifest.

Only the root defines or imports universes. In the Iris pipeline, the
classification stage declares the available classifiers, and the root's
`baseline` universe selects `logistic` through `classification.classifier`.

The build plan starts from the root's outputs, switches and evidence and
follows their dependencies into sub-analyses. In each universe, a local
decision needs a selection when a planned result uses it or a reached
switch depends on it. A missing selection is `MISSING_DECISION`.
[Specification](../docs/specification.md#results)

### 2. Addresses and aliases

Dotted addresses start in the referring manifest's folder. For an output
`catalog` in `stages/cleaning/astra.yaml`, the root uses
`stages.cleaning.catalog` and the sub-analysis uses `catalog`. The grouping
folder `stages/` contributes a component. The final folder's `astra.yaml`
must declare the element.

Use the optional `analyses` map to give a folder a local name. At the root,
`clean: {path: stages/cleaning}` lets references spell
`stages.cleaning.catalog` as `clean.catalog`. The `path` is relative to the
declaring file's folder and can point to a parent or sibling in the same
repository. Inside `stages/cleaning/`, `root: {path: ../..}` lets the stage
refer to the root's elements and to other stages through the root.

Validation and build planning use the resolved element. A derived universe
can therefore use an alias to override a decision that its base universe
selected by folder address. Listing both spellings in a single universe's
own `decisions` map sets the same decision twice and breaks
`DUPLICATE_ELEMENT`. [Specification](../docs/specification.md#elements)

Ids for folders on analysis paths, elements, aliases, options and universes
match `^[A-Za-z0-9_][A-Za-z0-9_-]*$`. Snake case is recommended. Lookups use
exact spelling. Within each map, across an analysis's inputs and outputs,
and among sibling folders on paths in the validation stack, names must be
unique ignoring ASCII case. An alias that matches an addressable child folder
ignoring ASCII case must resolve to that folder in the same working tree or
snapshot.
Traversal uses real directories or committed gitlinks and excludes each
analysis's `results/` and `.astra/`, including ASCII case variants.
[Specification](../docs/specification.md#rules)

### 3. Results and provenance

The `astra.yaml` that declares an output determines where its recipe runs
and where its files go. The runner uses that folder as the working directory
and the base for both paths below. Each analysis keeps its own
`.astra/records/`, including the root for the outputs it declares.

In the table, `id` is the output's local id and `u` is the universe's id in
the producing repository. References through aliases and switches lead to
the same paths as a direct reference to the output.

| Build scope | Default result path | Provenance record path | Record address |
|---|---|---|---|
| Built once | `results/{id}.{format}` | `.astra/records/{id}.json` | `id` |
| Built in universe `u` | `results/{u}/{id}.{format}` | `.astra/records/{u}/{id}.json` | `id#u` |

A grouping folder has no record store of its own. A default result path may
hold a recognized stand-in for the recorded bytes, such as a Git LFS pointer.
[Specification](../docs/specification.md#results)

### 4. Git snapshots and universe pins

An `analyses` declaration can fix a `path` at a full Git commit id. A
declaration with a Git `url` requires a full commit id in that repository.

A path or dotted address can cross into a submodule through a gitlink, the
Git tree entry that records the submodule's commit. For a working-tree
reference, read the gitlink from the containing repository's `HEAD`. For a
snapshot reference, read it from the specified commit. The gitlink also
fixes the revision for paths below the submodule root, even if the checkout
is absent or at another revision. From a submodule, reference the containing
repository by Git URL and full commit id.

A snapshot supplies read-only tracked inputs, results built once and results
pinned to producer universes. The producer selects its own decisions.
To update a result, build and commit it with its record in the producing
repository, then update the consumer's commit or gitlink.
[Specification](../docs/specification.md#elements)

Append `#u` to a reference to select the result built in universe `u`.
Look up `u` first in the referring repository's root manifest. If it has no
entry for `u`, look in the producer's root manifest at the resolved revision.
The selected universe must belong to the producing repository and revision.

If both roots define `baseline`, the consumer can give the producer's
universe a distinct local name by adding
`upstream_baseline: {analysis: upstream, universe: baseline}` to its root's
`universes` map. The reference `upstream.fit#upstream_baseline` then reads the
producer's `fit#baseline` result.
[Specification](../docs/specification.md#elements)

### 5. Validation scope

The validation stack includes the root, the starting manifest, the targets
of declarations and addresses, and manifests along the physical paths to those
targets. Validation follows references from each manifest once per working tree
or snapshot and checks folder names on those paths. A validator can check for
a manifest's presence to determine input ownership or detect alias collisions
without adding it to the stack. [Specification](../docs/specification.md#rules)

## Examples

### Iris pipeline

The Iris pipeline has two sibling sub-analyses. Feature extraction produces
`features`. Classification reads those features and the root's train-test
split using `iris: {path: ..}`, which gives it the addresses
`iris.feature_extraction.features` and `iris.split`. The root defines
`baseline` and `mlp_svm` and compares the classification accuracy in both.
The tree shows selected files after a build.
[Iris pipeline](../examples/iris_pipeline/)

```text
iris_pipeline/
├── astra.yaml
├── .astra/records/
│   ├── comparison.json
│   └── baseline/summary.json
├── results/
│   ├── comparison.json
│   └── baseline/summary.md
├── feature_extraction/
│   ├── astra.yaml
│   ├── .astra/records/baseline/features.json
│   └── results/baseline/features.npy
└── classification/
    ├── astra.yaml
    ├── .astra/records/
    │   ├── baseline/accuracy.json
    │   └── mlp_svm/accuracy.json
    └── results/
        ├── baseline/accuracy.json
        └── mlp_svm/accuracy.json
```

From the root, `classification.accuracy#baseline` reads
`classification/results/baseline/accuracy.json`. The record in
`classification/.astra/records/baseline/` names `accuracy#baseline`.
The root's `summary` reads accuracy in the universe where the summary is
built. The root's `comparison` pins both of its inputs to specific
universes, so it builds once and its paths omit the universe directory.

### Grouping folders

In this conformance case, `stage/` is a grouping folder and
`stage/inner/astra.yaml` declares `output1` and `decision1`. The root
declares `inner: {path: stage/inner}` and selects `stage.inner.decision1: a`
in `u1`. The derived universe `u2` selects `inner.decision1: b` to override
that choice.

Both `inner.output1#u1` and `stage.inner.output1#u1` read
`stage/inner/results/u1/output1.txt`. A recipe that lists both spellings
keeps both input entries in its provenance.
[Case 056](../conformance/analyses/056-one-result-through-two-addresses/)

## Implementation implications & migration

Move local universe definitions and imports to the root, qualify decision keys
and update pins. A stage with its own universes needs its own repository.
Rename invalid folders and ids, update references and alias paths, and rename
aliases that hide a different folder or revision. For a pinned tree, commit
the rename in the producing repository and update the pin.

For a per-universe sub-analysis result read at a pinned commit, try the
record in the declaring folder first. If it is absent, use the record and
byte locations from the producing revision, including any alias used in the
filename. Both layouts use `spec_version: "0.1.0"`.
[Case 138](../conformance/analyses/138-read-results-across-the-layout-change/)

## Questions or objections

**Can a build target any output directly?** An explicit target could start
a build at any level, including for an output outside the root's build
plan. Defining this behavior requires a planning rule for explicit targets
and a rule for universe selections used solely by those targets. The
current `UNUSED_DECISION` rule rejects selections that no branch of the
root plan uses.
[Specification](../docs/specification.md#rules) · [Case 092](../conformance/analyses/092-unused-nested-decision/)

## References

- Composition and provenance. [RFC 0004](0004-composition.md) · [RFC 0005](0005-result-provenance-and-layout.md)
- Universe pins and Git snapshots. [RFC 0003](0003-cross-universe-artifact-references.md) · [RFC 0007](0007-analyses-in-other-repositories.md)
- Result ownership and folder namespaces. [PR #128](https://github.com/astra-project/astra-spec/pull/128) · [PR #129](https://github.com/astra-project/astra-spec/pull/129)
