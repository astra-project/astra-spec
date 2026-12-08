# Going further

This page carries on from the end of [Getting started](getting-started.md), with the parts of ASTRA that a larger analysis needs: sub-analyses, switches, analyses read at a commit, and stand-ins for large files.

## A sub-analysis

A step of an analysis can grow into an analysis of its own.
A **sub-analysis** is a folder inside the analysis with its own `astra.yaml`, and its results are part of the whole analysis.
The top-level `astra.yaml` declares the folder `preparation/` under `analyses`:

```yaml
analyses:
  preparation: { path: preparation }
```

`preparation/astra.yaml` declares the folder above it, the top of the analysis, as `top`, and its output reads the top's input:

```yaml
spec_version: "0.1.0"
label: Prepared data

analyses:
  top: { path: .. }

outputs:
  my_data:
    type: data
    format: csv
    inputs: [top.my_data]
    recipe:
      command: python prepare.py {inputs.top.my_data} {output}
```

Its recipe runs `prepare.py`, a script in `preparation/`, and runs in that folder, so its result goes to `preparation/results/my_data.csv`.
An address can go through declarations: the declarations' keys, then the element's id, joined by dots.
From `preparation/`, `top.my_data` is the input `my_data` at the top, and from the top, `preparation.my_data` is the output `my_data` of `preparation/`.

A sub-analysis has no universes of its own: the universes at the top choose an option for every decision, in the analysis and its sub-analyses alike.
`preparation.my_data` lists no decisions and reads only an input, so it has one result.

## A switch

A **switch** reads one thing or another depending on the option a decision selects, and produces nothing itself.
Here, `chosen_data` reads the input `my_data` with method `a`, and the prepared data with method `b`:

```yaml
switches:
  chosen_data:
    decision: method
    cases:
      a: my_data
      b: preparation.my_data
```

`my_result` now reads the switch rather than the input:

```yaml
  my_result:
    type: data
    format: json
    inputs: [chosen_data]
    decisions: [method]
    recipe:
      command: python compute.py {inputs.chosen_data} {decisions.method} {output}
```

```console
$ astra view with_b
universe with_b
  decisions.method = b
my_result#with_b  results/with_b/my_result.json
  chosen_data reads preparation.my_data
  $ python compute.py preparation/results/my_data.csv b results/with_b/my_result.json
my_figure#with_b  results/with_b/my_figure.png
  my_result reads my_result#with_b
  $ python plot.py results/with_b/my_result.json results/with_b/my_figure.png
```

In `with_b`, `chosen_data` reads `preparation.my_data`, and in `with_a`, it reads `my_data`.
Which case a result reads through a switch is part of what it's made from, so a change to that case makes the result stale.

## Analyses at a commit

An analysis can read another analysis as it was at a fixed commit: an earlier version of itself, or someone else's analysis in another repository.

```yaml
analyses:
  preparation: { path: preparation }
  previous: { path: ., commit: 8a9d18f90498b5735f3f6bfca4b1b6533140cb4a }
  theirs:
    url: https://git.example.org/someone/their-analysis
    commit: 4f960bffd55f006ba41a9dcdbe28ade65391789e
```

`previous` is this analysis at an earlier commit: `path: .` with a `commit`.
`theirs` is an analysis in another repository, at a `url` and a `commit`.
Their elements are read through the declaration, as in `previous.my_result#with_a` or `theirs.my_result`, and their results are **results from a commit**: a runner never rebuilds them, and reads each one through its record at that commit.
Because the commit is fixed, nothing read through it changes when the analysis it names moves on.
`astra validate` fetches another repository at its commit into its cache, once.

A new output, `change`, compares `my_result#with_a` now with what it was at that earlier commit, before the measurement added in [Getting started](getting-started.md#when-something-changes):

```yaml
  change:
    type: data
    format: json
    inputs: [my_result#with_a, previous.my_result#with_a]
    recipe:
      command: python change.py {inputs} {output}
```

The `#with_a` of `previous.my_result#with_a` names the universe `with_a` of the analysis as it was at that commit.
Everything `change` reads is pinned, so it has one result.
`{inputs}` is a placeholder for all of an output's inputs, in order.

```console
$ astra status | grep -A1 -E '^(previous|change)'
previous.my_result#with_a  unchanged  present  .astra/records/with_a/my_result.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
change  unchanged  present  .astra/records/change.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
$ cat results/change.json
{"now": 4.711, "before": 4.8, "change": -0.089}
```

## Stand-ins for large files

Large files are often kept outside git by a tool such as git-annex or Git LFS, which leaves a small link or pointer in the repository in their place.
That is a **stand-in**: an input, or a result's bytes, can be behind one, and astra-tools recognises git-annex's and Git LFS's.
Here, git-annex keeps the figure of `with_a`:

```bash
git annex init
git rm --cached results/with_a/my_figure.png
git annex add results/with_a/my_figure.png
git commit -m "my_figure#with_a kept by git-annex"
```

```console
$ astra status | grep -A1 '^my_figure#with_a'
my_figure#with_a  unchanged  present, kept by git-annex  .astra/records/with_a/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
```

The result's bytes are present, through git-annex's link.
Once the content is dropped from this copy of the repository, with `git annex drop` (here with `--force`, since no other copy exists), its bytes are absent, and `astra status` says which tool keeps them:

```console
$ astra status | grep -A1 '^my_figure#with_a'
my_figure#with_a  unchanged  absent, kept by git-annex  .astra/records/with_a/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
$ astra status | tail -1
7 result(s), 7 unchanged, 0 stale, 0 missing; 1 absent
```

The result is still unchanged: whether its bytes are here or not doesn't change what it was made from.
`git annex get` brings them back.
