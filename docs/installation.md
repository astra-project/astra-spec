# Installation

Choose how you want to work with an `astra.yaml`. All four tools read the same Git repository.
The commands below install the latest release of each package, which reads ASTRA 0.1.

| Task | Setup |
| --- | --- |
| Check an analysis in a terminal | [CLI](#command-line) |
| Write a runner or inspect results in a notebook | [Python SDK](#python) |
| Read an analysis from Node.js | [TypeScript SDK](#typescript) |
| Build a report in Markdown | [MyST and MySTRA](#myst-and-mystra) |

## Install uv

The Python packages install with [uv](https://docs.astral.sh/uv/), which also fetches a suitable Python if you have none.
On macOS and Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

On Windows, and for other ways to install it, see [Installing uv](https://docs.astral.sh/uv/getting-started/installation/).

## Command line

You need [uv](#install-uv) and Git. uv installs the `astra` command in an isolated environment.

```bash
uv tool install astra-tools
astra --version
astra --help
```

To run a single command without installing the tool permanently, use `uvx astra-tools validate` in an analysis repository.
To start a new one, follow [Getting started](getting-started.md). See the [CLI reference](tools/cli.md) for all commands.

## Python

For a script or notebook, add astra-tools to the uv project that runs your code.
This also installs the CLI in the project, as `uv run astra`, so you can skip the separate `uv tool install` step.

```bash
uv add astra-tools
```

To run a single script without a project, use `uv run --with astra-tools script.py`.

From inside the analysis repository, try this in Python (`uv run python`). A valid analysis prints `True`.

```python
from astra import api

print(api.validate().valid)
```

See [Reading an analysis](tools/api.md#reading-an-analysis) for path and offline options.

## TypeScript

For a local repository, use Node.js 20 or later and Git.
Install the SDK in your project.

```bash
npm install @astra-spec/sdk
```

Save this as `check.mjs` in the analysis root and run `node check.mjs`. A valid analysis prints `true`.

```ts
import { validate } from "@astra-spec/sdk/node";

const report = await validate();
console.log(report.valid);
```

The [Node API](typescript/api.md#node-workflows) reads the repository directly.
If you already have JSON from Python or the CLI, use [`@astra-spec/sdk/reports`](typescript/reports.md) to decode it without Git.
For a browser or another host, you can [supply a repository reader](typescript/project-readers.md).

## MyST and MySTRA

Use Node.js 22 or later, npm 10 or later and Git for the MyST CLI shown here.

```bash
npm install -g mystmd
myst --version
```

[Write a report](write-a-report.md) shows how to register MySTRA in `myst.yml` and preview a page.
MyST downloads the plugin on the first build. MySTRA bundles the SDK, so the report needs no separate SDK installation.

## astra-spec

Installing astra-tools also installs astra-spec. If you only need the schema and generated models, add astra-spec on its own to a project on Python 3.10 or later.

```bash
uv add astra-spec
```

The two packages share the `astra` namespace. The LinkML sources, JSON Schemas, JSON-LD context and `rules.json` are in `astra.schema`.
The generated classes in `astra.datamodel` represent analysis documents and records.
Use [`astra.api.validate`](tools/api.md#validate) to check an analysis against the rules.

## Supported ASTRA versions

These examples use `spec_version: "0.1.0"`. The tools accept the 0.1 series.
Older ASTRA 0.0 files use `version` in place of `spec_version`, which triggers `MISSING_FIELD` and `UNKNOWN_FIELD` errors with the current validator.
To read those files, use the 0.2 series of astra-tools and the 0.0 schema.

```bash
uv tool install 'astra-tools<0.3' --with 'astra-spec<0.1'
```

To use them from Python, add them to a project of their own with `uv add 'astra-tools<0.3' 'astra-spec<0.1'`.
