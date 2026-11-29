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
**elements**, each keyed by its **id** (`[a-z][a-z0-9_]*`). The snippets
below are parts of `analysis/astra.yaml`, the file of the analysis in the
folder `analysis/`, the top of its repository, and its paths are relative.

- A **sub-analysis** groups part of the work in a folder of the same Git
  repository. It has its own `astra.yaml` for its inputs, decisions, outputs,
  and evidence, and can itself declare other analyses. Only the repository
  root defines or imports universes. For example, `analysis/stage/astra.yaml`
  can define the options for a decision made in `stage`, and a universe in
  `analysis/astra.yaml` selects one of them.

  The root can **declare** the stage in its `analyses` map.

  ```yaml
  # analysis/astra.yaml
  analyses:
    stage: {path: stage}
  ```

  The declaration's key gives the stage a name in this file. Its elements
  are read by **address**, the names of the declarations followed by the
  element's id, joined by dots. In the root file, `stage.output3` refers to
  `output3` in the stage's file. Resolve a `path` from the folder of the
  declaring `astra.yaml`, tidying `.` and `..`. Within the same repository
  it can also lead to a sibling or parent. For example, a declaration
  `parent: {path: ..}` in `stage/astra.yaml` gives the stage access to
  the root's elements. The validator reads `stage` in the working tree.
  The runner builds its outputs from committed files.

  The same map can declare a version fixed by Git.

  ```yaml
  # Further declarations in analysis/astra.yaml
  analyses:
    previous: {path: ., commit: <commit id>}
    module: {path: module}
    module_before: {path: module, commit: <commit id>}
    upstream: {url: <url of a git repository>, commit: <commit id>}
  ```

  - `previous` reads this folder as it was at a particular commit of its
    repository. A `commit` is optional with a `path`.
  - `module` is a **Git submodule** at `analysis/module/`. It has its own
    repository, root `astra.yaml`, and possibly universes of its own.
    The entry in the containing repository's tree that records the
    submodule's commit is called a **gitlink**.
    `module: {path: module}` follows the gitlink in the containing
    repository's `HEAD` when validating a working tree.
  - `module_before` shows the optional `commit` on the same path. It
    follows the gitlink in the specified commit of the **containing
    repository**. For example, the parent commit used for a publication
    selects the submodule revision used in that publication. Both forms work
    when the submodule checkout is absent or at a different revision.
  - `upstream` reads the root of a repository at its Git URL. A `url`
    requires the full commit ID **of that repository**. This form can
    also name a particular submodule revision directly.

  A `path` can cross into another repository only at a committed gitlink.
  Both a declaration with a `commit` and one that crosses a gitlink
  read an **analysis from a commit**. If the path continues below the
  submodule root, resolve the remaining folders in that revision. Resolve
  the declared analysis's own declarations there in turn. Its contents are
  read-only to the consumer. To reference the containing repository from a
  submodule, declare the containing repository's Git URL and a full commit
  ID. For example, `parent: {url: file:///srv/analysis.git, commit: <commit id>}`
  lets the submodule read `parent.input1` at that commit. A hosted Git URL
  works the same way when the submodule is checked out on its own.

  The folder in its repository at its commit, or in the working tree, is
  the analysis's **identity**. Two declarations reaching the same folder at
  the same revision identify one analysis. **Another analysis** is one
  with another identity.

- An **input** is one file, tracked in git with its analysis, at a `path`
  from the analysis's folder; a **stand-in**, such as a large-file pointer,
  may take its place where a tool recognises it.

  ```yaml
  inputs:
    input1: {path: data/input1.csv}
  ```

  The `path` stays inside the analysis's folder, outside `results/`,
  `.astra/` and any folder contained within the analysis's folder with its
  own `astra.yaml`. Another analysis's input is read by address in an output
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
  Substitution is verbatim. The one file the command writes is its **result**.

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
  - `a` has no case: where `decision1` selects `a`, `switch1` isn't built
    (below), nor is `output6`, which reads it without a pin, and nothing
    there uses `decision3`
  - a case names an input, an output or a switch, of the analysis or by
    address; options may share a case; and a case may name an excluded
    option, such as `decision1`'s `c`, and is then never taken
  - a case that names a switch nests the two; by convention, the switch on
    the decision that decides whether the other matters is the outer one

- A **universe** selects an option for each decision it uses (below): its
  own analysis's by id, another's by address. With `derived_from` it
  inherits another universe's selection, replacing what it sets: its
  **effective selection**. Its own `decisions` set only decisions it uses
  on some branch, and should set only those it uses.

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

  - `u1` sets `stage`'s `decision2`: it **drives** `stage` (below)
  - `u2` changes `decision1` from `u1`'s `b` to `a`, and keeps
    `stage.decision2` as `b` and `decision3` as `a`, which it doesn't use:
    `output6` isn't built there

- An entry of an output's `inputs`, or a switch's case, is a **reference**:
  an address that may end in a **pin**, `#` and a universe's id, fixing the
  universe it reads. `#u` names, in order:
  1. the `universes` entry `u` in the same `astra.yaml` as the pin;
  2. else the universe `u` of the declared analysis whose element the
     reference names;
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
  universe; it has a result in each universe where it and its analysis are
  built (below). Otherwise it is **built once**, with one result:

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

- The analysis being validated or built, here `analysis`, is the **driving
  analysis**. Its universes **drive** a local sub-analysis when they select
  its decisions. In the example, `u1` selects `stage.decision2: b`.
  When building `stage.output3` for `output1` in `u1`, the runner uses
  `b` and writes the result in `stage/`. When this repository is read at
  a commit, the same selections at that revision describe its recorded
  results.

  A universe sets a decision further down by its full address. Suppose
  `stage` declares `inner`, which defines `decision4`, and `output1`
  uses both `stage.decision2` and `stage.inner.decision4`.

  ```yaml
  universes:
    u1:
      decisions:
        ...
        stage.decision2: b
        stage.inner.decision4: a
    u2:
      derived_from: u1
      decisions: {decision1: a}
  ```

  The declarations an address follows form a **chain**. The key
  `stage.inner.decision4` drives both `stage` and `inner` through `stage`.
  Once any universe drives a chain, every universe must set or inherit
  the decisions it uses along that chain. Here `u2` inherits both choices.
  If defined independently, it would have to supply both itself.

  - **Two addresses for one stage.** Suppose the root also declares
    `inner: {path: stage/inner}`, and `inner` defines `output8` using
    `decision4`. A root output can read `stage.inner.output8` in `u1`
    because that chain is driven. Reading `inner.output8` through the
    direct declaration would break `UNDRIVEN_DECLARATION` if no key goes
    through `inner`. A built-once output can be read through either
    declaration. If an independently defined universe uses the direct key
    `inner.decision4`, both chains are driven. Either address then reads
    the same result file for `output8` in a given universe.

  - **A stage with nothing to select.** A driven chain, starting with the
    root itself, also extends through a local declaration when none of the
    root's universes uses a decision of the declared analysis. Each such
    step stays in the same repository and revision and reaches a folder
    new to the chain. For example, suppose the root declares `tools`.

    ```yaml
    # analysis/tools/astra.yaml
    analyses:
      parent: {path: ..}
    inputs:
      input3: {path: data/input3.csv}
    outputs:
      output9:
        inputs: [input3]
        ...
      output10:
        decisions: [parent.decision1]
        ...
    ```

    When the root reads these outputs, `tools.output9` is built once.
    `tools.output10` varies with the root's `decision1`, so it is built
    in `u1` and `u2`, with its results under `tools/results/u1/` and
    `tools/results/u2/`. Both work without a decision key through `tools`.
    Even if `tools` defined a decision used only by `output9`, no key
    would be needed for it in a build that reads only `output10`.

  - **When a selection is needed.** An analysis is built in the root's
    universes if it is the root or a driven chain reaches it. Reading its
    per-universe output or switch, or using one of its decisions in that
    universe, requires it to be built there. For example, `output1` reads
    `stage.output3` and uses `stage.decision2`. If no universe sets a
    decision of `stage`, there is no selection for its recipe and the read
    breaks `NOT_BUILT_IN_UNIVERSE`. Pinning that read to the root's `u1`
    still requires the stage to be built in `u1`. Reading the tracked input
    `stage.input2` requires no selection.

  - A decision key that leads back to an analysis already on its chain
    breaks `LOOPING_KEY`. For example, `tools` can read `parent.decision1`,
    but the root sets that decision as `decision1`. Setting
    `tools.parent.decision1`, or `self.decision1` through a declaration
    `self: {path: .}`, would return to the root.

  - A decision key that crosses an explicit commit or a gitlink breaks
    `KEY_THROUGH_COMMIT`. For example, `previous.decision1` names a
    decision at another revision. That analysis is judged with its own
    universes, which can drive its local stages there. The same holds for
    a submodule. A consumer can read declared inputs, built-once results
    such as `upstream.output4`, and results pinned to the producer's
    universes such as `upstream.output12#v1`. If this pin brings an
    additional decision into play, `v1` must already select an option
    for it. A universe may select only decisions it uses on some branch.

  - A switch can choose between analyses. Were `analysis/astra.yaml` also
    to declare `fast` and `slow`, each with an output `fit` that lists a
    `decision5` of its own:

    ```yaml
    outputs:
      switch2:
        switch: decision1
        cases: {a: fast.fit, b: slow.fit}
    ```

    a universe where `decision1` selects `a` would use, and set,
    `fast.decision5` and nothing of `slow`'s, and one where it selects `b`
    the reverse.

  By convention, a decision that matters to one analysis is driven, and one
  shared by several, such as a seed, is read by address from the analysis
  that holds it.

- `previous` has a `u1` too, but `#u1` in `analysis/astra.yaml` still
  names `analysis`'s. To read `previous`'s own `u1` it must be **imported**
  under another id and pinned to that. An import selects and drives
  nothing.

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

- A **result** is the one file an output's recipe writes: an output built
  once has one, and an output built per universe has one in each universe
  where it is **built** and its analysis is built. An output other than a
  switch is built in a universe if everything it reads there without a pin
  is an input, an output built once, or built there; a switch is built
  there if its decision selects there an option with a case that names one
  of these or, pinned, something built in its pin's universe. Whether an
  output is built never depends on driving.

- The driving analysis **plans** from its own outputs other than switches
  that no case of its own names, its own switches that no `inputs` entry or
  case of its own names, and what its evidence cites. It plans their
  results where they are built, a switch's being those of the case it
  takes, and every result a planned result reads, through any declaration
  and the case each switch takes; nothing else is made. An output that a
  case names is so planned, as another analysis's is, only where something
  planned reads it: one that is also a deliverable must be read or cited
  elsewhere to be built where that case isn't taken.
  - were `switch1`'s case for `b` an output of `analysis`'s own, that
    output would be planned only because `output6` reads it in `u1`, not
    for itself

- The driving analysis **reaches** what it plans from, built or not: an
  output built once, and evidence citing one, once; other pinned evidence
  in its pin's universe; anything else in each of its universes. It
  reaches too whatever something reached reads, there or, pinned, in its
  pin's universe: each entry of an output, and only the case a switch
  takes.
  - in `u2`, `output6` is reached, and so is `switch1`, which takes no
    case there

- A universe **uses**, with its own analysis as the driving analysis, each
  decision that a result planned in it lists or a switch reached in it
  switches on.
  - `u1` uses `decision1`, `decision3` and `stage.decision2`; `u2` uses
    `decision1` and `stage.decision2`, but not `decision3`, as `output6`
    isn't built there

- A universe **uses on some branch** each decision listed or switched on
  by what its analysis would reach in it were every case of every switch
  followed. So that a universe can set a key only for those derived from
  it, it also uses on some branch each decision that a universe inheriting
  its key for it, without setting it, uses on some branch.
  - `u2` uses `decision3` on some branch, as `output6`, which lists it, is
    reached there

- In a universe, the decisions **in play** are those it uses and, in a
  universe of an analysis other than the driving analysis, those that
  something reached through a pin uses there. Constraints are judged among
  them: a decision not in play counts as selecting nothing.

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
  `analysis/stage/`. The full build is shown below.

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

  - the planned results are `output2`, `output1` in `u1` and `u2`,
    `output6` in `u1`, `stage.output3` in `u1` and `u2`, `upstream.output4`,
    and `upstream.output12` in `v1`; `output6` isn't built in `u2`, where
    `switch1` has no case for `a`

- A **runner** runs each planned local recipe from a commit's checkout,
  clean apart from records and recorded results. It writes the result's
  bytes and a **record** of how it was made. A **result from a commit** is
  one reached through an explicit commit or a gitlink, including through
  further declarations or a switch. The runner reads its record and any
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
  and gives each planned result a record status:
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

- **Evidence** takes the status of the result it cites. Citing without a
  pin an output built per universe, or a switch, it cites that output's
  results in the driving analysis's universes or, for a switch, the result
  in each of them of the case it takes there: none means `missing`,
  several the worst status. A check covers a declared analysis's evidence
  only where it cites a planned result.

- A result has one **place** for its record and one **default place** for
  its bytes, both relative to the folder containing the output's
  `astra.yaml`. For an output built once, the record names the local
  output id in its `address`. Its paths are `.astra/records/{id}.json`
  and `results/{id}.{format}`. For an output built in universe `u`, the
  record names `id#u`, and the paths are `.astra/records/{u}/{id}.json`
  and `results/{u}/{id}.{format}`. Here `u` is the universe's id in the
  producing repository.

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

  When reading a per-universe sub-analysis result at a pinned commit, the
  local record takes precedence, including when it is invalid, stale or its
  bytes are absent. If the record is absent, use the
  [0.1.0rc2 locations and checks](https://github.com/astra-project/astra-spec/blob/v0.1.0rc2/docs/specification.md#results)
  in the pinned repository. For example, its `.astra/records/u1/stage.output3.json`
  names `stage.output3#u1` and goes with `results/u1/stage.output3.csv`.
  New records and bytes go in the output's folder.

## Rules

Each rule has a code, a level (MUST or SHOULD, as in BCP 14) and a layer, set
by what its tool sees: one file (parse, schema), the stack's files and git
(validator), also records and results (check), or its own runs (runner). The
driving analysis's **stack** is it and every analysis it declares, directly or
not. In the first four layers a broken MUST is an error and a broken SHOULD a warning;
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
| `INVALID_VALUE` | MUST | `type` is `metric`, `figure`, `table`, `data` or `report`; `format` matches `^[a-z0-9][a-z0-9_.+-]*$` |
| `INVALID_VALUE` | MUST | Every `spec_version`, hash, IRI, time, `doi`, `url` and location `value` has its form |
| `INVALID_VALUE` | MUST | `size` ≥ 0, evidence `version` ≥ 1, `resources.cpus` ≥ 0, `resources.gpus` ≥ 1 |
| `INVALID_ID` | MUST | Map keys and id-typed values are ids; a universe's `decisions` keys are addresses |
| `INVALID_REFERENCE` | MUST | Every address, reference and option reference, bar universe keys, matches its grammar |
| `INVALID_PATH` | MUST | Every input's and declaration's `path` is non-empty and doesn't start with `/` |
| `INVALID_IMPORT` | MUST | A `universes` entry with `analysis` or `universe` has both, and no `decisions` or `derived_from` |
| `INVALID_SWITCH` | MUST | An `outputs` entry with `switch` or `cases` has both, and no `type`, `format`, `inputs`, `decisions` or `recipe` |
| `INVALID_EVIDENCE_SOURCE` | MUST | Evidence has exactly one of `doi` and `artifact`, and `version` only with `doi` |
| `INVALID_DECLARATION_SOURCE` | MUST | A declaration has exactly one of `path` and `url` |
| `URL_WITHOUT_COMMIT` | MUST | A declaration with a `url` has a `commit` |
| `INVALID_COMMIT` | MUST | Every `commit` is a full commit id: 40 or 64 lowercase hex digits |
| **validator** | | |
| `NOT_IN_REPOSITORY` | MUST | The driving analysis is in a git repository's working tree |
| `MISSING_TOP_ANALYSIS` | MUST | The top of the driving analysis's repository holds an `astra.yaml` file (no symlink or folder) |
| `MISSING_INPUT_FILE` | MUST | An input's `path` names a file (no symlink, folder or gitlink) or a stand-in |
| `INPUT_NOT_TRACKED` | MUST | An input's file or stand-in is tracked in its analysis's repository |
| `INPUT_IN_ANOTHER_ANALYSIS` | MUST | An input's file is in its analysis's folder, in no **nested analysis** (a folder below with an `astra.yaml`) |
| `RESERVED_PATH` | MUST | No input or declaration `path` is, or lies inside, a stack analysis's `results/` or `.astra/` in its tree |
| `MISSING_DECLARED_ANALYSIS` | MUST | A declared folder holds an `astra.yaml`, reached through no symlink, in its working tree or at its resolved commit |
| `DECLARATION_OUTSIDE_REPOSITORY` | MUST | A declaration's `path` stays within the repository of the declaring file except where a committed gitlink leads into a submodule at its recorded revision |
| `COMMIT_NOT_FOUND` | MUST | In a file not read from a remote, a `path` and `commit` name a commit of the file's repository |
| `DECLARED_ANALYSIS_INVALID` | MUST | An analysis from a commit, including one selected by a gitlink, is valid there with all it declares |
| `UNRESOLVED_ADDRESS` | MUST | An address in `inputs` or `cases` names an input or output; in `artifact`, an output other than a switch, or a switch each of whose cases names one of these |
| `UNRESOLVED_ADDRESS` | MUST | In `decisions`, `switch`, universe keys and option references, a decision; in an import, another analysis's universe |
| `AMBIGUOUS_ID` | MUST | No input and output of one analysis share an id |
| `UNKNOWN_OPTION` | MUST | Each option an option reference, selection or key of `cases` names is one of its decision's |
| `INVALID_INSIGHT_REF` | MUST | An option's `insights` name prior insights of its analysis |
| `OUTPUT_CYCLE` | MUST | No output reads itself through `inputs` and `cases`, directly or not, pinned or not |
| `UNDECLARED_TEMPLATE_REF` | MUST | Every brace of a `command`, read from the left, is in `{{`, `}}` or a placeholder |
| `UNDECLARED_TEMPLATE_REF` | MUST | Placeholders are `{inputs}`, `{output}`, and `{inputs.<entry>}` or `{decisions.<entry>}` for entries as listed |
| `UNIVERSES_IN_SUB_ANALYSIS` | MUST | A sub-analysis has no `universes` |
| `UNKNOWN_DERIVED_FROM` | MUST | `derived_from` names a universe of its analysis, never an import |
| `DERIVED_FROM_CYCLE` | MUST | No chain of `derived_from` loops back to its universe |
| `UNUSED_DECISION` | MUST | A universe's own `decisions` set only decisions it uses on some branch |
| `INACTIVE_DECISION` | SHOULD | Of the decisions it uses on some branch, a universe's own `decisions` set only those it uses |
| `MISSING_DECISION` | MUST | An effective selection sets every decision its universe uses, of its analysis and of those its universes drive |
| `MISSING_REQUIRED_OPTION` | MUST | An effective selection meets the `requires` of each option it selects for a decision in play |
| `INCOMPATIBLE_OPTIONS` | MUST | An effective selection meets the `incompatible_with` of each option it selects for a decision in play |
| `EXCLUDED_OPTION_SELECTED` | MUST | No effective selection selects an excluded option |
| `DUPLICATE_ELEMENT` | MUST | No two keys of a universe's own `decisions` name one decision |
| `DUPLICATE_ELEMENT` | MUST | A universe sets an inherited decision only under the key it inherits |
| `LOOPING_KEY` | MUST | No universe key goes through a declaration that leads back |
| `KEY_THROUGH_COMMIT` | MUST | Every universe key stays within its repository and revision, crossing neither an explicit `commit` nor a gitlink |
| `UNKNOWN_PIN_UNIVERSE` | MUST | Every pin names a universe: its analysis's entry or, lacking one, that of the analysis whose element its reference names |
| `PIN_NOT_BUILT` | MUST | Every pinned output is built in the universe it is pinned to |
| `PIN_NOT_BUILT` | MUST | Where a reached pin names a universe of an analysis other than the driving analysis, that universe sets each decision, of its analysis or one its universes drive, that what is reached through the pin uses there and it doesn't use itself |
| ***validator, in each universe the driving analysis reaches*** | | |
| `NOT_BUILT_IN_UNIVERSE` | MUST | Something reached reads another analysis's output built per universe, or its switch, or uses one of its decisions, only in a universe where that analysis is built |
| `UNDRIVEN_DECLARATION` | MUST | In the file of a universe's analysis, every address by which something reached reads another analysis's output built per universe, or its switch, in that universe, or uses one of its decisions there, has a driven chain |
| **check** | | |
| `MISSING_RECORD` | MUST | Each planned result's record is found by the lookup in Results → `missing` |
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
reports no error for it against its schema.
