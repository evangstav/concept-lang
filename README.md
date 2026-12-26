# concept-lang

concept-lang is a small specification language and a Claude Code plugin for
developers who want to design an application as small independent parts, and to
have the design checked, before or alongside writing the code.

It is based on [Daniel Jackson's concept design](https://essenceofsoftware.com/)
and follows the notation in Meng & Jackson, *What You See Is What It Does: A
Structural Pattern for Legible Software*, Onward! '25
([arXiv:2508.14511](https://arxiv.org/abs/2508.14511)). The language, parser,
validator and tools here are an independent project.

![The explorer page showing the example workspace: four concepts connected by three syncs](docs/explorer.png)

## Example

A **concept** describes one unit of behaviour: its purpose, its state, its
actions, and a short scenario. It may not refer to any other concept.

```concept
concept Counter

  purpose
    count things

  state
    total: int

  actions
    inc [ ] => [ total: int ]

  operational principle
    after inc [ ] => [ total: 1 ]
```

A **sync** connects concepts. It is the only place where two concepts meet.
This one writes a log entry each time the counter goes up:

```sync
sync LogInc

  when
    Counter/inc: [ ] => [ total: ?total ]
  then
    Logger/write: [ msg: ?total ] => [ ]
```

The validator checks each concept and every reference between files. If the last
line of the sync is `Logger/write: [ message: ?totl ] => [ ]`, it reports:

```
line 6  S2  sync 'LogInc' then pattern 'Logger/write' references unknown field 'message' (declared fields: ['msg'])
line 6  S3  sync 'LogInc' then clause references unbound variable '?totl' (bind it in `when` or in a `where` bind/state query)
```

These files are in `architecture-ide/tests/fixtures/mcp/clean/`. A larger
example, `architecture-ide/tests/fixtures/realworld/`, has six concepts and six
syncs based on the RealWorld case study in the paper.

## Install

You need [Claude Code](https://code.claude.com/docs) and
[uv](https://docs.astral.sh/uv/). uv installs the Python dependencies the first
time the plugin starts. Python 3.10 or later is required.

In a terminal:

```bash
claude plugin marketplace add evangstav/concept-lang
claude plugin install concept-lang@concept-lang-marketplace
```

Or, inside Claude Code, use `/plugin marketplace add evangstav/concept-lang`
and then `/plugin install concept-lang@concept-lang-marketplace`.

To run it from a local clone instead:

```bash
git clone https://github.com/evangstav/concept-lang.git
claude --plugin-dir ./concept-lang
```

## Usage

The plugin adds five commands to Claude Code:

| Skill | Command | What it does |
|-------|---------|--------------|
| `build` | `/concept-lang:build <description>` | Writes one `.concept` file from a description, and validates it until there are no errors. |
| `build-sync` | `/concept-lang:build-sync <description>` | Writes one `.sync` file that connects existing concepts. It stops if an action it needs does not exist. |
| `review` | `/concept-lang:review [names]` | Validates the workspace, groups the findings, and suggests fixes. |
| `scaffold` | `/concept-lang:scaffold <source-dir>` | Reads existing source code and drafts concepts and syncs in a `proposed/` folder for you to review. |
| `explore` | `/concept-lang:explore` | Creates an HTML page with a graph of the workspace and diagrams for each concept. |

By default, files are kept in a `.concepts/` folder in the directory where you
start Claude Code:

```
.concepts/
  concepts/   one .concept file per concept, for example Counter.concept
  syncs/      one .sync file per sync, for example log_inc.sync
  apps/       optional .app files that list the concepts in an application
```

To use another folder, set the plugin option `concepts_dir` to the folder that
contains `concepts/` and `syncs/`.

The parser and validator are also a Python package. From a clone:

```bash
cd architecture-ide
uv run python - <<'EOF'
from pathlib import Path
from concept_lang import load_workspace, validate_workspace

workspace, problems = load_workspace(Path("tests/fixtures/mcp/with_error"))
for d in problems + validate_workspace(workspace):
    print(d.code, d.severity, d.message)
EOF
```

This prints `C5 error concept 'Counter' has an empty purpose`.

## How it works

- **Parser.** Two [Lark](https://github.com/lark-parser/lark) grammars turn
  `.concept` and `.sync` files into Pydantic models that keep line numbers.
- **Validator.** 13 rules check the models. Rules C1 to C7 and C9 check that a
  concept is independent and complete. Rules S1 to S5 check that a sync refers
  to real actions and fields and that its variables are bound.
- **MCP server.** A Python server exposes tools to read, write, validate,
  compare and draw concepts and syncs. The write tools refuse a file that has
  errors.
- **Skills.** Markdown instructions in `skills/` tell Claude which tools to call
  and in what order. The model writes the text; the validator, which is
  ordinary code, decides whether it is accepted.

The Python code is in `architecture-ide/`. See
[`docs/methodology.md`](docs/methodology.md) for an introduction to the method,
[`docs/design.md`](docs/design.md) for the design decisions, and
[`CHANGELOG.md`](CHANGELOG.md) for releases. The current release is 0.3.2.

## Limitations

- It covers specifications only. It does not run syncs or generate application
  code.
- The validator checks structure and references. It does not check whether the
  text describing an action is correct or matches your code.
- `.app` files still use an older parser. They can be read and written, but
  `validate_app_spec` and `get_app_dependency_graph` report concepts in the
  current format as missing.
- Rule C8, a planned warning for unused state, is not implemented.
- The explorer page loads D3 and Mermaid from a CDN, so it needs a network
  connection.

## Tests

```bash
cd architecture-ide
uv run pytest -q
```

## License

MIT. See [`LICENSE`](LICENSE).
