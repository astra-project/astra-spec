<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/brand/astra-lockup-descriptor-dark.svg">
    <img alt="ASTRA — Agentic Schema for Transparent Research Artifacts" src="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/brand/astra-lockup-descriptor.svg" width="560">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/astra-project/astra-spec/actions/workflows/main.yaml"><img alt="Build and test" src="https://github.com/astra-project/astra-spec/actions/workflows/main.yaml/badge.svg"></a>
  <a href="https://astra-spec.org"><img alt="Docs" src="https://img.shields.io/badge/docs-astra--spec.org-334155.svg"></a>
  <a href="https://discord.gg/EbG6JKuyAx"><img alt="Discord #astra" src="https://img.shields.io/badge/discord-%23astra-5865F2.svg"></a>
  <a href="https://creativecommons.org/licenses/by/4.0/"><img alt="Schema license: CC BY 4.0" src="https://img.shields.io/badge/schema-CC_BY_4.0-lightgrey.svg"></a>
  <a href="https://opensource.org/license/bsd-3-clause"><img alt="Code license: BSD 3-Clause" src="https://img.shields.io/badge/code-BSD_3--Clause-blue.svg"></a>
</p>

ASTRA is an **open standard for reproducible and inspectable research**. It defines how to record a scientific analysis so that others can judge whether the evidence supports its conclusions. Researchers and AI agents can trace a claim to a specific figure or measurement, inspect the data and code that produced it, and examine the reasoning behind key decisions.

[Quick start](#quick-start) · [Live examples](#see-astra-in-the-wild) · [Specification](https://github.com/astra-project/astra-spec/blob/main/docs/specification.md) · [Contribute](#help-shape-the-standard)

<p align="center">
  <a href="https://astra-spec.org/latest/assets/astraspecdemo.mp4">
    <img alt="Watch how astra.yaml connects inputs, fitting choices and evidence to a result, then see astra validate check the analysis." src="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/astraspecdemo.gif" width="100%">
  </a>
</p>

## Quick start

Use Git, curl and [uv](https://github.com/astra-project/astra-spec/blob/main/docs/installation.md#install-uv). In a new, empty directory, download the [Iris example](https://github.com/astra-project/astra-spec/blob/main/examples/iris/astra.yaml) and compare its two training plans.

```bash
uv tool install astra-tools
git init
curl -fsSLo astra.yaml https://raw.githubusercontent.com/astra-project/astra-spec/main/examples/iris/astra.yaml
astra validate
astra view baseline
astra view svm_focused
```

Look for `--model random_forest` and `--model svm` in the training commands. `astra view` previews commands without running them. The Iris example contains the plan only.

## See ASTRA in the wild

- **[Trans-Neptunian object 2010 WD81](https://mystviewer.org/NolanKoblischke/dwarf-planet-archival-search)** — Follow Nolan Koblischke's search through telescope archives and see how 14.4 years of observations constrain the object's orbit. [Explore the analysis on GitHub](https://github.com/NolanKoblischke/dwarf-planet-archival-search).
- **[UNIONS-3500 weak lensing B-modes](https://cailmdaley.github.io/unions-bmodes-mystra/)** — Explore Cail Daley's interactive paper and trace its cosmic shear validation results back to the ASTRA record.

## Next steps

- [Start your own analysis](https://github.com/astra-project/astra-spec/blob/main/docs/getting-started.md) and check which results need updating when an input changes.
- Inspect the Iris example with the [Python SDK and CLI](https://github.com/astra-project/astra-tools) (`astra-tools` on PyPI) or the [TypeScript SDK](https://github.com/astra-project/astra-typescript) (`@astra-spec/sdk` on npm).
- [Compute two measurements and publish them](https://github.com/astra-project/astra-spec/blob/main/docs/write-a-report.md) in MyST Markdown with [MySTRA](https://github.com/astra-project/MySTRA).
- [Install the schema package](https://github.com/astra-project/astra-spec/blob/main/docs/installation.md#astra-spec) for the LinkML sources, JSON Schemas and Python models.
- Try building an ASTRA analysis with your coding agent using the early-preview [Lightcone CLI and agent plugin](https://docs.lightconeresearch.org/).

## Help shape the standard

Anyone can propose a change to ASTRA. If a step in your analysis is hard to describe in `astra.yaml`, share a small example and explain what you wanted to express — open an issue or join `#astra` on the [Lightcone Research Discord](https://discord.gg/EbG6JKuyAx).

The [community guide](https://astra-spec.org/latest/community/#contributing) explains where to open an issue and how to contribute. Significant or contested changes go through a public [request for comments (RFC)](https://astra-spec.org/latest/rfc-process/).

If ASTRA helps your research, **star this repository** to help other researchers find it.

## Citation and license

Please [cite ASTRA](https://github.com/astra-project/astra-spec/blob/main/CITATION.cff) and include the schema version you used.

[Lightcone Research](https://lightconeresearch.org) · [Discord (`#astra`)](https://discord.gg/EbG6JKuyAx) · [Schema under CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Code under BSD 3-Clause](https://github.com/astra-project/astra-spec/blob/main/LICENSE)
