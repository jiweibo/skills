# Artifact Contract

Use this contract when creating or updating Teach Me artifacts. Ask the user to
choose English or Chinese first, then write all reader-facing content consistently
in the selected language. Keep only sections that add value for the current
repository.

## Contents

- [Language adaptation](#language-adaptation)
- [Architecture document](#architecture-document)
- [Code evidence map](#code-evidence-map)
- [Flow document](#flow-document)
- [Code-question navigation](#code-question-navigation)
- [Checkpoint](#checkpoint)
- [Coverage and confidence](#coverage-and-confidence)

## Language adaptation

The templates below use English as their source form. When the user selects
Chinese, translate all reader-facing titles, paragraphs, table headers, statuses,
confidence labels, Mermaid labels, and handoff notes into Chinese. Do not leave
mixed-language placeholders in generated artifacts.

Keep source paths, symbols, types, API names, configuration keys, commands, code
excerpts, and required syntax in their original form.

## Architecture document

Default path: `archtectures.md`.

````markdown
# Project Architecture

> Scope: ...
> Source revision: ...
> Last updated: ...
> Coverage: ...

## What this project does

## Architecture at a glance

```mermaid
flowchart LR
    Entry[Entry layer] --> Core[Core logic]
    Core --> Boundary[External boundary]
```

## Directory and module map

| Area | Responsibility | Key files/symbols | Depends on | Used by |
| --- | --- | --- | --- | --- |

## Entry points and lifecycle

## Core features and algorithms

## Dependency rules and runtime relationships

## Deep-flow guides

## Suggested reading order

## Confidence and open questions
````

Describe architecture at the level that helps a new reader reason about changes.
Link to the evidence map for exhaustive file notes rather than duplicating them in
the architecture document.

## Code evidence map

Default path: `.teachme/code-map.md`.

```markdown
# Code Evidence Map

> Source revision: ...
> Status legend: scanned / read / traced / verified

## Index

- [module-a](#module-a)

## module-a

### `path/to/file.go`

- Status: traced
- Key symbols: `NewThing`, `Thing.Run`
- Responsibility: ...
- Depends on: `pkg/x.Type` for ...
- Called/constructed by: `cmd/app/main.go::main`
- Calls/creates: ...
- Boundary data/types: ...
- Evidence: implementation, call site, `path/to/file_test.go`
- Confidence: high
- Open question: determine whether ...
```

Use one entry per materially inspected file, but group trivial neighboring files
when individual entries would add noise. Record the relationship kind:

- imports or compiles against;
- constructs or registers;
- invokes synchronously;
- sends or receives asynchronously;
- reads or writes shared state;
- transforms or forwards data.

## Flow document

Default path: `.teachme/flows/<flow-name>.md`.

````markdown
# <Flow name>

> Question answered: ...
> Entry: `path::symbol`
> Terminal outcomes: ...
> Confidence: ...

## Overview

```mermaid
flowchart TD
    A[External entry] --> B{Decision}
    B -->|condition met| C[Perform action]
    B -->|otherwise| E[Error or fallback]
    C --> D([Success])
    E --> F([Failure])
```

## Step-by-step trace

1. `path::symbol` receives ...
2. ...

## Branches and failure behavior

## Data or type transformations

| Step | Input type/state | Transformation | Output type/state | Evidence |
| --- | --- | --- | --- | --- |

## Construction and implementation binding

## Side effects and terminal states

## Open questions
````

Use symbol-qualified paths in prose. For asynchronous systems, show
queue/topic/channel boundaries and identify the producer and consumer separately.

## Code-question navigation

When answering a business, behavior, implementation, or algorithm question, finish
with the following structure. A simple question may omit `Algorithm core`, but keep
`Code flow locations` whenever source is accessible. Translate these headings and
all explanations when Chinese is selected.

````markdown
## Algorithm core

- Problem: ...
- Inputs and outputs: ...
- Core idea: ...
- Decisive branches/complexity: ...

## Code flow locations

Primary path:

1. `path/xxx.go:30-40::Handler`
   - Receives the external request and ...
2. `path/yyy.go:231-260::functionName`
   - Called by `Handler`; responsible for ...
3. `path/zzz.go:88-112::ConcreteImpl.Run`
   - Selected through interface dispatch and performs ...

Call relationship:

```text
path/xxx.go:30-40::Handler
  --calls-->
path/yyy.go:231-260::functionName
  --dispatches to-->
path/zzz.go:88-112::ConcreteImpl.Run
```

Important branches:

- When ...: continue at `path/fallback.go:50-73::Fallback`
- On ... error: return to `path/xxx.go:41-48::Handler`
````

Resolve line numbers from the current working tree. Pair them with `::symbol` so
the code remains searchable after it moves. When a relationship crosses a
registry, dependency injection, reflection, generated code, a message queue, or a
callback, name that connection explicitly rather than presenting an inference as
a direct call.

If source is unavailable or a hop cannot be verified, keep the final
code-navigation section and state the limitation, the verified endpoints, and the
symbols the user should search for.

## Checkpoint

Default path: `.teachme/state.md`.

```markdown
# Teach Me Checkpoint

- Source revision: ...
- User focus: ...
- Documentation language: <user choice>
- Output paths: ...
- Last completed unit: ...

## Coverage

- Breadth pass 1: complete
- Breadth pass 2: in progress
- Breadth pass 3: pending
- Deep flows: ...

## Next actions

1. Inspect `path::symbol` to resolve ...
2. Compare `ImplA` and `ImplB` registration at ...

## Unresolved questions

## Changed or stale evidence

## Session handoff

Start by reading ..., then run/search ..., and update ... when ...
```

Keep the checkpoint short. Put durable findings in the evidence map and polished
explanations in the architecture or flow documents.

## Coverage and confidence

Use qualitative coverage rather than misleading percentages:

- `scanned`: located and assigned a tentative role from a shallow inspection;
- `read`: representative implementation and surrounding context read;
- `traced`: followed through relevant callers/callees;
- `verified`: corroborated with runtime wiring, tests, or multiple call sites.

Use confidence labels consistently:

- **high**: direct source and call-site evidence agree;
- **medium**: direct evidence exists but a runtime edge or variant is unresolved;
- **low**: inference from naming, convention, or incomplete/generated sources.

Translate these labels consistently when Chinese is selected. When a claim changes
confidence, update both the human-facing document and its evidence entry.
