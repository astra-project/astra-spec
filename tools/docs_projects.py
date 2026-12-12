"""Mount the documentation of the other ASTRA projects in this site.

Each project keeps its reference beside the code it describes, in its own `docs/` folder. Under
`[project.extra.projects]`, `zensical.toml` pins each repository to a tag or a full commit ID. Its
`docs/` becomes `docs/<name>/` here, so its pages are part of the navigation, search and link checks.

`just docs` runs this before it builds (`_docs-prep`). Each revision is fetched once into `tmp/docs-projects/`.
Use a commit ID to preview changes across projects before they have release tags. Branch names are never followed.

`<name>=<checkout>` as an argument mounts the `docs/` of a local checkout instead, to see pages that no tag holds yet:
`just docs_local=tools=../astra-tools docs-serve`. The checkout's `docs/` is copied when the command starts, and
`docs-serve` watches the copy: an edit made in the checkout shows once the command is run again.

A mounted page that the nav leaves out would be built and reached from nowhere, so it is an error: when a project adds
a page, the commit that moves `ref` adds it to the nav.
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10, where Zensical brings tomli
    import tomli as tomllib

CONFIG = Path("zensical.toml")
DOCS = Path("docs")
"""The site's pages, where each project is mounted, relative to the repository's working tree."""

FETCHED = Path("tmp/docs-projects")
"""Where each fetched revision is kept, in a folder `<name>@<ref>`."""


def fetch(name: str, repo: str, ref: str) -> Path:
    """A checkout of `repo` at `ref`, fetched unless an earlier run did."""
    checkout = FETCHED / f"{name}@{ref}"
    if not checkout.exists():
        part = checkout.with_name(checkout.name + ".part")
        shutil.rmtree(part, ignore_errors=True)
        try:
            subprocess.run(["git", "init", "--quiet", part], check=True)
            source = ref if re.fullmatch(r"[0-9a-f]{40}", ref) else f"refs/tags/{ref}"
            for arguments in (
                ["fetch", "--quiet", "--depth", "1", repo, source],
                ["checkout", "--quiet", "FETCH_HEAD"],
            ):
                subprocess.run(["git", *arguments], cwd=part, check=True)
        except subprocess.CalledProcessError:
            shutil.rmtree(part, ignore_errors=True)
            sys.exit(f"Error: can't fetch {ref} of {repo}")
        part.rename(checkout)
    return checkout


def mount(name: str, checkout: Path) -> list[str]:
    """Make the `docs/` of `checkout` the folder `docs/<name>/`, and give its pages as the nav names them."""
    target = DOCS / name
    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(checkout / "docs", target)
    return sorted(page.relative_to(DOCS).as_posix() for page in target.rglob("*.md"))


def listed(nav: Any) -> set[str]:
    """Every page that `nav` names: zensical.toml's nav, or a part of it."""
    if isinstance(nav, str):
        return {nav}
    return set().union(*map(listed, nav.values() if isinstance(nav, dict) else nav))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "local",
        nargs="*",
        metavar="NAME=CHECKOUT",
        help="mount the docs/ of a local checkout, in place of the pinned revision",
    )
    arguments = parser.parse_args().local
    if malformed := [item for item in arguments if "=" not in item]:
        parser.error(f"expected NAME=CHECKOUT, not {', '.join(malformed)}")
    local = dict(item.split("=", 1) for item in arguments)

    project = tomllib.loads(CONFIG.read_text(encoding="utf-8"))["project"]
    projects = project["extra"]["projects"]
    if unknown := sorted(local.keys() - projects.keys()):
        parser.error(f"{CONFIG} names no project {', '.join(unknown)}")

    in_nav = listed(project["nav"])
    left_out = []
    for name, source in projects.items():
        checkout = (
            Path(local[name])
            if name in local
            else fetch(name, source["repo"], source["ref"])
        )
        left_out += [page for page in mount(name, checkout) if page not in in_nav]
        print(
            f"docs/{name}/: {local.get(name) or source['repo'] + ' at ' + source['ref']}",
            file=sys.stderr,
        )

    for page in left_out:
        print(f"Error: {CONFIG}'s nav leaves out {page}", file=sys.stderr)
    return 1 if left_out else 0


if __name__ == "__main__":
    sys.exit(main())
