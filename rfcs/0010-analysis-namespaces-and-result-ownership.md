---
rfc: "0010"
title: Repository roots, analysis namespaces and result ownership
status: Accepted
authors:
  - Francois Lanusse (@EiffL)
  - Tom Charnock (@tomcharnock-lightcone)
created: 2026-11-29
tracking-issue: https://github.com/astra-project/astra-spec/issues/126
superseded-by:
---

## Context

An analysis can divide its work into stages such as feature extraction and
classification. Each stage describes its own methods and produces outputs that
other stages can use. A universe brings those choices together across stages.
An analysis can also build on the work of another team, in another
repository, or on its own work at an earlier commit. This RFC sets out how an
analysis refers to its stages and to other analyses, how a universe selects
their options, and which results exist and where they and their provenance
go, so that every choice stays explicit and every result can be checked
against how it was made.
[Issue #126](https://github.com/astra-project/astra-spec/issues/126)

The aim is a small set of rules that authors and tools can follow. What the
rules don't describe is unsupported by omission: it can be added later, if a
need shows up, without breaking an analysis that follows them.

This RFC replaces the parts of earlier RFCs that these rules change:

- [RFC 0004](0004-composition.md): in §1, a sub-analysis that is a git
  submodule; §3, *Universes across analyses*; §4, *Which universe a reference
  reads*; and §5, *Results live with the universe that produced them*
- [RFC 0005](0005-result-provenance-and-layout.md): §1, *Where results and
  their records go*, and, in §2, what a record's `address` is
- [RFC 0007](0007-analyses-in-other-repositories.md): §7, *Driving an
  analysis from a commit*
- [RFC 0008](0008-settling-the-schema-for-v0.1.md): *A pin is read in the
  file it is written in*, *Imports* and *One declaration both drives and
  reads*
- [RFC 0003](0003-cross-universe-artifact-references.md): in §1, that an
  effective selection breaks no `requires` or `incompatible_with`
- [RFC 0005](0005-result-provenance-and-layout.md): in §4, that a check
  covers each planned result

## Proposal

1. Only the analysis at the top of a repository has universes.
2. A sub-analysis can't be at the top of a git repository.
3. Anything declared at a commit is read only.
4. A pin `#u` always resolves at the root the result belongs to.
5. Analyses are reached only through `analyses` declarations.
6. Results live beside their recipes.
7. A universe sets every decision of the analysis and its sub-analyses.
8. Which results get built is up to the runner.

### 1. Analyses and sub-analyses

An analysis is a git repository with an `astra.yaml` at its top. It can have
sub-analyses: folders below its top, in the same repository, each with its
own `astra.yaml`, siblings or nested inside one another. A folder is a
sub-analysis once the analysis, or one of its sub-analyses, declares it
without a commit, and it is then a part of the analysis rather than an
analysis of its own. The analysis is their **root**. An analysis is
validated and built from its top, together with its sub-analyses.

A repository's commits are what fix an analysis's state. A sub-analysis is
therefore in its root's repository, and never at the top of one (rule 2), so
that one commit fixes the root and all its sub-analyses. A declared `path`
stays in its repository: it goes neither above the top nor into another
repository (`DECLARATION_OUTSIDE_REPOSITORY`). An analysis at the top of
another repository is a root, with universes and a history of its own, and
is declared by `url` at a commit:

```yaml
analyses:
  upstream: {url: <repository>, commit: <id>}
```

Changing such an analysis means forking it, changing it, pushing the fork and
declaring the fork in its place:

```yaml
analyses:
  upstream: {url: <fork>, commit: <new id>}
```

### 2. Addresses

An element's address is the declarations that lead to it, if any, then its
id, joined by dots, read from the folder of the `astra.yaml` it is written
in. A pinned address adds `#` and a universe's id (section 5). Each `analyses` entry gives a
local name to a folder, by a `path` from the declaring folder (such as a
child, `..` or a sibling), or to a repository, by `url`, much as an import
does in a programming language. A folder is part of an address only through
such a declaration (rule 5). A remote, a parent, a sibling or a commit needs a
declaration anyway, so requiring one for a child too keeps one way to reach an
analysis, and ties each `astra.yaml` to the paths it reads.

```yaml
# stage/astra.yaml
analyses:
  parent: {path: ..}
  other: {path: ../other}
outputs:
  output3:
    inputs: [parent.input1, other.output4]
    ...
```

From the root, `stage.output3` names this `output3`. In `stage/astra.yaml` it
is `output3`, and `parent.input1` and `other.output4` name the root's `input1`
and the `output4` of the sibling folder `other/`.

A folder that only groups stages is a sub-analysis like any other: its
`astra.yaml` declares the stages it groups, so that `stages.cleaning` reaches
one of them from the root (see Examples).

One folder, in the working tree or at a commit, is one root or one
sub-analysis, however it is declared. Two spellings of an address,
such as `cleaning.decision1` and `stages.cleaning.decision1`, therefore name
the same element. Setting both in one universe's own `decisions` sets one
decision twice and breaks `DUPLICATE_ELEMENT`.

### 3. Universes and switches

A universe is one complete set of choices for a whole analysis, so only the
root has universes (rule 1). It sets every decision of the root and its
sub-analyses (rule 7), its root's by id and its sub-analyses' by address, and
leaving one unset breaks `MISSING_DECISION`:

```yaml
# astra.yaml, the root
analyses:
  stage: {path: stage}
universes:
  u1:
    decisions: {decision1: a, stage.decision2: b}
```

Here `u1` selects `a` for the root's own `decision1`, and `b` for the
`decision2` that `stage/astra.yaml` declares. Each decision has one selection
in each universe, made in one place. An output that lists decisions, or reads
without a pin something that varies between universes, has results per
universe; any other output has one result. The specification gives each
result an identity, its output and universe; a runner builds them.

A switch is an alias. It makes nothing, so it has a map of its own,
`switches`, beside `outputs`. In each universe it takes the case of the
option its decision selects, and reading it reads what that case names:

```yaml
switches:
  switch2:
    decision: decision1
    cases: {a: fast.fit, b: slow.fit}
```

Every universe sets `fast.decision5` and `slow.decision5`, both `fit`s have
a result in every universe, and `switch2` picks which one is read. Where a
switch has no case for the option selected, that branch doesn't exist in
that universe, and neither does anything that reads the switch without a
pin. Evidence cites an output, which has results of its own, and not a
switch.

### 4. Results and provenance

The `astra.yaml` that declares an output determines where its recipe runs and
where its files go (rule 6). The runner uses that folder as the working
directory and the base for both paths below. Each analysis keeps its own
`.astra/records/`, including the root for the outputs it declares.

In the table, `id` is the output's id in its own `astra.yaml` and `u` is the
id of a universe of its root.

| Result | Default result path | Provenance record path | Record address |
|---|---|---|---|
| the one result | `results/{id}.{format}` | `.astra/records/{id}.{format}.json` | `id` |
| in universe `u` | `results/{u}/{id}.{format}` | `.astra/records/{u}/{id}.{format}.json` | `id#u` |

A record is named after its result's file, with `.json` added, so that each
can be found from the other.

Every route to an output, through any declaration or switch, leads to the
same paths, so a result has one place and one record, however it is reached.
A default result path may hold a recognized stand-in for the recorded bytes,
such as a Git LFS pointer.

Which results get built is up to the runner (rule 8). A runner builds the
results it is asked for and whatever they read, and a tool can plan for it,
for example by building only what the analysis's findings cite. A checker
gives each result it checks a status; a result not yet built is `missing`.

### 5. Commits and pins

An analysis can be read as it is at a commit, given by its full id. A
declaration by `path` may give a `commit`, and one by `url` must. Either
names the analysis at the top of a repository, a root, and its sub-analyses
are reached through it:

```yaml
analyses:
  previous: {path: ., commit: <id>}
  upstream: {url: <repository>, commit: <id>}
```

- `previous`: the root itself at that commit, whose `stage` is
  `previous.stage`
- `upstream`: the root of another repository at that commit

A sub-analysis is a part of its root, whose universes set its decisions and
resolve its pins, so it is read at a commit through that root, which is then
read and validated with it.

A commit can't change, and the results it holds were built and recorded in
its own repository. Anything built for it now would be a result that the
commit doesn't record, so what is declared at a commit is read only (rule 3).
It is validated at that commit with the analysis that declares it, and its
universes and decisions are its own: through its declaration, nothing lists,
switches on or sets a decision, and an address without a pin names only an
input or an output with one result (`UNRESOLVED_ADDRESS`). From such an
analysis, an output can therefore read only what the commit fixes: its
inputs, its outputs with one result, and its results pinned to a universe. To reference newer
results one would need to build and commit them in that analysis's own
repository, and the declaration would then need to be pointed at the new
commit.

A result read at a commit was built in a universe of the root it is read
from. A pin `#u` therefore names the universe `u` of the root of the
repository its element is read from, in the working tree or at the commit it
is read at (rule 4), and a pin to a universe that root doesn't have breaks
`UNKNOWN_PIN_UNIVERSE`:

```yaml
outputs:
  output2:
    inputs: [output1#u1, previous.output1#u1, upstream.fit#v1]
    ...
```

- `output1#u1`: `output1`'s result in the current root's `u1`
- `previous.output1#u1`: `output1`'s result in `u1` of the root at
  `previous`'s commit (not necessarily the same as `u1` in the current commit)
- `upstream.fit#v1`: `fit`'s result in `upstream`'s `v1`

## Examples

### Grouping stages

A folder `stages/` that groups `stages/cleaning/` has its own `astra.yaml`,
which declares what it groups:

```yaml
# astra.yaml
analyses:
  stages: {path: stages}
  cleaning: {path: stages/cleaning}
```

```yaml
# stages/astra.yaml
analyses:
  cleaning: {path: cleaning}
```

From the root, `cleaning.catalog` and `stages.cleaning.catalog` name the same
output, whose results are in `stages/cleaning/results/`. Without
`stages/astra.yaml` and the root's `stages` entry, only `cleaning.catalog`
would name it.

### An earlier commit

An analysis can compare a result with its own earlier one:

```yaml
analyses:
  previous: {path: ., commit: <id>}
outputs:
  change:
    inputs: [output1#u1, previous.output1#u1]
    ...
universes:
  u1:
    decisions: {decision1: a}
```

`output1#u1` names the current root's `u1`, and `previous.output1#u1` the `u1`
of the root at that commit, whatever it selects there.
[Case 059](../conformance/analyses/059-earlier-results-pinned-at-their-commit/)

### Iris pipeline

The Iris pipeline puts these together. It has two sibling sub-analyses.
Feature extraction produces `features`. Classification reads them as
`feature_extraction.features`, through
`feature_extraction: {path: ../feature_extraction}`, and the root's train-test
split as `iris.split`, through `iris: {path: ..}`. It declares the available
classifiers. The root's `baseline` universe selects `logistic` through
`classification.classifier`, and `mlp_svm`, derived from it, selects `svm`
with features from an MLP encoder. The root compares the classification
accuracy in both. The tree shows selected files after a build.
[Iris pipeline](../examples/iris_pipeline/)

```text
iris_pipeline/
├── astra.yaml
├── .astra/records/
│   ├── comparison.json.json
│   └── baseline/summary.md.json
├── results/
│   ├── comparison.json
│   └── baseline/summary.md
├── feature_extraction/
│   ├── astra.yaml
│   ├── .astra/records/baseline/features.npy.json
│   └── results/baseline/features.npy
└── classification/
    ├── astra.yaml
    ├── .astra/records/
    │   ├── baseline/accuracy.json.json
    │   └── mlp_svm/accuracy.json.json
    └── results/
        ├── baseline/accuracy.json
        └── mlp_svm/accuracy.json
```

From the root, `classification.accuracy#baseline` reads
`classification/results/baseline/accuracy.json`. The record in
`classification/.astra/records/baseline/` has the address `accuracy#baseline`.
The root's `summary` reads accuracy without a pin, so each universe's
summary reads that universe's accuracy. The root's `comparison` pins both of its inputs to specific
universes, so it has one result and its paths have no universe folder.

## Implementation implications & migration

- **Specification.** The pull request makes the changes as a short series of
  commits, mostly removals.
  - Rules removed: `INVALID_IMPORT`, `CLASHING_RESULT_NAME`, `LOOPING_KEY`,
    `UNDRIVEN_DECLARATION`, `RESULT_IN_TWO_PLACES`, `NOT_BUILT_IN_UNIVERSE`,
    `UNUSED_DECISION`, `INACTIVE_DECISION`, `MISSING_REQUIRED_OPTION`,
    `INCOMPATIBLE_OPTIONS`, `KEY_THROUGH_COMMIT`, `DECLARED_ANALYSIS_INVALID`,
    `INVALID_SWITCH`, and the second rows of `PIN_NOT_BUILT` and
    `DUPLICATE_ELEMENT`.
  - Fields removed: a universe's `analysis` and `universe`, an option's
    `requires` and `incompatible_with`, and an output's `switch` and
    `cases`, which become a switch's `decision` and `cases`.
  - Rules changed: `DECLARATION_OUTSIDE_REPOSITORY` (rule 2),
    `UNKNOWN_PIN_UNIVERSE` (rule 4), `MISSING_DECISION` (rule 7),
    `MISSING_DECLARED_ANALYSIS`, which reports a folder below the top
    declared at a commit, and `UNRESOLVED_ADDRESS`, which states what
    crosses into an analysis declared at a commit (rule 3).
  - Codes renamed: `INVALID_REFERENCE` becomes `INVALID_ADDRESS`,
    `PIN_NOT_BUILT` becomes `PIN_NOT_IDENTIFIED`, and
    `INPUT_IN_ANOTHER_ANALYSIS` becomes `MISPLACED_INPUT`, which also covers
    an input in `results/` or `.astra/`.
  - The conformance cases follow: cases for removed rules and duplicates go,
    and the rest are converted. astra-spec has no validator of its own, so
    astra-tools confirms the new verdicts.
- **Migration from rc2.**
  - A universe import becomes a direct pin, such as `previous.output1#u1`.
  - A sub-analysis's results per universe, and their records, move
    from the root's folder, under names such as `stage.output3`, to the
    sub-analysis's own folder, with addresses such as `output3#u1`. A
    record's file name gains its result's format, as in `output3.csv.json`.
    Rebuilding them puts them there. Result layouts are not fixed until
    0.1.0, so checkers and runners keep no fallback for rc2 layouts.
  - A submodule, or any other repository a `path` reached, becomes a `url`
    declaration at a commit.
  - In a sub-analysis's own `astra.yaml`, a pin such as `output3#u1` now
    names the root's `u1`; in rc2 it broke `UNKNOWN_PIN_UNIVERSE`.
  - A universe sets every decision of the analysis and its sub-analyses,
    including those that only an unread output or an untaken switch case
    lists.
  - `requires` and `incompatible_with` are removed from `astra.yaml`.
  - A switch moves from `outputs` to `switches`, and its `switch` becomes
    `decision`. A finding that cited a switch cites the output that reads it.
  - A sub-folder declared at a commit, such as
    `{path: stage, commit: <id>}`, becomes its root at that commit,
    `previous: {path: ., commit: <id>}`, read as `previous.stage`.
  - An analysis is validated and built from the top of its repository, not
    from a sub-analysis.
- **Versioning.** The change is breaking and lands in the next release
  candidate, 0.1.0rc3.
- **astra-tools** follows that release. It mostly loses code: driving, the
  two-step pin lookup, imports, git submodule handling, option constraints and
  planning, which it can keep as a convenience for runners. It gains the
  check that a `path` doesn't reach another repository, and writes and reads
  results beside their recipes. The command-line reference
  (`docs/cli.md`) follows astra-tools.

## References

- Earlier RFCs this one builds on and replaces in part. [RFC 0003](0003-cross-universe-artifact-references.md) · [RFC 0004](0004-composition.md) · [RFC 0005](0005-result-provenance-and-layout.md) · [RFC 0007](0007-analyses-in-other-repositories.md) · [RFC 0008](0008-settling-the-schema-for-v0.1.md)
- Discussion. [Issue #126](https://github.com/astra-project/astra-spec/issues/126) · [PR #128](https://github.com/astra-project/astra-spec/pull/128) · [PR #129](https://github.com/astra-project/astra-spec/pull/129)
