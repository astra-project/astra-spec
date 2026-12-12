# About ASTRA

## A shared scientific record

A paper explains a scientific argument. The code shows how the authors computed a result.
To assess a claim, a reader needs to know which results support it, what choices shaped those results and why the authors made them.

ASTRA gives that information a common format. A researcher can review a choice made by an AI agent, a collaborator can test an alternative, and another group can [build on a specific version of the result](going-further.md#analyses-at-a-commit).
Each can use different software while referring to the same analysis.

François Lanusse and Liam Parker describe the motivation in [*Science that Compounds*](https://doi.org/10.5281/zenodo.20181269).

## Who builds it

[Lightcone Research](https://github.com/LightconeResearch) develops ASTRA with the
[community](community.md). The [governance model](governance.md) describes who
makes decisions. Significant changes go through the public [RFC process](rfc-process.md).

## License

- **Schema** — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Code** — [BSD 3-Clause](https://github.com/astra-project/astra-spec/blob/main/LICENSE)

## Citing

If you use ASTRA in your work, please cite the GitHub repository — the easiest way is the **"Cite this repository"** button on the [`astra-spec` GitHub page](https://github.com/astra-project/astra-spec), which produces APA and BibTeX entries from the [`CITATION.cff`](https://github.com/astra-project/astra-spec/blob/main/CITATION.cff) at the repo root. Include the schema version you targeted (it is recorded in the `$comment` of each generated JSON Schema and of `rules.json`).

The canonical namespace for ASTRA is `https://w3id.org/astra/`.

## Credits

The repository scaffolding is based on [`linkml-project-copier`](https://github.com/dalito/linkml-project-copier).
