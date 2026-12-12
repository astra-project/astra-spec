---
title: ASTRA
hide:
  - toc
---

<h1 class="astra-hero">
  <img class="astra-hero--light astra-hero--wide" src="assets/brand/astra-lockup.svg" alt="ASTRA">
  <img class="astra-hero--dark astra-hero--wide" src="assets/brand/astra-lockup-dark.svg" alt="ASTRA">
  <img class="astra-hero--light astra-hero--narrow" src="assets/brand/astra-lockup.svg" alt="ASTRA">
  <img class="astra-hero--dark astra-hero--narrow" src="assets/brand/astra-lockup-dark.svg" alt="ASTRA">
</h1>

ASTRA (Agentic Schema for Transparent Research Artifacts) describes a research analysis in a YAML file, `astra.yaml`: the data that is read, the code that produces each result, and the choices made along the way, along with the alternatives that were considered.
Any result can be traced back to how it was made, and running the analysis under each alternative shows how much a choice matters.

<video autoplay muted loop playsinline preload="metadata" width="100%">
  <source src="assets/astraspecdemo.mp4" type="video/mp4">
  Your browser does not support the video tag.
</video>

[:lucide-rocket: **Get started**](getting-started.md){ .md-button .md-button--primary }
[:lucide-code: Try the tools](#try-it){ .md-button }
[:lucide-book-open: Read the specification](specification.md){ .md-button }

!!! warning "Alpha development"
    ASTRA is in early alpha, so a new minor version may still break analyses written for the previous one.
    Each `astra.yaml` gives the version it was written for in `spec_version`.
    If you try ASTRA on a real analysis, please [open an issue](https://github.com/astra-project/astra-spec/issues) and tell us how it went.
    The [community](community.md) page lists other ways to get in touch.

## Why ASTRA?

Scientific results depend on methodological choices: which data to include, how to handle outliers, which prior to assume.
In research code, those choices are scattered across scripts, notebooks, comments and memory, which makes results hard to reproduce, audit and extend.

Agents are increasing the scale and speed of research, which moves the bottleneck from producing results to trusting them.
An `astra.yaml` gives an agent a structured record to work to, with its assumptions, choices and evidence kept explicit, and anyone can check the agent's results against that record.

ASTRA doesn't depend on what runs an analysis, so agents, workflow tools and people can all read and act on the same file.

## At a glance

An ASTRA analysis is a git repository with an `astra.yaml` at the top.
Below is an example `astra.yaml`, beside what each of its parts is.

<div class="astra-glance" markdown>

<div class="astra-glance__text" markdown>

The file starts with the version of ASTRA it's written for, and the analysis's name.

</div>

<div class="astra-glance__file" markdown>

```yaml
spec_version: "0.1.0"
label: Period-luminosity fit
```

</div>

<div class="astra-glance__text" markdown>

**Inputs** are the data the analysis reads, each a file in the repository.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">inputs</span><span class="p">:</span></summary>

```yaml
  catalog_data:
    path: data/catalog_data.csv
    description: Periods and mean magnitudes of Cepheids
```

</details>

</div>

<div class="astra-glance__text" markdown>

**Decisions** are the choices that could change the results, each with the options that were considered.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">decisions</span><span class="p">:</span></summary>

```yaml
  fit_method:
    label: Line fitting method
    options:
      ordinary_least_squares:
        label: Ordinary least squares
      robust_linear:
        label: Robust linear fit
  outlier_handling:
    label: Outlier handling
    options:
      sigma_clip:
        label: Clip points more than 3 sigma off the line
      keep_all:
        label: Keep every point
```

</details>

</div>

<div class="astra-glance__text" markdown>

**Outputs** are what the analysis produces, such as tables, figures and data.
Each names the inputs and other outputs it reads and the decisions it depends on, and has a **recipe**: the command that produces it.
When a recipe runs, the placeholders in braces become file paths and the options chosen.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">outputs</span><span class="p">:</span></summary>

```yaml
  fit_params:
    type: table
    format: csv
    description: Slope, intercept and scatter of the fit
    inputs: [catalog_data]
    decisions: [fit_method, outlier_handling]
    recipe:
      command: >-
        python src/fit_period_luminosity.py
        --catalog {inputs.catalog_data}
        --method {decisions.fit_method}
        --outliers {decisions.outlier_handling}
        --out {output}
  pl_plot:
    type: figure
    format: png
    description: The catalogue and the fitted relation
    inputs: [catalog_data, fit_params]
    recipe:
      command: >-
        python src/plot.py {inputs.catalog_data}
        {inputs.fit_params} {output}
  fit_comparison:
    type: table
    format: csv
    description: The fits of both universes, side by side
    inputs: [fit_params#baseline, fit_params#robust]
    recipe:
      command: python src/compare.py {inputs} {output}
```

</details>

</div>

<div class="astra-glance__text" markdown>

A **universe** picks one option for every decision: a complete set of choices.
An output that depends on a decision has a **result** in each universe, so `fit_params` has two, `fit_params#baseline` and `fit_params#robust`.
`pl_plot` reads `fit_params`, so it has a result in each universe too.
An input can also name a universe: `fit_comparison` reads `fit_params#baseline` and `fit_params#robust`, so it has one result, which sets the two fits side by side.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">universes</span><span class="p">:</span></summary>

```yaml
  baseline:
    decisions:
      fit_method: ordinary_least_squares
      outlier_handling: sigma_clip
  robust:
    decisions:
      fit_method: robust_linear
      outlier_handling: keep_all
```

</details>

</div>

<div class="astra-glance__text" markdown>

**Insights** are claims, each with its evidence.
**Prior insights** are what the analysis builds on, such as a paper cited by its DOI, and **findings** are its own conclusions, which cite its results.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">prior_insights</span><span class="p">:</span></summary>

```yaml
  calibration_reference:
    claim: An external calibration can shift the relation.
    evidence:
      - doi: "10.1051/0004-6361/202244775"
```

</details>

<details markdown open>
<summary><span class="nt">findings</span><span class="p">:</span></summary>

```yaml
  cleaned_fit:
    claim: The cleaned-data universe reduced the fit scatter.
    evidence:
      - artifact: fit_params#baseline
        quote:
          exact: "scatter = 0.18 mag"
```

</details>

</div>

</div>

## Try it

Where will the figure for the robust fit go?
The CLI, Python and TypeScript all give the same answer for `pl_plot#robust` — `results/robust/pl_plot.png`.
Once the file exists, MySTRA can put it in a report.

[Choose a tool](installation.md) and work from the root of your analysis. Replace `robust` and the element names with your own.

=== "CLI"

    ```bash
    astra validate
    astra info
    astra view robust
    ```

    Check the analysis with [`astra validate`](tools/cli.md#astra-validate), list its contents with [`astra info`](tools/cli.md#astra-info), then inspect the paths and commands with [`astra view`](tools/cli.md#astra-view).
    [Getting started](getting-started.md) walks through the commands in a new repository.

=== "Python"

    ```python
    from astra import api

    analysis = api.resolve()
    for result in analysis.results:
        print(result.id, result.places[0].file_path)
    ```

    [`api.resolve()`](tools/api.md#resolve) lists the planned results across all universes.
    Each [result](tools/data-model.md#result) tells you where its file belongs, even before you build it.

=== "TypeScript"

    ```ts
    import { resolve } from "@astra-spec/sdk/node";

    const analysis = await resolve();
    for (const result of analysis.results) {
      console.log(result.id, result.places[0].file_path);
    }
    ```

    Save this as `inspect.mjs` and run `node inspect.mjs`.
    The [TypeScript SDK](typescript/index.md) returns the same [report](typescript/reports.md) as Python.
    Use [`readResult`](typescript/resolution.md#resource-reads) to read a file once it exists.

=== "MySTRA"

    ```markdown
    We chose {astra:value universe=universes.robust}`decisions.fit_method`.

    :::{astra} outputs.pl_plot
    :universe: universes.robust
    :::
    ```

    In a [MyST report](write-a-report.md), MySTRA inserts the selected option's label and embeds the figure from `results/robust/pl_plot.png`.
    The [authoring reference](mystra/authoring/index.md) covers paths, citations and live values.

## Building and checking results

ASTRA itself doesn't run anything.
Results are built by a **runner**, which might be a tool built for ASTRA such as [lightcone-cli](https://github.com/LightconeResearch/lightcone-cli), a notebook, or a person.
A runner builds each result by executing its recipe in a clean checkout of a commit, and writes a **record** of the result's provenance alongside it: the commit, the hash of each input it read, and the environment it ran in.

A **checker**, such as `astra status`, compares those records with the analysis as it is now.
If any input or output changes, every result built from it is **stale**.

A larger analysis can be split into **sub-analyses**, folders with their own `astra.yaml`, and can read another group's analysis from its repository at a fixed commit.

## Where to go next

- [Getting started](getting-started.md) takes you from an empty folder to checked results and findings.
- [Write a report](write-a-report.md) compares two results in a single paragraph of MyST Markdown.
- [Going further](going-further.md) covers sub-analyses, switches and results from other repositories.

The [specification](specification.md) has the rules every analysis and record must follow, and the [field reference](elements/index.md) describes each field.
The [community](community.md) page says where to ask questions, report problems or propose changes, and [About](about.md) covers who develops ASTRA, its licences and how to cite it.

[:simple-github: GitHub](https://github.com/astra-project/astra-spec){ .md-button }
[:lucide-package: PyPI (`astra-tools`)](https://pypi.org/project/astra-tools/){ .md-button }
