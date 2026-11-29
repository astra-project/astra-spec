# Getting started

A self-contained tour of the ASTRA format: scaffold a project, edit the analysis, validate it, inspect it, define universes, and attach evidence. It assumes the `astra` CLI is already installed — see [installation](installation.md).

If you'd rather see the schema first, jump to the [specification](specification.md).

## Scaffold a project

Use [`astra init`](cli.md#astra-init) to create a minimal project layout:

```bash
astra init my-analysis
cd my-analysis
```

This produces:

```
my-analysis/
├── .gitignore
└── astra.yaml              # Analysis specification (source of truth)
```

The scaffolded `astra.yaml` is an empty, valid analysis: a `spec_version` and a `label`. It validates as-is — you can edit incrementally rather than rewriting from scratch.

> **Tip:** Where no git repository holds the new directory, `astra init` runs `git init` in it and makes a first commit.

`astra init` never overwrites existing files, so it is safe to run in a directory that already has content, and to run again: it creates only what is missing, and a directory that already has an `astra.yaml` keeps it.

## Edit the analysis

The scaffold gives you a working starting point; what follows is a boiled-down view of the structure you'll be editing. Every analysis states its **`spec_version`** and usually declares its **`outputs:`**, with **`inputs:`** and **`decisions:`** — plus optional metadata (`label`, `description`, `tags`).

```yaml
spec_version: "0.1.0"
label: My Analysis

description: |                    # short free-prose orientation
  One paragraph describing the analysis.

inputs:
  primary_data:
    path: data/primary.csv        # a file tracked in git with the analysis
    description: "Source dataset"

outputs:
  main_result:
    type: metric                  # metric | figure | table | data | report
    format: json                  # file extension, no dot; required from 0.1.0
    description: "Primary output"
    decisions: [example_method]   # contract: only these decisions are visible to the recipe
    recipe:
      command: python src/main.py --method {decisions.example_method} --out {output}

decisions:
  example_method:
    label: "Example Method"
    options:
      option_a: { label: "Option A" }
      option_b: { label: "Option B" }
```

A few things worth noting:

- **Decisions parameterize outputs.** `Output.decisions` declares the contract — only the listed decisions resolve inside `recipe.command`. The validator rejects `{decisions.foo}` if `foo` isn't in the list.
- **Recipe placeholders.** The command runs in the folder containing this `astra.yaml`. Four forms are legal: `{inputs}` (all declared inputs, space-separated), `{inputs.<id>}` (one declared input), `{decisions.<id>}` (one declared decision), and `{output}` (where to write). `{{` and `}}` are literal braces.
- **Rich reports live alongside `astra.yaml`.** The spec keeps a single optional `description`; a fuller write-up — figures, citations, multi-page structure — is built next to the analysis and references its elements rather than restating them. [MySTRA](https://github.com/LightconeResearch/MySTRA) is one framework that does this.
- **Constraints between options.** `requires:` and `incompatible_with:` (format: `decision.option`) gate which option combinations are valid. They are checked against each universe when you validate the analysis.

## Validate

Run [`astra validate`](cli.md#astra-validate) on the analysis's folder:

```bash
astra validate .
```

Validation runs in three stages, each gating the next:

1. **Parsing** — the file is YAML 1.2 whose content is a map, with no key twice.
2. **Schema validation** — the JSON Schema (generated from the LinkML schema) checks types, required fields, and format patterns (ID pattern, version pattern, DOI pattern, …).
3. **Semantic validation** — clashing IDs, input files exist and are tracked in git, declared analyses and addresses resolve, recipe template placeholders match `Output.inputs` / `Output.decisions`, output dependency graph has no cycles, constraint references resolve, universes are complete and consistent.

A clean run prints:

```text
astra.yaml: valid, 0 error(s), 0 warning(s)
```

When something is wrong, errors print by file, as `line:col level CODE message`:

```text
astra.yaml
  20:16 error UNDECLARED_TEMPLATE_REF `{decisions.foo}` isn't a placeholder of this output: it takes `{inputs}`, `{output}`, and `{inputs.<entry>}` and `{decisions.<entry>}` for an entry of its `inputs` or `decisions` as written; `{{` and `}}` are literal braces
astra.yaml: invalid, 1 error(s), 0 warning(s)
```

Non-blocking warnings print in yellow: the validator still returns success but surfaces them so authors can clean the record up.

## Inspect

[`astra info`](cli.md#astra-info) prints a Rich-rendered summary: the analysis's label and description, then its inputs, outputs, decisions and universes, followed by the same for each analysis it declares, if any.

```bash
astra info
```

```text
My Analysis
Spec version: 0.1.0

One paragraph describing the analysis.

Inputs: 1 | Outputs: 1 | Decisions: 1 | Universes: 0

Inputs:
┏━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ ID           ┃ Path             ┃ Description    ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ primary_data │ data/primary.csv │ Source dataset │
└──────────────┴──────────────────┴────────────────┘

Outputs:
┏━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━┓
┃ ID          ┃ Type   ┃ Recipe                                               ┃ Description    ┃
┡━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━┩
│ main_result │ metric │ python src/main.py --method                          │ Primary output │
│             │        │ {decisions.example_method} --out {output}            │                │
└─────────────┴────────┴──────────────────────────────────────────────────────┴────────────────┘

Decisions:
example_method: Example Method
└── Options:
    ├── option_a: Option A
    └── option_b: Option B
```

Once the analysis has universes (next section), `astra info` lists them, and [`astra view`](cli.md#astra-view) shows the analysis as it is in one of them: the option it selects for each decision, and each output's result with where it goes.

## Define universes

A *universe* selects options for every decision used by a recipe or switch anywhere in the local analysis tree, even in a stage the root never references. You can build a sub-analysis output directly when its choices and dependencies resolve in that universe. A repository can define several universes, each with its own results.

Define universes under `universes` in the repository root's `astra.yaml`. Each used decision needs an explicit or inherited selection. [Elements](specification.md#elements)

```yaml
universes:
  baseline:
    description: Default configuration using standard practices
    decisions:
      example_method: option_a
```

Add a second universe by hand, next to `baseline`, to flex an alternative path:

```yaml
universes:
  alt:
    description: Alternative method choice
    decisions:
      example_method: option_b
```

Validate, and inspect the universes:

```bash
astra validate .              # full validation, universes included
astra view alt                # the selection alt makes, and the results it builds
```

The validator checks that each used decision has a selection, that the option exists, and that the selections satisfy their `requires` and `incompatible_with` constraints. For example, if `model.svm` requires `scaling.standard`, a universe selecting `svm` must also select `standard`.

The root can select a decision in `feature_extraction/astra.yaml` by its folder address.
Snake_case is the recommended style for elements and folders. ASCII letters,
digits, underscores and hyphens work directly in a URL path. Use the exact
spelling in addresses, as in `2MASS.model-fit.method`. For scientific notation,
give the output an ID such as `chi2` and the label `χ²`.

```yaml
universes:
  baseline:
    decisions:
      random_seed: seed_42              # root decision
      feature_extraction.method: pca    # selection inside a sub-analysis
```

## Add evidence (optional)

ASTRA decisions can cite literature. You author the citation in `astra.yaml` — a `prior_insight` with a claim, the source DOI, and the quoted text that supports it — and link the insight to the decision option it justifies:

```yaml
prior_insights:
  attention_scales:
    claim: "Self-attention scales better than recurrence."
    evidence:
      - doi: "10.48550/arXiv.1706.03762"
        version: 7
        quote:
          exact: "Attention Is All You Need"

decisions:
  architecture:
    label: "Architecture"
    options:
      transformer:
        label: "Transformer"
        insights: [attention_scales]   # link the option to the insight
      rnn:
        label: "RNN"
```

The chain *option → insight → evidence → DOI* is what gives a decision an auditable trail back to the literature.

[`astra validate --verify-evidence`](cli.md#astra-validate) reads each evidence entry that cites a DOI, looks up the cached PDF for that DOI, and fuzzy-matches the `quote.exact` against the extracted text; where the evidence has a `location` that gives a page, the quote must be on that page:

```bash
astra validate . --verify-evidence
```

Papers are kept in astra's cache (`~/.cache/astra/papers/` on Linux). [`astra paper add`](cli.md#astra-paper) puts one there: it downloads an arXiv paper, and takes any other from a PDF you give with `--pdf`. `astra paper list` shows the papers the cache holds, and `astra paper path` gives a cached PDF's path, to read the paper and copy a quote from it. A paper missing from the cache, or a quote not found, is an error of the validation report.

Artifact-backed evidence (typical for `findings:`) cites an output's results rather than a paper: `--verify-evidence` counts it as skipped, and [`astra check`](cli.md#astra-check) gives it the status of the results it cites.

## What ASTRA doesn't run

The CLI validates and inspects analyses and checks their results. A runner supplies the input paths, selected options and output path, then runs the POSIX shell command beside the `astra.yaml` that declares it. In that folder it writes the result under `results/` and its record under `.astra/records/`. Each uses a universe subdirectory for outputs built per universe. [`astra check`](cli.md#astra-check) compares the record with the analysis.

This separation is intentional: the spec stays stable as the agent and execution layer evolves. ASTRA's job is to make every analytical choice explicit, traceable, and verifiable; the choice of *runner* is yours.
