# Getting started

This page builds an ASTRA analysis one piece at a time, with the commands that check each piece and what they print.
You need Git and the [`astra` command](installation.md#command-line).

## A new analysis

An ASTRA analysis is a git repository with an `astra.yaml` at the top.
[`astra init`](tools/cli.md#astra-init) creates one:

```console
$ astra init my-analysis
✓ created astra.yaml
✓ created .gitignore
✓ created .git
✓ Converged ASTRA analysis scaffold: my-analysis
$ cd my-analysis
$ cat astra.yaml
# ASTRA Analysis Specification

spec_version: "0.1.0"
label: "my-analysis"
```

The new folder holds:

```text
my-analysis/
├── .git/
├── .gitignore
└── astra.yaml
```

The new `astra.yaml` gives the version of ASTRA it's written for, `spec_version`, and a human-readable name, `label`.
`astra init` also makes a first commit.
It never overwrites existing files, so it's safe to run again.

[`astra validate`](tools/cli.md#astra-validate) checks the analysis against the rules in the specification, including what git tracks.
So far there's nothing to report:

```console
$ astra validate
astra.yaml: valid, 0 error(s), 0 warning(s)

All 1 file(s) passed validation.
```

## An input

An **input** is a file the analysis reads, tracked in git alongside it.
In `astra.yaml`, an input has an id, here `my_data`, and a `path` relative to the folder that holds `astra.yaml`:

```yaml
spec_version: "0.1.0"
label: My analysis

inputs:
  my_data:
    path: data/measurements.csv
    description: The data the analysis reads
```

The label has also changed, to `My analysis`.
Create the file before checking it.

```bash
mkdir -p data
printf 'measurement\n2.0\n4.0\n18.0\n' > data/measurements.csv
```

Until the file is added to git, `astra validate` reports an error:

```console
$ astra validate
astra.yaml
  6:11 error INPUT_NOT_TRACKED `data/measurements.csv` isn't tracked in the repository that holds this analysis: `git add` it (a file kept in another repository, such as a submodule, is never tracked here)
astra.yaml: invalid, 1 error(s), 0 warning(s)

1/1 file(s) failed validation: astra.yaml
$ git add data/measurements.csv
$ astra validate
astra.yaml: valid, 0 error(s), 0 warning(s)

All 1 file(s) passed validation.
```

Each error gives its line and column in `astra.yaml`, and a code for the rule it breaks in the [specification](specification.md#rules), here `INPUT_NOT_TRACKED`.

## An output

An **output** is something the analysis produces, and its **recipe** is the command that produces it:

```yaml
outputs:
  my_result:
    type: data
    format: json
    inputs: [my_data]
    recipe:
      command: python compute.py {inputs.my_data} {output}
```

`inputs` lists what `my_result` reads, here the input `my_data`.
The recipe runs from the folder that holds `astra.yaml`.
It can be any POSIX shell command, so the code it runs can be in any language: here, `compute.py`, a script next to `astra.yaml` that reads the data and writes what it computes as JSON.
Its **placeholders** are replaced with paths: `{inputs.my_data}` with `data/measurements.csv`, and `{output}` with the file the command should write.
That file is a **result**, and for now `my_result` has just one.

`type` says what kind of thing the output is: `data`, a `table`, a `figure`, a `metric` (a single quantity) or a `report`.
`format` is its file extension.

## A decision and its universes

A **decision** is a choice that could affect the result. For example, the [report tutorial](write-a-report.md) compares the mean and median of a sample with one unusually large measurement.
Here we call the alternatives A and B, and also record a ruled-out option C with `excluded` so dead ends stay inspectable rather than disappearing. Use `rationale` to explain why the choice matters.

```yaml
decisions:
  method:
    label: Method
    rationale: Check how much the largest measurement affects the estimate.
    options:
      a: { label: Method A }
      b: { label: Method B }
      c:
        label: Method C
        excluded: Needs more measurements than this sample contains.
```

An `excluded` option stays in the record for reviewers, and `astra validate` rejects any universe that tries to select it.

An output that depends on the choice lists it in its `decisions`, and its command passes the chosen option on:

```yaml
outputs:
  my_result:
    type: data
    format: json
    inputs: [my_data]
    decisions: [method]
    recipe:
      command: python compute.py {inputs.my_data} {decisions.method} {output}
```

`{decisions.method}` becomes `a` or `b`, which `compute.py` now takes as its second argument.

A **universe** chooses an option for every decision, and `astra validate` reports any universe that leaves one out:

```yaml
universes:
  with_a:
    decisions: { method: a }
  with_b:
    decisions: { method: b }
```

`my_result` depends on `method`, so it has a result in each universe.
[`astra view`](tools/cli.md#astra-view) shows the analysis in a single universe:

```console
$ astra view with_a
universe with_a
  decisions.method = a
my_result#with_a  results/with_a/my_result.json
  my_data reads inputs.my_data
  $ python compute.py data/measurements.csv a results/with_a/my_result.json
```

`my_result#with_a` is the **address** of `my_result`'s result in `with_a`: the output's id, then `#`, then the universe's id.
`results/with_a/my_result.json` is where the result is written, relative to `astra.yaml`.
The last line is the command that produces it, with the placeholders filled in.
[`astra info`](tools/cli.md#astra-info) gives a summary of the whole analysis: its inputs, outputs, decisions and universes.

## An output that reads another

An output can read another output.
`my_figure` is drawn by `plot.py` from `my_result`, and with it, the full `astra.yaml` is:

```yaml
spec_version: "0.1.0"
label: My analysis

inputs:
  my_data:
    path: data/measurements.csv
    description: The data the analysis reads

decisions:
  method:
    label: Method
    rationale: Check how much the largest measurement affects the estimate.
    options:
      a: { label: Method A }
      b: { label: Method B }

outputs:
  my_result:
    type: data
    format: json
    inputs: [my_data]
    decisions: [method]
    recipe:
      command: python compute.py {inputs.my_data} {decisions.method} {output}
  my_figure:
    type: figure
    format: png
    inputs: [my_result]
    recipe:
      command: python plot.py {inputs.my_result} {output}

universes:
  with_a:
    decisions: { method: a }
  with_b:
    decisions: { method: b }
```

`my_figure` lists no decisions, but it reads `my_result`, which has a result in each universe, so `my_figure` has one in each universe too:

```console
$ astra view with_b
universe with_b
  decisions.method = b
my_result#with_b  results/with_b/my_result.json
  my_data reads inputs.my_data
  $ python compute.py data/measurements.csv b results/with_b/my_result.json
my_figure#with_b  results/with_b/my_figure.png
  my_result reads my_result#with_b
  $ python plot.py results/with_b/my_result.json results/with_b/my_figure.png
```

In `with_b`, `my_figure` reads `my_result#with_b`.

## Read the plan in code

You can inspect the same plan from [Python](installation.md#python) or [TypeScript](installation.md#typescript).
Run either example from `my-analysis/`. Both libraries validate the analysis and resolve the choices in **all** universes without running the recipes.

=== "Python"

    ```python
    from astra import api

    for result in api.resolve().results:
        if result.id == "my_figure#with_b":
            print(result.command)
    ```

=== "TypeScript"

    ```ts
    import { resolve } from "@astra-spec/sdk/node";

    const { results } = await resolve();
    const figure = results.find(r => r.id === "my_figure#with_b");
    console.log(figure?.command);
    ```

    Save as `inspect.mjs` and run `node inspect.mjs`.

Both print the command from `astra view with_b`.

```text
python plot.py results/with_b/my_result.json results/with_b/my_figure.png
```

The [Python API](tools/api.md#resolve) and [TypeScript SDK](typescript/resolution.md#resolved-data) return the same [result fields](tools/data-model.md#result).
If you only need the JSON, run [`astra info --json`](tools/cli.md#astra-info).

## Results and records

`astra-tools` validates analyses and audits provenance records, while execution is handled separately by a **runner** — any tool that runs each recipe in a clean checkout of a commit and writes the result alongside a **record** of how it was made.
A runner might be a dedicated tool such as the early-preview [Lightcone CLI and agent plugin](https://docs.lightconeresearch.org/), a small script built on `astra-tools`' [Python API](tools/api.md#a-runner-in-brief), or a notebook.
The rest of this walkthrough illustrates what a runner produces with your own `compute.py` and `plot.py`.
For a complete runnable example you can execute step by step right now, see [Write a report](write-a-report.md).

Because a runner builds from a commit, commit the scripts and `astra.yaml` first:

```bash
git add astra.yaml compute.py plot.py
git commit -m "A result for each method, and a figure of it"
```

[`astra status`](tools/cli.md#astra-status) checks the records.
Before anything is built there are none, and `--all` lists every result along with what it's missing:

```console
$ astra status
0 result(s), 0 unchanged, 0 stale, 0 missing; 0 absent; 4 more with no record (--all shows them)
$ astra status --all
my_result#with_a  missing  absent  .astra/records/with_a/my_result.json.json
  error MISSING_RECORD no record is at .astra/records/with_a/my_result.json.json: build `my_result#with_a`, and record it there
my_result#with_b  missing  absent  .astra/records/with_b/my_result.json.json
  error MISSING_RECORD no record is at .astra/records/with_b/my_result.json.json: build `my_result#with_b`, and record it there
my_figure#with_a  missing  absent  .astra/records/with_a/my_figure.png.json
  error MISSING_RECORD no record is at .astra/records/with_a/my_figure.png.json: build `my_figure#with_a`, and record it there
my_figure#with_b  missing  absent  .astra/records/with_b/my_figure.png.json
  error MISSING_RECORD no record is at .astra/records/with_b/my_figure.png.json: build `my_figure#with_b`, and record it there
4 result(s), 0 unchanged, 0 stale, 4 missing; 4 absent
```

Each result is **missing**, because it has no record, and its bytes are **absent**, because nothing has been written yet.

The results on this page were built by a runner much like the [short example](tools/api.md#a-runner-in-brief) in the astra-tools documentation.
After that, `astra status` finds a record for each result:

```console
$ astra status
my_result#with_a  unchanged  present  .astra/records/with_a/my_result.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_result#with_b  unchanged  present  .astra/records/with_b/my_result.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_a  unchanged  present  .astra/records/with_a/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_b  unchanged  present  .astra/records/with_b/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
4 result(s), 4 unchanged, 0 stale, 0 missing; 0 absent
```

Each result is **unchanged**: nothing it depends on has changed since the commit its record names.
Its bytes are **present**: the file at the result's path is the one its record describes.
Under each result, `astra status` shows the environment it was built in and the runner that built it.

A record is a small JSON file:

```console
$ cat .astra/records/with_a/my_result.json.json
{
  "address": "my_result#with_a",
  "content_hash": "sha256:15870feb196793e4390e2d9df7510e2d9f0078e4cf6113bde8e6725b2fc50f95",
  "generated_by": {
    "commit": "209f9c1aedd448f7b24431a03f5ee348df4781f4",
    "environment": {
      "iri": "urn:example:python-3.14"
    },
    "finished": "2026-12-08T13:19:15.020Z",
    "inputs": [
      {
        "content_hash": "sha256:c6f957d92ddd210a547b89f9ac1319949cedf36836db0806415f2fad0c8663dc",
        "entry": "my_data",
        "size": 38
      }
    ],
    "runner": {
      "id": "example-runner",
      "version": "0.1.0"
    },
    "started": "2026-12-08T13:19:14.978Z"
  },
  "size": 15,
  "spec_version": "0.1.0"
}
```

The record's `address` names its result, `my_result#with_a`, and the record gives the hash and size of the result's file.
Under `generated_by`, it gives the commit the result was built from and the hash and size of each input it read, along with the environment and the runner.

The folder now holds:

```text
my-analysis/
├── .git/
├── .gitignore
├── astra.yaml
├── compute.py
├── plot.py
├── data/
│   └── measurements.csv
├── results/
│   ├── with_a/
│   │   ├── my_figure.png
│   │   └── my_result.json
│   └── with_b/
│       ├── my_figure.png
│       └── my_result.json
└── .astra/
    └── records/
        ├── with_a/
        │   ├── my_figure.png.json
        │   └── my_result.json.json
        └── with_b/
            ├── my_figure.png.json
            └── my_result.json.json
```

Each record of a result's provenance is in `.astra/records/`, in the same folders as its result, and named after it with `.json` added.
The results and records are files in the repository.
Once they're committed, git keeps the history of each record, and anyone who clones the repository can run `astra status`.

## When something changes

A record says what its result was made from, so `astra status` can tell when that changes.
Add a measurement to the data, and commit it:

```bash
echo 4.0 >> data/measurements.csv
git commit -am "Another measurement"
```

```console
$ astra status
my_result#with_a  stale  present  .astra/records/with_a/my_result.json.json
  error STALE_RESULT the content of `my_data`, data/measurements.csv, isn't what the recipe read
  made in urn:example:python-3.14 by example-runner 0.1.0
my_result#with_b  stale  present  .astra/records/with_b/my_result.json.json
  error STALE_RESULT the content of `my_data`, data/measurements.csv, isn't what the recipe read
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_a  stale  present  .astra/records/with_a/my_figure.png.json
  `my_result` reads `my_result#with_a`, which isn't what it was made from
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_b  stale  present  .astra/records/with_b/my_figure.png.json
  `my_result` reads `my_result#with_b`, which isn't what it was made from
  made in urn:example:python-3.14 by example-runner 0.1.0
4 result(s), 0 unchanged, 4 stale, 0 missing; 0 absent
```

Both results are **stale**: the data isn't what their recipes read.
The figures are stale because the results they read are.
Once a runner rebuilds them, all four are unchanged again.

A record holds the hash of each file its result read, not when that file was made.
So when a stale result is rebuilt and comes out the same as before, the results that read it are unchanged again, without being rebuilt.
Sorting the measurements changes the file, but not what `compute.py` computes from it:

```bash
(head -1 data/measurements.csv; tail -n +2 data/measurements.csv | sort) > sorted.csv
mv sorted.csv data/measurements.csv
git commit -am "Sort the measurements"
```

```console
$ astra status
my_result#with_a  stale  present  .astra/records/with_a/my_result.json.json
  error STALE_RESULT the content of `my_data`, data/measurements.csv, isn't what the recipe read
  made in urn:example:python-3.14 by example-runner 0.1.0
my_result#with_b  stale  present  .astra/records/with_b/my_result.json.json
  error STALE_RESULT the content of `my_data`, data/measurements.csv, isn't what the recipe read
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_a  stale  present  .astra/records/with_a/my_figure.png.json
  `my_result` reads `my_result#with_a`, which isn't what it was made from
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_b  stale  present  .astra/records/with_b/my_figure.png.json
  `my_result` reads `my_result#with_b`, which isn't what it was made from
  made in urn:example:python-3.14 by example-runner 0.1.0
4 result(s), 0 unchanged, 4 stale, 0 missing; 0 absent
```
Everything is stale again.
But once a runner has rebuilt just `my_result#with_a` and `my_result#with_b`, which come out the same as before, `my_figure`'s results are unchanged too, though nothing rebuilt them:

```console
$ astra status
my_result#with_a  unchanged  present  .astra/records/with_a/my_result.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_result#with_b  unchanged  present  .astra/records/with_b/my_result.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_a  unchanged  present  .astra/records/with_a/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_b  unchanged  present  .astra/records/with_b/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
4 result(s), 4 unchanged, 0 stale, 0 missing; 0 absent
```

Editing a script such as `compute.py` doesn't make anything stale by itself.
The commit captures the code, but a change only shows up once the recipe runs again and produces a different file, and the results that read that file are then stale ([Results](specification.md#results)).

## Insights

An **insight** is a claim together with the evidence it rests on.
`prior_insights` holds what the analysis builds on, such as a paper cited by its DOI, with a quote from it.
`findings` holds the analysis's own conclusions and cites the results that support them.
The DOI, quotation and claims below are placeholders. In your analysis, use the actual passage that informed the decision.

```yaml
prior_insights:
  background:
    claim: What earlier work found, which supports method B
    evidence:
      - doi: "10.5555/12345678"
        quote:
          exact: "The passage of the paper that supports the claim"

findings:
  example:
    claim: What the results show
    evidence:
      - artifact: my_result#with_a
      - artifact: my_result#with_b
```

The `#with_a` in `my_result#with_a` is a **pin**: it fixes which universe the address reads, so the finding cites `my_result` in both universes.
An option can cite a prior insight as the reason for it:

```yaml
decisions:
  method:
    label: Method
    rationale: Check how much the largest measurement affects the estimate.
    options:
      a: { label: Method A }
      b:
        label: Method B
        insights: [background]
```

`astra validate` counts the insights, and `astra status` gives each piece of a finding's evidence the status of the result it cites:

```console
$ astra validate
astra.yaml: valid, 0 error(s), 0 warning(s)

Note: 1 prior insight(s) (1 evidence) and 1 finding(s) (2 evidence) found.
Run with --verify-evidence to verify quotes exist in papers.

All 1 file(s) passed validation.
$ astra status
my_result#with_a  unchanged  present  .astra/records/with_a/my_result.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_result#with_b  unchanged  present  .astra/records/with_b/my_result.json.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_a  unchanged  present  .astra/records/with_a/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
my_figure#with_b  unchanged  present  .astra/records/with_b/my_figure.png.json
  made in urn:example:python-3.14 by example-runner 0.1.0
findings.example evidence 0  unchanged
findings.example evidence 1  unchanged
4 result(s), 4 unchanged, 0 stale, 0 missing; 0 absent
```

[`astra validate --verify-evidence`](tools/cli.md#astra-validate) also looks for each quote in the paper it cites, which [`astra paper add`](tools/cli.md#astra-paper) keeps in a local cache.

### Review the finding

The two `findings.example` lines show that both cited results are `unchanged` according to their records.
To assess the claim, compare `results/with_a/my_result.json` and `results/with_b/my_result.json`.
Does the conclusion hold for both methods? If it depends on method B, say so in the finding and explain why you chose that method.
You can then follow `insights: [background]` to the passage that motivated the choice and judge whether it applies to these data.

## Viewing an analysis

[MySTRA](mystra/index.md) lets a [MyST](https://mystmd.org/) Markdown report refer to the analysis by name.
Once the figure exists, this block in a report displays the result we inspected above.

```markdown
:::{astra} outputs.my_figure
:universe: universes.with_b
:::
```

[Write a report](write-a-report.md) shows how to set up `myst.yml`, add a page and preview it locally.
If the analysis is in a GitHub repository with a `myst.yml`, [mystviewer.org](https://mystviewer.org) builds the document and shows it at `mystviewer.org/<owner>/<repository>`, from the latest commit of the default branch.

## Next steps

[Going further](going-further.md) carries on from here, with sub-analyses, switches, analyses read at a commit, and stand-ins for large files.
The [specification](specification.md) has the precise rules: the [elements](specification.md#elements) of an `astra.yaml`, how [results](specification.md#results) are built and checked, and the [rules](specification.md#rules) each tool applies.
The [field reference](elements/index.md) describes each field, and the [CLI reference](tools/cli.md) each command.
