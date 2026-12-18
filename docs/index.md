---
title: ASTRA
hide:
  - toc
---

<div class="astra-hero" markdown>

<div class="astra-hero__eyebrow">ASTRA v0.1 &middot; Open Standard</div>

# An open substrate for inspectable, reproducible science.

<p class="astra-hero__lead">
  <strong>ASTRA</strong> (Agentic Schema for Transparent Research Artifacts) connects scientific claims to their data, code, and analytical choices — so humans and AI agents can verify, audit, and build on prior work.
</p>

<div class="astra-hero__actions" markdown>
[:lucide-rocket: Get started](getting-started.md){ .md-button .md-button--primary }
[:lucide-book-open: Read the specification](specification.md){ .md-button }
[:simple-discord: Discord (`#astra`)](https://discord.gg/EbG6JKuyAx){ .md-button }
</div>

<div class="astra-hero__media">
  <video autoplay muted loop playsinline preload="metadata" width="100%">
    <source src="assets/astraspecdemo.mp4" type="video/mp4">
    Your browser does not support the video tag.
  </video>
</div>

</div>

## Why ASTRA?

AI agents can produce analyses faster than researchers can review them, yet science still packages results into static PDFs and disconnected scripts. ASTRA gives computational studies a [shared scientific record](about.md#a-shared-scientific-record) alongside the code:

<div class="grid cards" markdown>

-   :lucide-git-branch: **Choices & dead ends out in the open**

    ---

    Record every methodological choice, rationale, and ruled-out `excluded` alternative explicitly, and rerun with one assumption changed while holding the rest fixed.

-   :lucide-file-check-2: **Claims bound to traceable evidence**

    ---

    Anchor prior insights to literature DOIs and verbatim quotes coming in, and pin new findings directly to the exact figures, tables, and numerical outputs going out.

-   :lucide-database: **Federated on Git & `git-annex`**

    ---

    Every analysis is a standard Git repository identified by its commit ID — shareable on GitHub or GitLab with no central database, and paired with `git-annex` or Git LFS for large data.

-   :lucide-layers: **Open record, any runner**

    ---

    ASTRA defines the [format](specification.md), not a single workflow engine. `astra-tools` and `@astra-spec/sdk` validate records; any agent, script, or runner (such as [Lightcone](https://docs.lightconeresearch.org/), *early development*) executes recipes, and [MySTRA](write-a-report.md) renders living papers.

</div>

## At a glance

An ASTRA analysis is a Git repository with an `astra.yaml` file at the top.
In this illustrative example we fit a line relating the pulsation period of Cepheid stars to their brightness. How sensitive is the slope to the fitting method?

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

**Decisions** name the choices that could change the results.
Here, a few unusual stars might influence the fit. We record why we want to compare two methods, link the robust option to the study that motivated it, and mark a ruled-out option as `excluded` so dead ends stay part of the record.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">decisions</span><span class="p">:</span></summary>

```yaml
  fit_method:
    label: Line fitting method
    rationale: >-
      Test how strongly a few stars
      influence the fitted slope.
    options:
      ordinary_least_squares:
        label: Ordinary least squares
      robust_linear:
        label: Robust linear fit
        insights: [influential_stars]
  outlier_handling:
    label: Outlier handling
    options:
      sigma_clip:
        label: Clip points more than 3 sigma off the line
      keep_all:
        label: Keep every point
      drop_faintest:
        label: Drop faintest 10% of stars
        excluded: Biases the period-luminosity slope toward bright stars.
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

A **universe** selects one option for every decision.
The `robust` universe inherits the baseline choices and changes only the fitting method. Both fits keep all the stars.

Each universe has its own table and plot. The comparison table reads both results, `fit_params#baseline` and `fit_params#robust`, so you can compare the slopes side by side.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">universes</span><span class="p">:</span></summary>

```yaml
  baseline:
    decisions:
      fit_method: ordinary_least_squares
      outlier_handling: keep_all
  robust:
    derived_from: baseline
    decisions:
      fit_method: robust_linear
```

</details>

</div>

<div class="astra-glance__text" markdown>

**Insights** pair claims with evidence.
Here, a **prior insight** from [a study of Cepheid stars](https://doi.org/10.3847/0004-637X/824/2/74) motivates the choice of a robust fit.

The **finding** in this example cites both tables. A reviewer can check the sign of each slope, then compare their magnitudes to see how much the estimate changed.

</div>

<div class="astra-glance__file" markdown>

<details markdown open>
<summary><span class="nt">prior_insights</span><span class="p">:</span></summary>

```yaml
  influential_stars:
    claim: >-
      Individual stars can strongly
      influence a least-squares fit.
    evidence:
      - doi: "10.3847/0004-637X/824/2/74"
```

</details>

<details markdown open>
<summary><span class="nt">findings</span><span class="p">:</span></summary>

```yaml
  slope_direction:
    claim: >-
      The fitted slope is negative
      with both methods.
    evidence:
      - artifact: fit_params#baseline
      - artifact: fit_params#robust
```

</details>

</div>

</div>

## Building and checking results

The example above describes a plan. A **runner** — such as the early-preview [Lightcone CLI and agent plugin](https://docs.lightconeresearch.org/), or your own script — executes each recipe in a clean checkout and writes a **provenance record** alongside the result.
That record identifies the commit, the hash of each input and the environment used for the run.

[`astra status`](tools/cli.md#astra-status) checks those records against the current analysis.
It can flag a fit as **stale** after the catalog changes. Judging whether the stars in that catalog are representative remains a scientific question.

Another group can [refer to the fit at a specific commit](going-further.md#analyses-at-a-commit) and use it in a new analysis while preserving the link to the original work.

## See ASTRA in the wild

<div class="grid cards" markdown>

-   :lucide-orbit: **Trans-Neptunian object `2010 WD81`**

    ---

    Nolan Koblischke's AI-assisted archival discovery reconstructed in ASTRA v0.1, tracing a fitted 14.4-year orbit across three telescope surveys, twelve analytical decisions, and ruled-out false positives.

    [:lucide-external-link: Live MySTRA view](https://mystviewer.org/NolanKoblischke/dwarf-planet-archival-search) &middot; [:simple-github: GitHub](https://github.com/NolanKoblischke/dwarf-planet-archival-search)

-   :lucide-sparkles: **UNIONS-3500 weak lensing B-modes**

    ---

    Cail Daley's full published cosmology validation study rendered as an interactive living paper backed directly by an ASTRA record.

    [:lucide-external-link: Live MySTRA paper](https://cailmdaley.github.io/unions-bmodes-mystra/)

</div>

## Where to go next

<div class="grid cards" markdown>

-   :lucide-rocket: **Getting started**

    ---

    Walk from an empty folder to validated decisions, provenance records, and checked findings.

    [Start the tutorial :lucide-arrow-right:](getting-started.md)

-   :lucide-file-text: **Write a living report**

    ---

    Pull live values, figures, and decision trails straight into MyST Markdown with MySTRA.

    [Try MySTRA :lucide-arrow-right:](write-a-report.md)

-   :lucide-network: **Going further**

    ---

    Split studies into sub-analyses, use switches, import results at a commit, and track large files with `git-annex`.

    [Explore advanced patterns :lucide-arrow-right:](going-further.md)

-   :lucide-book-open: **Specification & reference**

    ---

    Read the formal [format specification](specification.md), browse the [field reference](elements/index.md), or learn about [community & governance](community.md).

    [Read the spec :lucide-arrow-right:](specification.md)

</div>

<div class="astra-cta-bar" markdown>
[:simple-github: GitHub](https://github.com/astra-project){ .md-button }
[:lucide-package: PyPI (`astra-tools`)](https://pypi.org/project/astra-tools/){ .md-button }
[:lucide-package: npm (`@astra-spec/sdk`)](https://www.npmjs.com/package/@astra-spec/sdk){ .md-button }
[:simple-discord: Discord (`#astra`)](https://discord.gg/EbG6JKuyAx){ .md-button }
</div>
