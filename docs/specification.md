# The ASTRA specification

ASTRA records a research **analysis**, a git repository with an `astra.yaml`
at its top, so that every choice in it is explicit and every result can be
checked against how it was made. Its working tree can also hold
sub-analyses, each in its own folder with its own `astra.yaml`. Analyses
communicate natively, sharing inputs, outputs and decisions by address. A
**validator** checks the files against git, a **runner** builds the results
from committed files and writes a **record** of how each was made, and a
**checker** later compares each record with the analysis as it then is.

## Elements

An `astra.yaml` (YAML 1.2) gives its `spec_version` (`"0.1.0"`) and maps of
**elements**, each keyed by its **id**. An id is a nonempty, case-sensitive
string matching `^[A-Za-z0-9_][A-Za-z0-9_-]*$` (ECMA-262). ASCII letters,
digits, underscores and hyphens can all appear literally in the URL path
of an HTML link. An id can't start with a hyphen, which YAML or a command
could read as syntax. The same grammar applies to folder names in addresses, aliases,
options and universe ids. We recommend snake_case for uniformity. An output
with id `chi2` can have the label `χ²`. Quote names such as `"42"` or
`"true"` in YAML to keep them strings. [RFC 3986 §2.3](https://www.rfc-editor.org/rfc/rfc3986#section-2.3)

Names **collide** when they are equal after treating ASCII `A`–`Z` as
`a`–`z`. Keys must be unique under this comparison within every map,
including a decision's options. An analysis's inputs and outputs also share
one namespace. References always use the exact spelling of each component.

The examples below are parts of `analysis/astra.yaml` at the repository
root, and their paths are relative.

- A **sub-analysis** groups part of the work in a folder of the same Git
  repository. It has its own `astra.yaml` for its inputs, decisions, outputs,
  and evidence, and can itself declare other analyses. Only the repository
  root defines or imports universes. For example, `analysis/stage/astra.yaml`
  can define the options for a decision made in `stage`, and a universe in
  `analysis/astra.yaml` selects one of them.

  Analysis folders form nested **namespaces**, like packages in Python.
  Suppose `stages/cleaning/astra.yaml` declares an output called `catalog`.
  Its **address** is `catalog` in that file and `stages.cleaning.catalog`
  at the root. The ordinary `stages/` folder contributes its name even
  without an `astra.yaml` of its own. Each folder on that path must have
  a valid id, even when the stage is used only through an alias. A
  checkout named `Survey.2026/` or a data-only directory named `Raw Data/`
  contributes no component to that address.

  The optional `analyses` map gives an analysis a local alias, much like
  `import stages.cleaning as clean` in Python.

  ```yaml
  # analysis/astra.yaml
  analyses:
    clean: {path: stages/cleaning}
  ```

  During validation, aliases resolve to canonical addresses from the
  repository root. Here `clean.catalog` resolves to `stages.cleaning.catalog`.
  Sibling folders on paths to analyses in the stack must have distinct names
  ignoring ASCII case, including ordinary grouping folders. If an alias
  collides with a child folder that holds or leads to an analysis, both names
  must resolve to the same physical folder in the same working tree or
  snapshot. For example, beside `Fit/astra.yaml`, the alias `fit: {path: Fit}`
  permits both spellings. Without the alias, only `Fit` resolves.

  A `path` is relative to the folder of the declaring file. It can also
  name a sibling or parent in the same repository. For example,
  `parent: {path: ..}` in `stage/astra.yaml` lets the stage read
  `parent.decision1` from the root.

  The same map can declare a version fixed by Git.

  ```yaml
  # Further declarations in analysis/astra.yaml
  analyses:
    previous: {path: ., commit: <commit id>}
    module_before: {path: module, commit: <commit id>}
    upstream: {url: <url of a git repository>, commit: <commit id>}
  ```

  - `previous` reads this folder as it was at a particular commit of its
    repository. A `commit` is optional with a `path`.
  - `module` is a **Git submodule** at `analysis/module/`. It has its own
    repository, root `astra.yaml`, and possibly universes of its own.
    The entry in the containing repository's tree that records the
    submodule's commit is called a **gitlink**.
    The implicit name `module` follows the gitlink in the containing
    repository's `HEAD` when validating a working tree.
  - `module_before` shows the optional `commit` on the same path. It
    follows the gitlink in the specified commit of the **containing
    repository**. For example, the parent commit used for a publication
    selects the submodule revision used in that publication. Both forms work
    when the submodule checkout is absent or at a different revision.
  - `upstream` reads the root of a repository at its Git URL. A `url`
    requires the full commit ID **of that repository**. This form can
    also name a particular submodule revision directly.

  A folder lookup or a declaration's `path` can cross into another
  repository only at a committed gitlink. Crossing a gitlink or an explicit
  `commit` reads an **analysis from a commit**. Resolve subsequent folders
  and aliases in that snapshot. Its contents are read-only to the consumer.
  To reference the containing repository from a
  submodule, declare the containing repository's Git URL and a full commit
  ID. For example, `parent: {url: file:///srv/analysis.git, commit: <commit id>}`
  lets the submodule read `parent.input1` at that commit. A hosted Git URL
  works the same way when the submodule is checked out on its own.

- An **input** is one file, tracked in git with its analysis, at a `path`
  from the analysis's folder; a **stand-in**, such as a large-file pointer,
  may take its place where a tool recognises it.

  ```yaml
  inputs:
    input1: {path: data/input1.csv}
  ```

  The `path` stays inside the analysis's folder, outside `results/`,
  `.astra/` and any folder contained within the analysis's folder with its
  own `astra.yaml`. The two reserved directory names include all ASCII case
  variants, so `Results/` directly below an analysis is reserved too.
  Another analysis's input is read by address in an output
  (`stage.input2`); other data, such as a download, comes in as an output
  whose recipe gets it.

- A **decision** lists the **options** of a scientific choice. An option may
  be **excluded** with a reason, cite prior `insights`, and carry
  **constraints**: options it `requires` or is `incompatible_with`, by
  **option reference**, a decision's address then an option's id
  (`decision1.b`, `stage.decision2.b`).

  ```yaml
  decisions:
    decision1:
      rationale: Both are reasonable, and they may give different results.
      options:
        a:
          insights: [insight2]
        b:
          requires: [stage.decision2.b]
        c:
          excluded: It needs data this analysis doesn't have.
  ```

  - `insight2` supports option `a`
  - `b` requires `stage`'s `decision2` to be `b`
  - `c` is excluded and never selected

- An **output**, unless it is a switch (below), has a `type`, a `format`
  (its file extension), the `decisions` it is made with, what it reads
  (`inputs`, ordered), and a **recipe**. Its POSIX shell `command` runs in
  the folder containing the `astra.yaml` that declares the output. The
  **placeholders** `{inputs}`, `{inputs.<entry>}` and `{output}` give paths
  usable from that folder. `{decisions.<entry>}` gives the selected option.
  Substitution is verbatim. The command supplies any shell quoting its
  paths need. The one file the command writes is its **result**.

  ```yaml
  outputs:
    output1:
      type: metric
      format: json
      inputs: [input1, stage.output3, upstream.output4]
      decisions: [decision1, stage.decision2]
      recipe:
        command: python src/output1.py {inputs} {decisions.decision1} {decisions.stage.decision2} {output}
  ```

  Another analysis's elements are read by address in an output's `inputs`,
  `decisions`, `switch` and `cases`, a constraint or evidence, just as if
  they were the analysis's own: `output1` reads `stage`'s `output3` and is
  made with `stage`'s `decision2`, whatever option is selected where it is
  built.

- A **switch** is an output with a `switch`, a decision's address, and
  `cases`, from options of that decision to references; it has no `type`,
  `format`, `inputs`, `decisions` or recipe, and no result or record of its
  own. In each universe it **takes** the case of the option
  its decision selects there, and reading it reads what that case names.

  ```yaml
  outputs:
    switch1:
      switch: decision1
      cases:
        b: stage.output3
    output6:
      type: figure
      format: png
      inputs: [switch1]
      decisions: [decision3]
      recipe:
        command: python src/output6.py {inputs.switch1} {decisions.decision3} {output}
  decisions:
    decision3:
      options: {a: {}, b: {}}
  ```

  - where `decision1` selects `b`, `switch1` takes `stage.output3`, and
    `{inputs.switch1}` is the path of its result there
  - where `decision1` selects `a`, the switch has no matching case.
    Both `switch1` and `output6`, which reads it without a pin, are
    undefined in that universe
  - a case names an input, an output or a switch, of the analysis or by
    address; options may share a case; and a case may name an excluded
    option, such as `decision1`'s `c`, and is then never taken
  - a case that names a switch nests the two; by convention, the switch on
    the decision that decides whether the other matters is the outer one

- A **universe** selects options for decisions in its repository. The
  root can select a decision in any local sub-analysis by address.
  With `derived_from`, the universe inherits the base universe's selections
  and replaces the ones it sets. The resulting map is its **effective
  selection**. Every locally defined universe must select one option for
  every decision listed by any recipe output or named by any switch in
  the local analysis tree. This includes independent sub-analyses, all
  switch alternatives and outputs referenced only through a universe pin.
  Resolve decision aliases before checking coverage. A missing choice
  breaks `MISSING_DECISION` in the root manifest.

  Count each repository and revision separately. A consumer reads a pinned
  result with the choices made by its producer. A decision that no local
  output or switch uses may be left unset, subject to option constraints.

  Each selected option must satisfy its `requires` and `incompatible_with`
  constraints against that effective selection. An unset decision selects
  no option. Check each universe independently, including inherited choices.

  ```yaml
  universes:
    u1:
      decisions:
        decision1: b
        decision3: a
        stage.decision2: b
    u2:
      derived_from: u1
      decisions: {decision1: a}
  ```

  - `u1` selects `b` for the decision in `stage/astra.yaml`
  - `u2` changes `decision1` from `u1`'s `b` to `a`, and keeps
    `stage.decision2` as `b` and `decision3` as `a`. The inherited
    selection for `decision3` satisfies completeness even though `output6`
    is undefined there

- An entry of an output's `inputs`, or a switch's case, is a **reference**:
  an address that may end in a **pin**, `#` and a universe's id, fixing the
  universe it reads. `#u` names, in order:
  1. the `universes` entry `u` at the repository root of the file using the pin;
  2. else the universe `u` at the root of the repository and revision that
     supply the referenced element;
  3. else nothing, which breaks `UNKNOWN_PIN_UNIVERSE`.

  ```yaml
  outputs:
    output2:
      type: table
      format: csv
      inputs: [output1#u1, output1#u2, upstream.output12#v1]
      recipe:
        command: python src/output2.py {inputs} {output}
  ```

  - `output2` reads `output1` as built in `u1` and in `u2`
  - `analysis` has no `v1`, so `upstream.output12#v1` reads `upstream`'s
    own result in its `v1`
  - a pinned switch reads as it is in its pin's universe: `switch1#u1`
    reads `stage.output3` as built in `u1`

- An output other than a switch is **built per universe** if it lists
  `decisions`, or reads without a pin a switch or an output built per
  universe. Each universe where it is defined names a separate result.
  Otherwise it is **built once**, with a single result address:

  ```yaml
  outputs:
    output1:
      decisions: [decision1, stage.decision2]
      ...
    output2:
      inputs: [output1#u1, output1#u2]
      ...
  ```
  - `output1` is built per universe because it lists decisions
  - `output2` is built once because it only reads `output1` pinned to specific universes
  - `output6` is built per universe because it lists `decision3`; reading
    `switch1` without a pin would be reason enough

  Were it also to have:

  ```yaml
  outputs:
    output7:
      inputs: [output1]
      ...
  ```
  - `output7` is built per universe because it reads `output1`, which is
    built per universe, without a pin

- The repository root can select decisions for outputs and switches at
  any depth. Suppose `stage/inner/astra.yaml` declares
  `output8`, which uses `decision4`. The root can select that decision
  by its folder address and read the output through an alias, or vice versa.

  ```yaml
  analyses:
    inner: {path: stage/inner}
  universes:
    u1:
      decisions:
        ...
        stage.inner.decision4: a
    u2:
      derived_from: u1
      decisions: {inner.decision4: b}
  ```

  Here `u2` overrides the same decision that `u1` sets. Giving both
  keys in one universe's own `decisions` breaks `DUPLICATE_ELEMENT`,
  even if the options agree. Reading `inner.output8` or
  `stage.inner.output8` in `u1` uses option `a` and the same result in
  `stage/inner/results/u1/`. A runner can build this output directly even
  if no root output or finding refers to it.

  - **A shared decision.** In `tools/astra.yaml`, a `parent: {path: ..}`
    alias lets a recipe use `parent.decision1`. The root selects
    `decision1` once. An output of `tools` that only reads a tracked input
    is built once. One that uses `parent.decision1` varies with the root's
    selection. Every local universe must therefore select `decision1`,
    including a universe in which only the built-once output is requested.
  - **A switch between analyses.** A switch on `decision1` with
    `cases: {a: fast.fit, b: slow.fit}` can choose between two folders.
    If each fit uses its own `decision5`, every local universe selects
    both `fast.decision5` and `slow.decision5`. The switch resolves to
    one fit, and either fit can also be addressed directly.
  - **A fixed revision.** A universe key that crosses an explicit commit
    or a gitlink breaks `KEY_THROUGH_COMMIT`. The producing repository
    selects its own decisions at that revision. A consumer can read its
    tracked inputs, built-once results such as `upstream.output4`, or
    results pinned to its universes such as `upstream.output12#v1`.
    The producer's effective selection at the pinned revision must define
    the referenced output in `v1`.

- `previous` has a `u1` too, but `#u1` in `analysis/astra.yaml` still
  names `analysis`'s. To read `previous`'s own `u1` it must be **imported**
  under another id and pinned to that. An import gives the producing
  universe a local name. Its `analysis` field addresses the repository
  root that defines the universe, for example `vendor.upstream` for a
  submodule at `vendor/upstream/`.

  ```yaml
  universes:
    previous_u1: {analysis: previous, universe: u1}
  outputs:
    output5:
      type: table
      format: csv
      inputs:
        - output1#u1
        - previous.output1#previous_u1
      recipe:
        command: python src/output5.py {inputs} {output}
  ```

  The first input reads the current analysis's `output1` in its own
  `u1`. The second reads `output1` in the earlier analysis's `u1` at
  `previous`'s commit. Its record there still says `output1#u1`.
  `previous_u1` is the name the current file uses to refer to that universe.

- An **insight** is a `claim` whose `evidence` cites a `doi` or an output
  (`artifact`): `prior_insights` are what the analysis builds on, `findings`
  what it concludes. An `artifact` is a reference, like an output's `inputs`
  entry: it may be pinned, by address it reads another analysis's output,
  and it may name a switch each of whose cases names an output other than
  a switch, or a switch like it.

  ```yaml
  prior_insights:
    insight2:
      claim: An earlier study found that decision1 changes the result.
      evidence:
        - doi: 10.5555/12345678
          location: {value: page=6}
  findings:
    insight1:
      claim: The two universes give different results.
      evidence:
        - artifact: output2
  ```

## Results

- A **result** is the file a recipe produces for an output. An output
  built once has one result address. An output built per universe has a
  distinct result address in each universe where the output is **defined**.
  A validator can determine this from the declarations before the recipe runs.

  A recipe output is defined when its universe selects every decision it
  lists and each input resolves to a declared input or a defined output.
  A switch is defined when its decision has a selection, that option has
  a case, and the case resolves to a declared input or a defined output.
  Only the selected case contributes dependencies. Follow unpinned
  references in the same universe and pinned references in the named
  universe. A built-once output needs no universe of its own. Decisions,
  switches and per-universe outputs take their universe from their
  producing repository and revision.

- A runner may choose any defined local output, including a sub-analysis
  output with no consumer. For example, if `stage.plot` uses `palette`,
  `baseline` must select or inherit `stage.palette` even if nobody
  requests the plot. A runner can then produce `stage.plot#baseline`
  directly if its inputs resolve.

- An explicit universe pin asserts that the referenced output is defined
  there. Validate that assertion wherever the pin is declared in the stack,
  including recipe inputs, switch cases and evidence. An undefined target
  in a valid producer universe breaks `PIN_NOT_BUILT` at the reference.
  An incomplete producer universe breaks `MISSING_DECISION` at its root.
  A pin on an input or a built-once output still resolves the universe
  name but needs no selections from it.

- An unpinned artifact citation to a per-universe output or switch asserts
  that it is defined in every locally defined universe of the citing
  repository at that revision. If a selected option has no matching case, or the
  repository defines no local universes, the citation breaks
  `UNDEFINED_ARTIFACT`. An unpinned citation to a built-once output is
  evaluated once. Validating a citation requires only the declarations.
  Checking its evidence also requires the result's provenance.

- Each result belongs to the analysis that declares the output. For example,
  `stage.output3` is defined in `analysis/stage/astra.yaml`.

  ```yaml
  # analysis/stage/astra.yaml
  spec_version: "0.1.0"
  inputs:
    input2: {path: data/input2.csv}
  decisions:
    decision2:
      options: {a: {}, b: {}}
  outputs:
    output3:
      type: data
      format: csv
      inputs: [input2]
      decisions: [decision2]
      recipe:
        command: python src/output3.py {inputs.input2} {decisions.decision2} {output}
  ```

  In `u1` this command can be run as
  `python src/output3.py data/input2.csv b results/u1/output3.csv` from
  `analysis/stage/`. The diagram shows the dependencies of `output2` and `output6`.

  ```text
  ┌─ u1 · analysis's own ────────────────────────────────┐
  │  input1 ────────────────────────┐                    │
  │  stage.output3 (decision2 = b) ─┼─► output1          │── #u1 ──┐
  │  upstream.output4 ──────────────┘   (decision1 = b)  │         │
  │  stage.output3 ─► switch1 (b) ────► output6          │         │
  │                                     (decision3 = a)  │         │
  └──────────────────────────────────────────────────────┘         │
  ┌─ u2 · analysis's own ────────────────────────────────┐         │
  │  input1 ────────────────────────┐                    │         ▼
  │  stage.output3 (decision2 = b) ─┼─► output1          │── #u2 ──► output2 ◄── insight1
  │  upstream.output4 ──────────────┘   (decision1 = a)  │         ▲
  └──────────────────────────────────────────────────────┘         │
  ┌─ v1 · upstream's own ────────────────────────────────┐         │
  │  output12, read at its commit                        │── #v1 ──┘
  └──────────────────────────────────────────────────────┘
  ```

  In `u2`, `output1` is defined and `output6` is undefined because
  `switch1` has no case for `a`.

- A **runner** executes a local recipe from a commit's checkout, clean
  apart from records and recorded results. It writes the result's
  bytes and a **record** of how it was made. A **result from a commit** is
  one reached through an explicit commit or a gitlink, including through
  further folders, aliases or a switch. The runner reads its record and any
  required bytes (or their stand-in) at the producing repository's fixed
  revision. In the diagram, it builds `stage.output3` locally in two
  universes. From `upstream`'s commit it reads `output4`, which was
  built once, and `output12`, which was built in `upstream`'s `v1`.
  A switch in `upstream` is resolved from the files at that revision too.

  To change a result supplied by a submodule, run the analysis in the
  submodule repository and commit the result and record there. The parent
  can then commit the updated gitlink. An analysis declared by URL can
  likewise be updated by changing its explicit `commit`.

- A **record** holds what its commit can't give: the result's address,
  content hash and size and, under `generated_by`, the commit it was made
  from, the hash and size of each input by its entry, the environment it ran
  in and the runner. The record of `output1` in `u1`:

  ```json
  {
    "spec_version": "0.1.0",
    "address": "output1#u1",
    "content_hash": "sha256:<hash>",
    "size": <size>,
    "generated_by": {
      "commit": "<commit id>",
      "inputs": [
        {"entry": "input1", "content_hash": "sha256:<hash>", "size": <size>},
        {"entry": "stage.output3", "content_hash": "sha256:<hash>", "size": <size>},
        {"entry": "upstream.output4", "content_hash": "sha256:<hash>", "size": <size>}
      ],
      "environment": {"iri": "urn:example:environment1"},
      "runner": {"id": "example-runner", "version": "1.0.0"}
    }
  }
  ```

- A **checker** later compares each record with the analysis as it then is,
  and gives each result being checked a record status:
  - **missing** if there is no record, or one that doesn't parse or meet its
    schema, names another address, or doesn't list exactly the inputs its
    output had at the record's commit;
  - else **stale** if anything it is **made from** has changed since the
    record's commit;
  - else **unchanged**.

- A result is **made from** its output's command, inputs in order, decisions
  and format; the options those decisions select in its universe; for each
  switch it reads through, the decision it switches on, the option selected
  for it where it is read and the case it takes; its inputs' content, never
  a stand-in's; and the results it reads. Code (fixed by the commit) and the
  environment (installed software, container) are recorded, not compared:
  an edited script shows only once a rerun makes other bytes. A result made
  from a stale or missing one is stale until that one is rebuilt with the
  hash it recorded. A record otherwise in order leaves its result stale if
  its commit can't be read (squashed or rebased away) or its output is gone
  at that commit, where `MISSING_RECORD_INPUTS` isn't judged, or if an input
  is behind a stand-in that gives no hash. In the example:

  | Edit | Effect |
  |---|---|
  | `analysis/stage/data/input2.csv` changes | The six results built are stale; `upstream`'s stay unchanged |
  | `u2` selects `a` for `stage.decision2` | `stage.output3` and `output1` in `u2` are stale, and so is `output2`, which reads `output1#u2` |
  | `switch1`'s case for `b` becomes `upstream.output4` | `output6` in `u1` is stale |
  | `insight1`'s claim is reworded | Every result stays unchanged |
  | `analysis/src/output1.py` is edited | Every result stays unchanged; once `output1` is rebuilt with other bytes, `output2` is stale |

- A result's bytes are **present** if its default place (below) holds the
  recorded ones, or a stand-in through which they are read there, else
  **absent**. A stand-in may take their place as it may an input's: where
  it stands for the recorded bytes and they aren't there, they are absent
  and `ABSENT_RESULT` isn't broken. One that gives no hash is taken to
  stand for them. The record of a result from a commit, at
  the declared commit B, names an earlier commit A; the result is unchanged
  if nothing compared changed between A and B and the results it was made
  from are unchanged, and gets a bytes status, from what B holds, only if a
  recipe reads it.

- **Evidence** citing one result takes that result's status. An unpinned
  citation covering several universes takes the worst status among the
  cited results, following the selected case for each switch. A defined
  result with no record has status `missing`. The same check applies to
  evidence in a sub-analysis.

- A result has one **place** for its record and one **default place** for
  its bytes, both relative to the folder containing the output's
  `astra.yaml`. For an output built once, the record names the local
  output id in its `address`. Its paths are `.astra/records/{id}.json`
  and `results/{id}.{format}`. For an output built in universe `u`, the
  record names `id#u`, and the paths are `.astra/records/{u}/{id}.json`
  and `results/{u}/{id}.{format}`. Here `u` is the universe's id in the
  producing repository. Both paths and the record preserve the spelling
  of the output and universe ids. For example, a report at the repository
  root can link to the published bytes of `data-stages.2MASS.chi2#DR-2`
  with `href="data-stages/2MASS/results/DR-2/chi2.txt"` for a `txt`
  output. The pin supplies the universe directory in the URL path.

  The build in the diagram leaves these files, shown relative to `analysis/`.

  | Address from the root | Record | Bytes or stand-in |
  |---|---|---|
  | `output2` | `.astra/records/output2.json` | `results/output2.csv` |
  | `output1#u1` | `.astra/records/u1/output1.json` | `results/u1/output1.json` |
  | `output6#u1` | `.astra/records/u1/output6.json` | `results/u1/output6.png` |
  | `stage.output3#u1` | `stage/.astra/records/u1/output3.json` | `stage/results/u1/output3.csv` |
  | `output1#u2` | `.astra/records/u2/output1.json` | `results/u2/output1.json` |
  | `stage.output3#u2` | `stage/.astra/records/u2/output3.json` | `stage/results/u2/output3.csv` |

  In `u1`, `output1` reads `stage.output3` directly and `output6` reads
  it through `switch1`. Both read the same CSV. Its record says
  `output3#u1`. A checker consults `stage/astra.yaml` for `output3` and
  the root `astra.yaml` for `u1`, both at `generated_by.commit`.

  For a per-universe sub-analysis result read at a pinned commit, the
  record in the output's folder takes precedence. If it is absent, use the
  record and byte locations the producer used at that revision.

## Rules

Each rule has a code, a level (MUST or SHOULD, as in BCP 14) and a layer, set
by what its tool sees: one file (parse, schema), the stack's files and git
(validator), also records and results (check), or its own runs (runner).
The **stack** starts with the repository root and the file being validated.
Include the targets of explicit declarations and folders traversed by addresses,
including in switch cases and constraints. Include the `astra.yaml` files
along each target's physical path from its repository root and follow their
declarations and addresses in turn. Check each file once per working tree or
snapshot. Implicit folder names refer to real directories or committed
gitlinks. An element's address resolves only if a regular `astra.yaml` in
the target folder declares it.

Check manifest contents and the names on their repository-relative paths
only for analyses in the stack. Compare reached sibling folders within
each physical parent in the same working tree or snapshot. Match the exact
spelling of the working-tree entry or, at a commit, the Git tree entry,
even on a case-insensitive checkout. At a gitlink, check its mount path in
the containing repository and continue in the recorded submodule tree.

A validator can look for a regular `astra.yaml` along an input path to
identify the input's owning analysis. For an alias, it can examine each
child folder whose name collides with the alias and follow the usual
traversal rules to see whether that folder holds or leads to an analysis.
These presence checks alone do not add a manifest to the stack.

For each repository and revision that defines a local universe, also
include every manifest in its **local analysis tree**. This comprises the
root and every regular `astra.yaml` below it reachable through real
directories whose names match the id grammar. Include grouping folders in
the path and stages with no incoming address or declaration. Skip an
analysis's reserved directories and stop at repository boundaries,
including gitlinks. Apply the same discovery rule inside each referenced
snapshot at its resolved revision. This enumeration establishes the set of
decisions that every local universe must cover.

In the first four layers a broken MUST is an error and a broken SHOULD a warning;
a runner that breaks a MUST doesn't conform. A file is **valid** if it breaks
no parse or schema rule, read by the schema of its `spec_version`'s minor
version (`0.1` for `0.1.2`); an analysis is valid if no analysis of its stack
breaks a MUST of the first three layers. A broken check rule gives the status
after the arrow. Rows that share a code are cases of one rule.

| Code | Level | Rule |
|---|---|---|
| **parse** | | |
| `INVALID_SYNTAX` | MUST | An `astra.yaml` is a YAML 1.2 document holding a map |
| `INVALID_SYNTAX` | MUST | A record is UTF-8 JSON text, no object repeating a name |
| **schema** | | |
| `MISSING_FIELD` | MUST | `astra.yaml` has `spec_version`; an output other than a switch, `type`, `format` and `recipe.command` |
| `MISSING_FIELD` | MUST | An input has `path`; a decision, `options`; an insight, `claim`, `evidence`; `quote`, `exact`; `location`, `value` |
| `MISSING_FIELD` | MUST | A record has every field but `started`, `finished` and `inputs` |
| `UNKNOWN_FIELD` | MUST | Every field is one the schema defines |
| `WRONG_TYPE` | MUST | Every value has its field's JSON type, never null (leave an optional field out) |
| `EMPTY_COLLECTION` | MUST | `options`, `cases`, `evidence` and every list of strings in `astra.yaml` are non-empty |
| `DUPLICATE_ENTRY` | MUST | No list of strings holds one entry twice |
| `INVALID_VALUE` | MUST | `type` is `metric`, `figure`, `table`, `data` or `report`; `format` matches `^[a-z0-9][a-z0-9_.-]*$` |
| `INVALID_VALUE` | MUST | Every `spec_version`, hash, IRI, time, `doi`, `url` and location `value` has its form |
| `INVALID_VALUE` | MUST | `size` ≥ 0, evidence `version` ≥ 1, `resources.cpus` ≥ 0, `resources.gpus` ≥ 1 |
| `INVALID_ID` | MUST | Map keys and id-typed values match the id grammar except that a universe's `decisions` keys are decision addresses |
| `INVALID_REFERENCE` | MUST | Every address, reference and option reference, bar universe keys, matches its grammar |
| `INVALID_PATH` | MUST | Every input's and declaration's `path` is non-empty and doesn't start with `/` |
| `INVALID_IMPORT` | MUST | A `universes` entry with `analysis` or `universe` has both, and no `decisions` or `derived_from` |
| `INVALID_SWITCH` | MUST | An `outputs` entry with `switch` or `cases` has both, and no `type`, `format`, `inputs`, `decisions` or `recipe` |
| `INVALID_EVIDENCE_SOURCE` | MUST | Evidence has exactly one of `doi` and `artifact`, and `version` only with `doi` |
| `INVALID_DECLARATION_SOURCE` | MUST | A declaration has exactly one of `path` and `url` |
| `URL_WITHOUT_COMMIT` | MUST | A declaration with a `url` has a `commit` |
| `INVALID_COMMIT` | MUST | Every `commit` is a full commit id: 40 or 64 lowercase hex digits |
| **validator** | | |
| `NOT_IN_REPOSITORY` | MUST | The file being validated is in a git repository's working tree |
| `MISSING_TOP_ANALYSIS` | MUST | The top of each analysis's repository holds an `astra.yaml` file (no symlink or folder) |
| `INVALID_ANALYSIS_FOLDER` | MUST | Each directory in the repository-relative path to an analysis of the stack, including grouping folders and the mount point of a submodule used as an analysis, has a name matching the id grammar |
| `MISSING_INPUT_FILE` | MUST | An input's `path` names a file (no symlink, folder or gitlink) or a stand-in |
| `INPUT_NOT_TRACKED` | MUST | An input's file or stand-in is tracked in its analysis's repository |
| `INPUT_IN_ANOTHER_ANALYSIS` | MUST | An input's file is in its analysis's folder, in no **nested analysis** (a folder below with an `astra.yaml`) |
| `RESERVED_PATH` | MUST | Input paths, analysis paths and address lookups stay outside each analysis's reserved `results/` and `.astra/` directories, including every ASCII case variant of those directory names |
| `MISSING_DECLARED_ANALYSIS` | MUST | A declared folder holds a regular `astra.yaml` file, reached through no symlink, in its working tree or at its resolved commit |
| `DECLARATION_OUTSIDE_REPOSITORY` | MUST | Folder names and declaration `path` values stay within their repository except where a committed gitlink leads into a submodule at its recorded revision |
| `COMMIT_NOT_FOUND` | MUST | In a file not read from a remote, a `path` and `commit` name a commit of the file's repository |
| `DECLARED_ANALYSIS_INVALID` | MUST | An analysis from a commit, including one selected by a gitlink, is valid in its stack there |
| `UNRESOLVED_ADDRESS` | MUST | An address in `inputs` or `cases` names an input or output; in `artifact`, an output other than a switch, or a switch each of whose cases names one of these |
| `UNRESOLVED_ADDRESS` | MUST | In `decisions`, `switch`, universe keys and option references, a decision; in an import, another analysis's universe |
| `AMBIGUOUS_ID` | MUST | Keys in one map, and ids across an analysis's inputs and outputs, are unique ignoring ASCII case |
| `AMBIGUOUS_ID` | MUST | Distinct sibling directories on paths to analyses in the stack have distinct names ignoring ASCII case within the same working tree or snapshot |
| `AMBIGUOUS_ID` | MUST | An alias and an addressable child folder whose names match ignoring ASCII case resolve to the same physical folder in the same working tree or snapshot |
| `UNKNOWN_OPTION` | MUST | Each option an option reference, selection or key of `cases` names is one of its decision's |
| `INVALID_INSIGHT_REF` | MUST | An option's `insights` name prior insights of its analysis |
| `OUTPUT_CYCLE` | MUST | No output reads itself through `inputs` and `cases`, directly or not, pinned or not |
| `UNDECLARED_TEMPLATE_REF` | MUST | Every brace of a `command`, read from the left, is in `{{`, `}}` or a placeholder |
| `UNDECLARED_TEMPLATE_REF` | MUST | Placeholders are `{inputs}`, `{output}`, and `{inputs.<entry>}` or `{decisions.<entry>}` for entries as listed |
| `UNIVERSES_IN_SUB_ANALYSIS` | MUST | A sub-analysis has no `universes` |
| `UNKNOWN_DERIVED_FROM` | MUST | `derived_from` names a universe of its analysis, never an import |
| `DERIVED_FROM_CYCLE` | MUST | No chain of `derived_from` loops back to its universe |
| `MISSING_DECISION` | MUST | Each locally defined universe's effective selection covers every local decision listed by a recipe output or named by a switch in its repository's analysis tree at that revision |
| `UNDEFINED_ARTIFACT` | MUST | An unpinned artifact citation to a per-universe output or switch has at least one locally defined universe, and each selected switch option the citation follows there has a matching case |
| `MISSING_REQUIRED_OPTION` | MUST | An effective selection meets the `requires` of each option it selects |
| `INCOMPATIBLE_OPTIONS` | MUST | An effective selection meets the `incompatible_with` of each option it selects |
| `EXCLUDED_OPTION_SELECTED` | MUST | No effective selection selects an excluded option |
| `DUPLICATE_ELEMENT` | MUST | No two keys of a universe's own `decisions` name one decision |
| `KEY_THROUGH_COMMIT` | MUST | Every universe key stays within its repository and revision, crossing neither an explicit `commit` nor a gitlink |
| `UNKNOWN_PIN_UNIVERSE` | MUST | Every pin names a universe of the referring repository root or, lacking one there, of the producing root at its resolved revision |
| `PIN_NOT_BUILT` | MUST | In a valid producer universe, each explicitly pinned output or switch is defined there |
| `NOT_BUILT_IN_UNIVERSE` | MUST | A reference to a per-universe output, switch or decision uses a universe belonging to its producing repository and revision |
| **check** | | |
| `MISSING_RECORD` | MUST | The record for the result being checked is found by the lookup in Results → `missing` |
| `INVALID_RECORD` | MUST | The record parses; its minor version has a record schema or exceeds the checker's → `missing` |
| `INVALID_RECORD` | MUST | It meets that record schema or, if newer, the checker's open variant → `missing` |
| `MISPLACED_RECORD` | MUST | The record's `address` matches its output and universe at that place → `missing` |
| `MISSING_RECORD_INPUTS` | MUST | Its `inputs` hold one item per entry its output lists at its commit, by `entry`, no more → `missing` |
| `STALE_RESULT` | MUST | Nothing the result is made from has changed since its record's commit → `stale` |
| `ABSENT_RESULT` | SHOULD | Its recorded bytes, or a stand-in for them, are at its default place, bar an unread result from a commit → `absent` |
| `STALE_EVIDENCE` | MUST | Evidence citing a result cites an unchanged one → the result's record status |
| **runner** | | |
| `UNRECORDED_RESULT` | MUST | A runner writes one record at its place and the bytes or a stand-in at their default place for each result it makes |
| `FALSE_RECORD` | MUST | Every field of a record a runner writes is true of its run |
| `UNRECREATABLE_ENVIRONMENT` | MUST | A runner records each recipe's environment as an IRI it can recreate at its version |
| `UNCOMMITTED_CHANGES` | MUST | Each recipe runs in a commit's checkout changed only by records and recorded results |
| `UNCOMMITTED_CHANGES` | MUST | Changes include untracked files, changed gitlinks and modified submodule checkouts, excluding ignored files |
| `WRONG_WORKING_DIRECTORY` | MUST | The working directory of each recipe is the folder of the `astra.yaml` that declares its output |
| `REBUILT_FROM_COMMIT` | MUST | A runner builds no result from a commit, and reads each through its record at its analysis's commit |
| `STALE_INPUT` | MUST | A runner builds nothing from a result from a commit that is missing, stale or lacks its recorded bytes |
| `UNDECLARED_READ` | SHOULD | A recipe reads input files and other results only through its output's `inputs` |
| `CODE_OUTSIDE_ANALYSIS` | SHOULD | Beyond its environment, a recipe runs only code its inputs give, or tracked in its analysis's folder outside nested analyses |

Recommendations and a permission that no tool checks:

| Who | Level | Recommendation or permission |
|---|---|---|
| An author | SHOULD | use snake_case for ids and namespace folders for uniformity |
| A published analysis | SHOULD | declare only remotes its readers can fetch |
| Branches that hold records | SHOULD | be merged, not squashed or rebased |
| A runner | SHOULD | let someone see what an environment it recorded holds |
| A runner | MAY | enforce `UNDECLARED_READ` and `CODE_OUTSIDE_ANALYSIS`, failing a recipe that breaks one |

## Schema files

The schema is written in [LinkML](https://linkml.io/); its descriptions of
the fields are published as the field reference. These files are generated
from it, each at `https://w3id.org/astra/<minor version>/<file>`, shared by
every patch of that minor version:

| File | What it is |
|---|---|
| `analysis.schema.json` | the JSON Schema (2019-09) of `astra.yaml` |
| `provenance.schema.json` | the JSON Schema of a record |
| `provenance.open.schema.json` | the same, but allowing fields it doesn't define, for records of a newer minor version |
| `provenance.context.jsonld` | the JSON-LD context that reads a record as W3C PROV-O |
| `rules.json` | every rule's code, layer, level and statement, and the code of each schema keyword whose error can fail a file |

A file breaks no schema rule exactly when a JSON Schema 2019-09 validator
reports no error for it against its schema. Each `pattern` is an ECMA-262
regular expression. The schemas write `$(?!\n)` where this page writes
`$`: the two are the same in ECMA-262, and the longer form also keeps a
final line feed out for an engine whose `$` matches before one, such as
Python's.
