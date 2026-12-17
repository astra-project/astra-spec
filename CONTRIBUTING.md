# Contributing to ASTRA

:+1: First of all: Thank you for taking the time to contribute!

The following is a set of guidelines for contributing to
ASTRA. These guidelines are not strict rules.
Use your best judgment, and feel free to propose changes to this document
in a pull request.

## Table Of Contents

* [Code of Conduct](#code-of-conduct)
* [Guidelines for Contributions and Requests](#contributions)
  * [Reporting issues and making requests](#reporting-issues)
  * [Proposing significant changes (RFCs)](#rfcs)
  * [Adding new elements yourself](#adding-elements)
  * [Signing off your contribution (DCO)](#dco)
* [Repository layout](#repository-layout)
* [Development](#development)
* [Best Practices](#best-practices)
  * [How to write a great issue](#great-issues)
  * [How to create a great pull/merge request](#great-pulls)

<a id="code-of-conduct"></a>

## Code of Conduct

The ASTRA team strives to create a
welcoming environment for editors, users and other contributors.
Please carefully read our organization-wide
[Code of Conduct](https://github.com/astra-project/.github/blob/main/CODE_OF_CONDUCT.md).

<a id="contributions"></a>

## Guidelines for Contributions and Requests

<a id="reporting-issues"></a>

### Reporting problems and suggesting changes to the data model

Please use our [Issue Tracker][issues] for any of the following:

- Reporting problems
- Requesting new schema elements

For open-ended questions, sharing analyses, or informal design discussions before opening an issue, join `#astra` on the [Lightcone Research Discord](https://discord.gg/EbG6JKuyAx).

<a id="rfcs"></a>

### Proposing significant changes (RFCs)

Significant or contested changes — new schema concepts, breaking changes,
versioning and compatibility rules, or changes to the process itself — go through the
[RFC process](https://astra-spec.org/latest/rfc-process/). Start by opening an issue
with the *RFC proposal* template, then add a draft under
[`rfcs/`](rfcs/) using [`rfcs/0000-template.md`](rfcs/0000-template.md). Small,
low-risk changes do not need an RFC; open an issue or pull request directly.

<a id="adding-elements"></a>

### Adding new elements yourself

Please submit a [Pull Request][pulls] to submit a new term for consideration.

<a id="dco"></a>

### Signing off your contribution (DCO)

Contributions are accepted under the [Developer Certificate of Origin](https://developercertificate.org/).
Once a pull request is approved, each of its authors signs it by posting the comment the DCO check asks for:
"I have read the Developer Certificate of Origin and I hereby sign the DCO for this PR".
A commit pushed after the approval needs a new approval and new sign-offs.

## Repository layout

This repository (`astra-spec`) holds the LinkML schema and the documentation site.

```
src/astra/
  schema/       # LinkML schema source (edit these)
  datamodel/    # Generated Python datamodel (do not edit directly)
docs/           # Documentation source (Zensical → astra-spec.org)
conformance/    # Conformance suite: analysis cases with their verdicts (documents: tests/data/)
project/        # Generated: JSON Schemas, JSON-LD context and rules.json (committed); TS, OWL, Java and more
tools/          # Generators and checks of the schema files and the docs
linkml-templates/  # Templates for the generated field reference and Pydantic models
```

The Python CLI and SDK (`astra-tools`) live in a separate repository: [`astra-project/astra-tools`](https://github.com/astra-project/astra-tools). Both packages share the `astra.*` Python namespace via [PEP 420](https://peps.python.org/pep-0420/). The `astra-spec` package ships the LinkML sources and the generated JSON Schemas, JSON-LD context and `rules.json` under `astra.schema` (read them through `importlib.resources`), and the generated Python datamodels under `astra.datamodel`.

The datamodels of the two documents are LinkML's dataclasses (`analysis`, `provenance`) and Pydantic models (`astra_pydantic`, `provenance_pydantic`). They are a typed view of a document the JSON Schema accepted, not a validator: they don't check the patterns of the named types, the class rules or the maps' keys.

```python
from astra.datamodel.astra_pydantic import Analysis

analysis = Analysis.model_validate(document)  # `document`: an astra.yaml the JSON Schema accepted
analysis.outputs["result"].id                # "result": each entry takes its key as its id
```

## Development

```bash
git clone https://github.com/astra-project/astra-spec.git
cd astra-spec
uv sync --dev
```

Requires Python 3.10+, [uv](https://docs.astral.sh/uv/), and [just](https://github.com/casey/just/).

```bash
just test         # Schema generation, Python datamodels, pytest, schema lint
just lint         # LinkML schema lint
just gen-schema   # Regenerate the JSON Schemas, JSON-LD context and rules.json
just gen-python   # Regenerate Python datamodels
just gen-doc      # Regenerate the field reference docs
just docs-serve   # Live-reload local preview of the docs site
just --list       # Everything else
```

The site mounts the reference pages from [astra-tools](https://github.com/astra-project/astra-tools), [astra-typescript](https://github.com/astra-project/astra-typescript) and [MySTRA](https://github.com/astra-project/MySTRA).
Edit those pages in their source repositories. To preview local changes alongside the guides here, run

```bash
just docs_local="typescript=../astra-typescript mystra=../MySTRA" docs-serve
```

Restart the preview after editing a mounted page. Projects omitted from `docs_local` use the tags or full commit IDs pinned in [zensical.toml](zensical.toml).

The release recipe (`just release X.Y.Z`) regenerates the generated files with the version, updates `CITATION.cff`, commits both and creates an annotated tag. Pushing the tag triggers the `Deploy versioned docs on tag` workflow, which publishes the versioned docs to `gh-pages` via mike.

<a id="best-practices"></a>

## Best Practices

<a id="great-issues"></a>

### GitHub Best Practices

- **Issues** ([GitHub guide][about-issues])
    - Keep issues focused and actionable; break complex proposals down into smaller issues where possible.
    - Include a minimal `astra.yaml` fixture and exact tool versions when reporting validation bugs.
- **Pull Requests** ([GitHub guide][about-pulls])
    - Keep pull requests atomic and focused on a single issue or RFC, referencing it with standard keywords (e.g., `Fixes #123`).
    - Always work on a feature branch off `main` rather than pushing directly to `main`.
    - Ensure CI checks (`just test`, `just lint`, and the docs build) pass before requesting review.

### Schema Modeling Best Practices

The schema is authored in [LinkML](https://linkml.io/linkml) (see the [LinkML overview](https://linkml.io/linkml/intro/overview.html) and [schemas guide](https://linkml.io/linkml/schemas/index.html)):

- **Naming conventions:** Use `UpperCamelCase` for classes and enums, `snake_case` for slots, and plural names for multivalued slots.
- **Documentation:** Give every class, slot, and enum value clear descriptions in plain language without typos.
- **Examples and negative tests:** Every new schema constraint needs valid and invalid fixtures in `tests/data/` and a corresponding entry in `tests/test_constraints.py` (with each invalid fixture failing for a single clear reason).
- **Constrained values:** Use LinkML enums for closed sets of categorical values rather than open-ended strings.
- **Regenerate artifacts:** After editing `src/astra/schema/*.yaml`, run `just gen-schema`, `just gen-python`, and `just gen-doc` and commit the regenerated files alongside your schema and documentation changes.

[about-issues]: https://docs.github.com/en/issues/tracking-your-work-with-issues/about-issues
[about-pulls]: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests
[issues]: https://github.com/astra-project/astra-spec/issues/
[pulls]: https://github.com/astra-project/astra-spec/pulls/
