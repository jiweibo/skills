---
name: teachme
description: Explore and explain an unfamiliar software repository through resumable breadth-first architecture mapping and depth-first execution tracing, asking the user whether generated documentation should be Chinese or English before writing it. Use when Codex needs to teach a user how an entire project is organized, answer business or functional questions about code with source-backed file/line call-chain navigation, document directories and file responsibilities, map dependencies and call relationships, trace core features or algorithms from entry through branches to termination, follow type/configuration/interface flows such as options and logger implementations, or continue a prior repository-reading effort without rereading everything.
---

# Teach Me the Project

Build an evidence-backed mental model of a repository without trying to load the
whole codebase into one context window. Persist findings while reading so another
session can resume from verified artifacts.

## Ask for the Documentation Language

Before writing the first persistent artifact for a new analysis, explicitly ask the
user whether all generated documentation should use Chinese or English. Do not
infer this choice from the language of the request, repository, comments, or
existing general documentation.

Do not write project-analysis artifacts until the user answers. Repository
inspection may continue while waiting if it does not create those artifacts.

On resume, reuse the language recorded in `.teachme/state.md`. Ask again only when
the choice is missing, the existing artifacts use inconsistent languages, or the
user asks to change it. Record the selected language in the checkpoint and apply it
consistently to:

- titles, paragraphs, tables, and list items;
- Mermaid node labels, edge labels, notes, and captions;
- status descriptions, confidence labels, and open questions;
- architecture, flow, evidence, checkpoint, and session-handoff documents.

Keep source-controlled names unchanged when translation would reduce precision:

- preserve file paths, symbol names, type names, API names, configuration keys,
  commands, and code excerpts in their original form;
- preserve Mermaid syntax and language keywords, but write node labels, edge labels,
  notes, and captions in the selected language;
- preserve necessary source quotations, then explain them in the selected language;
- localize reader-facing status and confidence values. Use `scanned`, `read`,
  `traced`, `verified`, and `high` / `medium` / `low` in English; translate them
  consistently when Chinese is selected.

## Choose the Working Shape

Adapt depth, artifacts, and terminology to the repository and the user's question.
Do not force every project into the same layer model.

Use these defaults unless the repository already has a natural documentation home:

- Write the human-facing architecture document to `archtectures.md`, preserving
  this filename because it is the skill's compatibility default.
- Write flow documents under `.teachme/flows/<flow-name>.md`.
- Write resumable evidence to `.teachme/code-map.md`.
- Write the current checkpoint to `.teachme/state.md`.

If the user specifies paths or the repository already uses `docs/architecture/`,
follow that convention and record the chosen paths in the checkpoint. Reuse
existing artifacts rather than creating parallel versions.

Read [references/artifact-contract.md](references/artifact-contract.md) before
creating or substantially updating these artifacts. Use its sections as flexible
templates, not mandatory boilerplate.

## Start or Resume

1. Inspect repository instructions and honor `AGENTS.md`, `CLAUDE.md`, contribution
   guidance, and documentation conventions.
2. Check for existing Teach Me artifacts before scanning source.
3. On resume, read `state.md`, then the relevant part of `code-map.md`, then verify
   whether recorded files or the Git revision changed.
4. Resolve the documentation language using the rule above before writing artifacts.
5. Ask what the user wants to understand only when their requested focus cannot be
   inferred. Otherwise start with the repository's apparent primary product path.
6. Record scope, exclusions, revision, output paths, language, and confidence labels.

Treat prior notes as leads, not truth, when the source changed. Refresh affected
entries and downstream claims.

## Answer Code Questions with a Reading Trail

When the user asks a business, behavior, implementation, or algorithm question,
answer in the user's conversational language unless they request another language,
then help them inspect the relevant source themselves. Write any persistent notes
in the selected documentation language.

1. Locate the externally visible behavior and the code that actually implements it.
2. Trace enough upstream wiring and downstream calls to explain why that code runs.
3. Verify every reported hop against the current source. Include registration,
   dispatch, interface binding, callbacks, or asynchronous boundaries when they are
   required to connect two direct calls.
4. Explain the behavior at the user's likely level first. Do not make the user
   decode a call chain before receiving the answer.
5. End the answer with a localized code-navigation section. Use
   `Code flow locations` in English and translate that heading into Chinese when
   Chinese is selected. Make this the final substantive section so the user can
   immediately continue reading the source.

Format the primary path as an ordered chain:

```text
path/xxx.go:30-40::Handler
  --calls-->
path/yyy.go:231-260::functionName
  --dispatches to-->
path/zzz.go:88-112::ConcreteImpl.Run
```

For each hop, include:

- repository-relative path;
- current start line and, when useful, end line;
- symbol or function name;
- a localized relationship such as call, construct, register, dispatch, callback,
  send, or read;
- one short phrase in the answer language explaining what happens there when the
  symbol name is insufficient.

Use renderer-supported clickable file links when available while keeping the
visible `path:start-end::symbol` notation. Show the main successful path first,
then list meaningful branches, failure paths, or optional implementations
separately. Do not flatten mutually exclusive branches into a false linear chain.

Resolve line numbers from the current working tree immediately before answering.
Treat them as navigation aids and pair them with durable symbol names. Never invent
a line range or claim a dynamic edge is verified when only inferred. If source
access, generated code, reflection, or runtime configuration prevents exact
navigation, say what is known and mark the unresolved hop explicitly.

If a code region is complex, add a concise localized `Algorithm core` explanation
before the code-navigation section. Translate the heading when Chinese is selected.
Explain only what aids reading:

- the problem being solved and input/output;
- the central invariant or data structure;
- the main steps and decisive branches;
- noteworthy complexity, concurrency, caching, retry, or consistency behavior.

Avoid pasting large source fragments. Point to the smallest useful line ranges and
let the user inspect the implementation in context. Update the evidence map when
the investigation produces durable architectural knowledge.

## Work Breadth First

Build the map in widening passes. Persist useful findings after each pass.

### Pass 1: Establish the repository silhouette

- Inventory top-level directories and a shallow second level.
- Read manifests, workspace definitions, build files, main documentation, example
  invocations, deployment descriptors, and test configuration.
- Identify languages, executables, libraries, services, packages, generated code,
  vendored code, schemas, and infrastructure.
- Locate likely entry points with filenames, manifest declarations, framework
  conventions, CLI registrations, route tables, or exported APIs.
- Separate evidence from inference. Mark speculative boundaries explicitly.

### Pass 2: Map modules and responsibilities

- Sample representative files from each important module.
- Describe why each directory exists, what it owns, and what it deliberately does
  not own.
- Map dependencies between modules, including shared types, configuration,
  persistence, network boundaries, events, and code generation.
- Identify stable interfaces and likely implementation seams.
- Note tests that reveal intended behavior or architectural contracts.

### Pass 3: Resolve the core architecture

- Read the files needed to validate important boundaries and dependency directions.
- Map core algorithms and product features from directory responsibility down to
  file and symbol responsibility.
- Record both `A calls B` and the evidence that establishes the relationship.
- Distinguish compile-time dependency, construction/wiring, runtime call, data
  movement, and asynchronous/event relationships.
- Update `archtectures.md` with the clearest current model, not a diary of discovery.

Do not enumerate every file by default. Cover all important regions broadly, then
read deeply where criticality, uncertainty, or the user's focus justifies it.

## Maintain the Evidence Map

Update `.teachme/code-map.md` continuously. For every materially inspected file,
record:

- path and relevant symbols;
- localized reading status: `scanned`, `read`, `traced`, or `verified` in English,
  with consistent translations when Chinese is selected;
- responsibility and architectural role;
- important imports/dependencies and why they matter;
- known callers, callees, constructors, registrations, or implementations;
- types or data crossing its boundary;
- supporting tests and documentation;
- unresolved questions and confidence.

Use exact file paths and symbol names. Add line numbers only as navigation hints;
do not rely on them as durable identity. Prefer short factual entries over pasted
source. Never mark a file verified merely because its name looked relevant.

When the map grows, organize it by module and keep an index at the top. Search the
map before rereading a file.

## Work Depth First

Choose a core flow from user priority or architectural centrality. Typical choices
include startup, request handling, command execution, scheduling, persistence,
plugin loading, or the central algorithm.

Trace one flow end to end:

1. Identify the externally reachable entry and its preconditions.
2. Follow registration and construction before assuming a runtime implementation.
3. Trace calls, data transformations, state transitions, and ownership changes.
4. Expand meaningful branches: feature flags, dispatch, retries, errors,
   cancellation, concurrency, callbacks, events, and fallbacks.
5. Identify terminal states and observable side effects.
6. Verify uncertain edges using definitions, call sites, tests, or generated wiring.
7. Write the flow document before starting a different deep trace.

Draw Mermaid diagrams in Markdown. Include entry, decisions, loops or async
boundaries when relevant, and all meaningful exits. Keep the overview diagram
readable; split a dense subflow into a linked diagram rather than producing one
unusable graph.

## Trace Types and Configuration on Demand

When the user requests fine-grained type flow, add a dedicated section or document.
Trace the actual lifecycle rather than listing declarations:

- default creation;
- option or builder application order;
- validation and normalization;
- coarse and fine-grained overrides;
- storage and propagation;
- interface-to-concrete binding;
- factories, dependency injection, registries, or generated wiring;
- runtime reads and behavioral effects;
- error and fallback behavior.

For cases such as `options` or a logger interface, name the defining type, every
relevant constructor or mutator, the concrete implementation selected, where it is
injected, and where methods are invoked. Use a sequence, flowchart, or class-style
diagram according to the relationship being explained.

## Keep the Architecture Document Useful

Make `archtectures.md` a teaching document. Prefer this progression:

1. project purpose and runtime shape;
2. architecture overview diagram;
3. directory and module responsibilities;
4. entry points and lifecycle;
5. dependency and call relationships;
6. core features and algorithms;
7. links to deep flow documents;
8. verified facts, inferred claims, and open questions;
9. suggested reading order for a human.

Explain terminology at first use. Connect each conceptual claim to paths and
symbols. State confidence when evidence is incomplete. Do not turn the document
into a raw file tree or repeat the evidence map verbatim.

## Checkpoint Often

Before context pressure, at the end of a meaningful unit, or before stopping:

- update completed breadth passes and deep flows;
- record the exact next files or symbols to inspect and why;
- save unanswered questions and competing hypotheses;
- record changed/unverified areas;
- update artifact links and the source revision;
- ensure the main document does not claim more coverage than the evidence map.

Make the next action executable by a fresh session. Avoid vague notes such as
“continue reading core code.”

## Validate the Result

- Confirm every important diagram edge has source evidence.
- Confirm directory responsibilities agree with actual imports and registrations.
- Confirm each deep flow has an entry, meaningful branches, error paths, and exits.
- Confirm interface implementations are instantiated or registered in the traced
  runtime, not merely present in the repository.
- Confirm links and Mermaid syntax are plausible.
- Confirm every reader-facing artifact consistently uses the user's selected
  documentation language except exact technical tokens, preserved source
  quotations, and syntax that cannot be translated.
- Report coverage, confidence, and remaining blind spots to the user.

If the repository is too large for full coverage, deliver a truthful high-value
map and a prioritized continuation queue. Never equate file-count coverage with
understanding.
