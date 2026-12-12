# <picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/brand/astra-compact-dark.svg"><img src="https://raw.githubusercontent.com/astra-project/astra-spec/main/docs/assets/brand/astra-compact.svg" width="28" height="28" alt=""></picture> ASTRA

**Would your conclusions change if you made a different analysis choice?**

ASTRA is a YAML format for reproducible research. An `astra.yaml` file connects each finding to the data, code and decisions behind it. A colleague or an AI agent can follow the same steps or explore a different choice.

[Watch the 55-second demo](https://astra-spec.org/0.1.0rc3/assets/astraspecdemo.mp4) · [Quick start](#quick-start) · [Documentation](https://astra-spec.org/) · [Specification](https://github.com/astra-project/astra-spec/blob/main/docs/specification.md)

The [Iris example](https://github.com/astra-project/astra-spec/blob/main/examples/iris/astra.yaml) asks what happens when you switch classifiers but keep the training data, scaling, test split and random seed fixed. Each set of choices is called a **universe**.

| Universe | Model | Accuracy file |
| --- | --- | --- |
| `baseline` | Random forest | `results/baseline/accuracy.json` |
| `svm_focused` | Support vector machine | `results/svm_focused/accuracy.json` |

## Quick start

Use Python 3.11+, Git, curl and [uv](https://docs.astral.sh/uv/). In a new, empty directory, download the analysis and compare the two training plans.

```bash
uv tool install 'astra-tools==0.3.0rc5'
git init
curl -fsSLo astra.yaml https://raw.githubusercontent.com/astra-project/astra-spec/v0.1.0rc3/examples/iris/astra.yaml
astra validate
astra view baseline
astra view svm_focused
```

Look for `--model random_forest` and `--model svm` in the training commands. `astra view` previews commands without running them. The Iris example contains the plan only.

## One dataset, two classifiers

In this excerpt from `astra.yaml`, the second universe inherits every choice from the first except the model.

```yaml
universes:
  baseline:
    decisions:
      scaling: standard
      model: random_forest
      test_size: small
      random_seed: seed_42
  svm_focused:
    derived_from: baseline
    decisions:
      model: svm
```

Try changing `model: svm` to `model: logistic` and running `astra view svm_focused` again. The training command changes. The baseline still uses a random forest.

## Next steps

- [Start your own analysis](https://github.com/astra-project/astra-spec/blob/main/docs/getting-started.md) and check which results need updating when an input changes.
- Inspect the Iris example with the [Python SDK and CLI](https://github.com/astra-project/astra-tools) or the [TypeScript SDK](https://github.com/astra-project/astra-typescript).
- [Compute two measurements and publish them](https://github.com/astra-project/astra-spec/blob/main/docs/write-a-report.md) in MyST Markdown with [MySTRA](https://github.com/astra-project/MySTRA).
- [Install the schema package](https://github.com/astra-project/astra-spec/blob/main/docs/installation.md#astra-spec) for the LinkML sources, JSON Schemas and Python models.

If ASTRA helps your research, **star this repository** to help other researchers find it.

## Citation and license

ASTRA stands for *Agentic Schema for Transparent Research Artifacts*. Please [cite ASTRA](https://github.com/astra-project/astra-spec/blob/main/CITATION.cff) and include the schema version you used.

[Lightcone Research](https://github.com/LightconeResearch) · [Schema under CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Code under BSD 3-Clause](https://github.com/astra-project/astra-spec/blob/main/LICENSE)
