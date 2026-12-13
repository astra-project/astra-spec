# Write a report with MyST and MySTRA

How much does one large measurement affect a summary? For the values **2, 4 and 18**, the mean is **8** and the median is **4**.

You write the scientific argument in [MyST Markdown](https://mystmd.org/) and refer to decisions, numbers and figures by name.
When MyST builds the site, [MySTRA](mystra/index.md) reads those values from the analysis and its result files.

## Set up the analysis

Install the [ASTRA CLI](installation.md#command-line) and [MyST](installation.md#myst-and-mystra). Start outside any existing Git repository.
If you already have an analysis with results, [set up MyST](#set-up-myst) in its root and substitute your own decision and output names below.

```bash
astra init summaries
cd summaries
```

Save this small Python script as `summary.py`. It takes the name of a statistic and prints its value.

```python title="summary.py"
import sys
from statistics import mean, median

measurements = [2, 4, 18]
statistic = {"mean": mean, "median": median}[sys.argv[1]]
print(statistic(measurements))
```

Replace the contents of `astra.yaml` with the following analysis.
The recipe passes the option selected in each [universe](getting-started.md#a-decision-and-its-universes) to the same script.

```yaml title="astra.yaml"
spec_version: "0.1.0"
label: A typical measurement

decisions:
  statistic:
    label: Summary statistic
    rationale: Check how much the largest measurement affects the estimate.
    options:
      mean: {label: mean}
      median: {label: median}

outputs:
  estimate:
    type: metric
    format: json
    decisions: [statistic]
    recipe:
      command: python summary.py {decisions.statistic} > {output}

universes:
  baseline:
    decisions: {statistic: mean}
  robust:
    decisions: {statistic: median}
```

## Produce the two numbers

Check the analysis and inspect each command. `astra view` fills in the method and output path without running the recipe.

```bash
astra validate
astra view baseline
astra view robust
```

For this preview, run the two commands yourself from the analysis root.

```bash
mkdir -p results/baseline results/robust
python summary.py mean > results/baseline/estimate.json
python summary.py median > results/robust/estimate.json
```

MySTRA can now display the two files. These commands leave no provenance records, so `astra status --all` will still report missing records.
For a publication, use a [runner and check the records](getting-started.md#results-and-records) before sharing the numbers.

## Set up MyST

Create `myst.yml` beside `astra.yaml`. It tells MyST which plugin to load, which page to build and which theme to use: the [ASTRA theme](https://github.com/astra-project/astra-theme), MyST's book theme with the ASTRA components.

```yaml title="myst.yml"
version: 1
project:
  plugins:
    - https://github.com/astra-project/MySTRA/releases/download/v0.1.0/mystra.mjs
  toc:
    - file: index.md
site:
  template: https://github.com/astra-project/astra-theme/releases/download/v0.1.0/astra-book-theme.zip
```

## Write the page

Create `index.md` in the same folder. A **role** inserts a value into a sentence. A **directive** places a whole block on the page.

```markdown title="index.md"
# A typical measurement

The {astra:value}`decisions.statistic` is {astra:value}`outputs.estimate`.
The {astra:value universe=universes.robust}`decisions.statistic` is
{astra:value universe=universes.robust}`outputs.estimate`.

:::{astra} decisions.statistic
:::
```

The first sentence uses `baseline`, the first universe in `astra.yaml`.
The second selects `robust` for both the decision and the metric.
The block below the sentences shows the decision and its options.

## Preview and publish

Run `myst start` from the analysis root and open the local address it prints.
The paragraph above the decision should read as follows.

> The mean is 8. The median is 4.

Try changing 18 to 24 in `summary.py` and rerunning both commands in a second terminal.
Save `index.md` again or restart MyST to refresh the page.
The mean rises to 10 and the median stays at 4. The Markdown stays the same.

Now consider the sentence “The mean is twice the median.” It was true for the original data, but the new numbers contradict it.
MySTRA updates the values when you rebuild the page. You decide whether the interpretation still holds.

Stop the preview with Ctrl+C. Run `myst build --html` to write a static site to `_build/html/`.

## More ways to use the analysis

- [Set the universe for a whole page](mystra/reference/configuration.md#project-root-and-universe) or [read a cell from a table](mystra/authoring/live-values.md#table-outputs).
- [Embed a figure](mystra/authoring/block-embeds.md) and [refer to it by number](mystra/authoring/inline-references.md#numbered-references).
- [Split a report across pages](mystra/authoring/multi-page.md) or [customise the theme](mystra/reference/theming.md).
