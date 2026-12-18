<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/brand/astra-lockup-descriptor-dark.svg">
    <img alt="ASTRA — Agentic Schema for Transparent Research Artifacts" src="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/brand/astra-lockup-descriptor.svg" width="560">
  </picture>
</p>

<p align="center">
  <strong>The open, Git-native middle layer between scientific papers and code.</strong>
</p>

<p align="center">
  <a href="https://github.com/astra-project/astra-spec/releases/latest"><img alt="Release" src="https://img.shields.io/github/v/release/astra-project/astra-spec?color=A67C3C&label=spec"></a>
  <a href="https://astra-spec.org"><img alt="Docs" src="https://img.shields.io/badge/docs-astra--spec.org-334155.svg"></a>
  <a href="https://pypi.org/project/astra-tools/"><img alt="PyPI" src="https://img.shields.io/pypi/v/astra-tools?color=4E5A70&label=PyPI"></a>
  <a href="https://www.npmjs.com/package/@astra-spec/sdk"><img alt="npm" src="https://img.shields.io/npm/v/%40astra-spec/sdk?color=3F7280&label=npm"></a>
  <a href="https://discord.gg/EbG6JKuyAx"><img alt="Discord #astra" src="https://img.shields.io/badge/discord-%23astra-5865F2.svg"></a>
  <a href="https://github.com/astra-project/astra-spec/actions/workflows/main.yaml"><img alt="Build and test" src="https://github.com/astra-project/astra-spec/actions/workflows/main.yaml/badge.svg"></a>
  <a href="https://creativecommons.org/licenses/by/4.0/"><img alt="Schema license: CC BY 4.0" src="https://img.shields.io/badge/schema-CC_BY_4.0-lightgrey.svg"></a>
  <a href="https://opensource.org/license/bsd-3-clause"><img alt="Code license: BSD 3-Clause" src="https://img.shields.io/badge/code-BSD_3--Clause-blue.svg"></a>
</p>

<p align="center">
  <a href="https://www.lightconeresearch.org/blog/astra-v0-1"><strong>Release Post</strong></a> ·
  <a href="#see-astra-in-the-wild">Live Examples</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#ecosystem">Ecosystem</a> ·
  <a href="https://astra-spec.org/latest/specification/">Specification</a> ·
  <a href="#help-shape-the-standard">Contribute</a>
</p>

AI agents can run dozens of pipelines, sensitivity checks, and follow-up analyses in a single afternoon — yet science still ships findings as static PDFs and disconnected scripts. **ASTRA** (*Agentic Schema for Transparent Research Artifacts*) is an open standard that gives computational results a permanent, inspectable identity of their own, so humans and agents can audit every analytical choice, verify claims against data and code, and import prior findings into new work like software packages.

<p align="center">
  <a href="https://astra-spec.org/latest/assets/astraspecdemo.mp4">
    <img alt="Watch how astra.yaml connects inputs, fitting choices and evidence to a result, then see astra validate check the analysis." src="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/astraspecdemo.gif" width="100%">
  </a>
</p>

## See ASTRA in the wild

- **[Trans-Neptunian object `2010 WD81`](https://mystviewer.org/NolanKoblischke/dwarf-planet-archival-search)** ([GitHub](https://github.com/NolanKoblischke/dwarf-planet-archival-search) · [Anthropic write-up](https://www.anthropic.com/research/new-dwarf-planet-hidden-in-public-data)) — Nolan Koblischke's Claude-assisted archival discovery reconstructed in ASTRA v0.1, tracing a fitted 14.4-year orbit across 43 detections from three telescope surveys, twelve analytical decisions, and ruled-out false positives.
- **[UNIONS-3500 weak lensing B-modes](https://cailmdaley.github.io/unions-bmodes-mystra/)** — Cail Daley's full published cosmology study rendered as an interactive living paper backed directly by an ASTRA record.
- **[ASTRA v0.1 interactive release post](https://www.lightconeresearch.org/blog/astra-v0-1)** — Step-by-step interactive walkthrough of how a study unpacks into ASTRA records and how `2010 WD81`'s orbit traces down to code, data, and dead ends.

## Why ASTRA?

- **Choices, alternatives, and dead ends out in the open:** Record methodological decisions, rationales, and ruled-out `excluded` paths explicitly so negative results stay inspectable and sensitivity checks become routine.
- **Claims anchored in traceable evidence:** Cite prior literature by DOI and verbatim quote to justify choices coming in, and pin new findings directly to the figures, tables, and numerical outputs going out.
- **Re-executable code, captured environments, and provenance:** Pair every artifact with its Git commit, software environment, and input hashes so tools flag stale downstream results automatically.
- **Federated on Git, open data storage via `git-annex`:** Every ASTRA analysis is a standard Git repository identified permanently by its commit ID — shareable on GitHub or GitLab with no central database, and paired with `git-annex` or Git LFS for large datasets across Globus, Zenodo, institutional servers, or S3.
- **Composable across studies:** Import a verified result from an earlier commit of your own history or another group's repository without re-running upstream pipelines.
- **Living papers via MySTRA:** Pull numbers, tables, figures, and decision trails straight into [MyST Markdown](https://mystmd.org/) so papers stay synchronized with the underlying record.

### How ASTRA fits alongside existing tools

| Approach | Executes code | Records analytical choices & dead ends | Binds claims & literature quotes to outputs | Federated Git identity & cross-study import |
| --- | --- | --- | --- | --- |
| **Static PDF + GitHub repo** | Manual | Prose only (unlinked) | Unlinked | — |
| **Workflow managers** (Snakemake, Nextflow) | Yes | Implicit in configs | — | Single-pipeline focus |
| **Experiment trackers** (MLflow, W&B) | — | Hyperparameters only | — | Central server / vendor DB |
| **ASTRA v0.1** | Any runner or agent | **Explicit (`decisions`, `excluded`, `universes`)** | **Yes (`prior_insights`, `findings`)** | **Yes (Git commit ID + `git-annex`)** |

## What an `astra.yaml` looks like

Every ASTRA study is a Git repository with an `astra.yaml` at its root describing inputs, decisions, outputs, universes, and evidence-backed findings:

```yaml
spec_version: "0.1.0"
label: Period-luminosity fit

decisions:
  fit_method:
    label: Line fitting method
    rationale: Test how strongly influential stars affect the fitted slope.
    options:
      ordinary_least_squares: { label: Ordinary least squares }
      robust_linear:          { label: Robust linear fit, insights: [influential_stars] }
      drop_faintest:          { label: Drop faintest 10%, excluded: Biases slope toward bright stars }

universes:
  baseline: { decisions: { fit_method: ordinary_least_squares } }
  robust:   { derived_from: baseline, decisions: { fit_method: robust_linear } }

findings:
  slope_direction:
    claim: The fitted slope remains negative under both fitting methods.
    evidence:
      - artifact: fit_params#baseline
      - artifact: fit_params#robust
```

## Quick start

Inspect a multi-universe analysis in 30 seconds using Git, `curl`, and [uv](https://astra-spec.org/latest/installation/#install-uv):

```bash
uv tool install astra-tools
mkdir iris-demo && cd iris-demo && git init
curl -fsSLo astra.yaml https://raw.githubusercontent.com/astra-project/astra-spec/main/examples/iris/astra.yaml
astra validate
astra view baseline
astra view svm_focused
```

`astra validate` checks the repository and schema rules; `astra view` resolves each universe's commands and output paths without executing them (compare `--model random_forest` in `baseline` vs. `--model svm` in `svm_focused`).

- **Want a hands-on runnable tutorial?** Follow [Write a report](https://astra-spec.org/latest/write-a-report/) to compute live numbers and render a MySTRA paper locally.
- **Want your coding agent to build an ASTRA analysis?** Try the early-preview [Lightcone CLI and agent plugin](https://docs.lightconeresearch.org/).
- **Wiring ASTRA into an AI agent or tool?** Point it to [`astra-spec.org/latest/llms.txt`](https://astra-spec.org/latest/llms.txt).

## Ecosystem

ASTRA defines the open record, decoupled from any single runner, model provider, or platform. A full stack of open-source tools is live today under [`astra-project`](https://github.com/astra-project):

| Project | Package / Link | Role |
| --- | --- | --- |
| **`astra-spec`** | [astra-spec.org](https://astra-spec.org) · [PyPI](https://pypi.org/project/astra-spec/) | LinkML schema, JSON Schemas, formal rules, conformance suite, and docs (this repo) |
| **`astra-tools`** | [PyPI](https://pypi.org/project/astra-tools/) · [GitHub](https://github.com/astra-project/astra-tools) | Python SDK and `astra` CLI (`init`, `validate`, `view`, `status`) |
| **`@astra-spec/sdk`** | [npm](https://www.npmjs.com/package/@astra-spec/sdk) · [GitHub](https://github.com/astra-project/astra-typescript) | Zero-Python TypeScript SDK for web viewers, notebooks, and platforms |
| **`MySTRA`** | [GitHub](https://github.com/astra-project/MySTRA) | MyST Markdown plugin turning ASTRA repos into living, record-backed papers |
| **`astra-action`** | [GitHub](https://github.com/astra-project/astra-action) | GitHub Action for validating ASTRA analyses in CI |
| **Lightcone CLI & agent plugin** | [docs.lightconeresearch.org](https://docs.lightconeresearch.org/) | *Early development* — CLI and coding-agent plugin for building and running ASTRA studies |
| **Valency Hub** | [valency.io](https://blog.valency.io/posts/publications-now-connect-with-proofs-and-workflows/) | Open publishing platform cryptographically pinning ASTRA records to published versions |

## Help shape the standard

ASTRA is vendor-neutral, stewarded by [Lightcone Research](https://lightconeresearch.org) and anchored in the [Berkeley Institute for Data Science (BIDS)](https://bids.berkeley.edu/) at UC Berkeley and the [CNRS AI for Science and Science for AI (AISSAI) Center](https://aissai.cnrs.fr/). It is [governed in the open](https://astra-spec.org/latest/governance/) and built to evolve with the community.

- **Try ASTRA on a real study** and open an [issue](https://github.com/astra-project/astra-spec/issues) if something is awkward to express.
- **Propose significant changes** through the public [RFC process](https://astra-spec.org/latest/rfc-process/).
- **Join the conversation** in `#astra` on the [Lightcone Research Discord](https://discord.gg/EbG6JKuyAx), or watch for our next **Agentic AI for Science Summit in Paris (Spring 2027)**.

If an open scientific record matters to your work, **star this repository** — it helps researchers, agent builders, and publishing platforms find and adopt the standard.

## Citation and license

Please [cite ASTRA](https://github.com/astra-project/astra-spec/blob/main/CITATION.cff) and include the schema version you targeted.

- **Schema:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Code:** [BSD 3-Clause](https://github.com/astra-project/astra-spec/blob/main/LICENSE)

[Lightcone Research](https://lightconeresearch.org) · [Discord (`#astra`)](https://discord.gg/EbG6JKuyAx) · [Governance](https://astra-spec.org/latest/governance/) · [Community Guide](https://astra-spec.org/latest/community/)
