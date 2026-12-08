# Installation

To work with ASTRA analyses, install astra-tools.
It provides the `astra` command, which validates an analysis, shows it in each universe and checks its results against their records.

**Requirements**

- Python 3.11 or later
- git

With [uv](https://docs.astral.sh/uv/), which installs `astra` in its own environment, separate from your projects:

```bash
uv tool install astra-tools
```

With pip:

```bash
pip install astra-tools
```

To run a particular version once without installing it, use `uvx`:

```bash
uvx astra-tools@<version> validate
```

`astra --version` shows the installed version, and `astra --help` lists the commands.

astra-tools also provides `astra.api`, the Python library a runner uses to read an analysis and write records.

## astra-spec

astra-tools reads the specification's schema and rules from astra-spec, a package that installing astra-tools brings with it.
astra-spec can also be installed on its own.
It contains the schema files, under `astra.schema`: the LinkML sources, the JSON Schemas, the JSON-LD context and `rules.json`.
It also contains Python classes generated from the schema, under `astra.datamodel`, so code can work with an `astra.yaml` or a record as typed objects.
It needs Python 3.10 or later.

```bash
pip install astra-spec
```

The two packages share the `astra` Python namespace, so `astra.schema` and `astra.api` can be imported side by side.

## Supported ASTRA versions

astra-tools reads ASTRA 0.1 files, whose `spec_version` is `0.1.x`.
Files written for ASTRA 0.0.x use `version:` instead, and fail the schema checks with `MISSING_FIELD` for `spec_version`, `UNKNOWN_FIELD` for `version`, and others.
To read those files, use the 0.2 series of astra-tools, with the 0.0.x schema it reads:

```bash
uv tool install 'astra-tools<0.3' --with 'astra-spec<0.1'
```

With pip:

```bash
pip install 'astra-tools<0.3' 'astra-spec<0.1'
```

## Next steps

- [Getting started](getting-started.md) walks through building a first analysis.
- The [CLI reference](tools/cli.md) describes every command.
- The [Python API](tools/api.md) of astra-tools describes what a runner can build on.
- To work on astra-tools itself, see its [README](https://github.com/astra-project/astra-tools#readme).
