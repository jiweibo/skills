# Teach Me

[English](README.md) | [简体中文](README.zh.md)

Teach Me is an Agent Skill for understanding unfamiliar codebases through
breadth-first architecture mapping and depth-first execution tracing.

It helps an AI coding agent turn a large repository into a structured, resumable
learning path instead of attempting to read the entire codebase in one context
window.

## Features

- **Architecture mapping** — identifies modules, directories, files, entry points,
  responsibilities, dependencies, and runtime boundaries.
- **Execution tracing** — follows core features and algorithms from entry points
  through branches, errors, side effects, and terminal states.
- **Source navigation** — answers business and implementation questions with
  verified call chains such as
  `handler.go:30-40::Handler -> service.go:231-260::Run`.
- **Algorithm summaries** — explains the core idea, inputs, outputs, invariants,
  branches, and relevant complexity before pointing to difficult code.
- **Resumable exploration** — persists inspected files, evidence, open questions,
  confidence, and exact next steps so a later session can continue without starting
  over.
- **Mermaid diagrams** — generates architecture and execution-flow diagrams in
  Markdown.
- **Language choice** — asks whether generated documentation should be written in
  Chinese or English and keeps the selected language consistent.

## Installation

Install from GitHub with the
[Skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add 1oid/teachme
```

The interactive installer lets you choose the target agent and installation scope.

To install `teachme` globally for Codex without prompts:

```bash
npx skills add 1oid/teachme \
  --skill teachme \
  --agent codex \
  --global \
  --yes
```

You can also use the full repository URL:

```bash
npx skills add https://github.com/1oid/teachme
```

## Usage

Invoke the skill as `$teachme`, then describe what you want to understand.

Example prompts:

```text
Use $teachme to map this project's architecture and explain the recommended
reading order.
```

```text
Use $teachme to trace the main request-handling flow from the external entry point
to persistence.
```

```text
Use $teachme to explain how options are created, overridden, validated, and passed
to the runtime implementation.
```

```text
Use $teachme to explain this business behavior and finish with the exact
file-and-line call chain I should read.
```

Before generating project documentation, the skill asks whether the output should
use Chinese or English.

## Generated Artifacts

Unless the repository already has its own architecture-documentation convention,
Teach Me uses:

| Path | Purpose |
| --- | --- |
| `archtectures.md` | Human-oriented architecture guide |
| `.teachme/flows/<flow-name>.md` | Core execution and algorithm flows |
| `.teachme/code-map.md` | File-level evidence, responsibilities, and call relationships |
| `.teachme/state.md` | Coverage, unresolved questions, and resumable session state |

The artifact structure is intentionally flexible. Existing documentation
conventions and user-specified output paths take precedence.

## How It Works

Teach Me explores a repository in two complementary directions:

1. **Breadth first:** establish the repository shape, module boundaries,
   responsibilities, dependency directions, entry points, and core features.
2. **Depth first:** select an important flow and trace its calls, data
   transformations, branches, concrete implementations, errors, and exits.

Every important conclusion is tied back to source paths and symbols. When answering
a code question, the skill ends with a verified reading trail containing current
line ranges and function names so you can inspect the implementation yourself.

## Repository

<https://github.com/1oid/teachme>
