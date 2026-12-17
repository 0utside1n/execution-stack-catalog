# Execution Stack Catalog

An open catalog of the parts that make up a personal AI assistant, with a stack builder and guide templates. You compare the parts, record what you picked and why, and leave with a plan.

**[Open the stack builder](https://esc-builder.github.io/execution-stack-catalog/)** · no account, runs in your browser

[![The stack builder: choices on the left, the catalog on the right](docs/stack-builder.png)](https://esc-builder.github.io/execution-stack-catalog/)

## What is here

| Part | What it gives you |
|---|---|
| [Catalog](catalog/entries) | About 600 tools, services and practices, sorted by layer: chat apps, agents, memory, approvals, hosting, backups and more. Each entry lists its sources and the date it was checked. |
| [Stack builder](viewer/README.md) | Pick one or more entries for each layer, see gaps and conflicts, and download your stack as a spec file and a readable brief. |
| [Templates](guides/examples) | Example stacks you can load and change. |
| [Guide template](guides/template/README.md) | Turns a stack spec into a step-by-step build plan. |

Nothing is ranked. Lenses such as *free first* or *privacy first* add grades and show the assumptions behind them.

## Run it on your computer

```bash
git clone https://github.com/esc-builder/execution-stack-catalog
cd execution-stack-catalog
python3 viewer/serve.py
```

Then open http://127.0.0.1:8765/ . It needs Python 3 and nothing else.

## Before you rely on it

- The builder records choices. It does not install, test, buy or approve anything.
- Prices, limits and versions change. Confirm them at the source before you adopt a tool.
- A missing fact means unknown. It does not mean free, safe or compatible.
- Keep your own stack files private. They can hold details about your setup.

## How AI is used

AI assistants, mainly Claude and ChatGPT, research entries and write much of the code and text. The maintainer decides what goes in. Entries carry their sources and an evidence label, so you can check them, and commits name the assistant that helped on an `Assisted-by:` line.

## Contribute

Corrections are the most useful help. See [CONTRIBUTING](CONTRIBUTING.md) and [SECURITY](SECURITY.md).

## License

Code is MIT. Catalog and documentation text is CC BY 4.0. See [LICENSE](LICENSE.md) and [third-party notices](THIRD_PARTY_NOTICES.md).

An Outside In project.
