---
name: mermaid-architecture
description: Draft or refresh a Mermaid diagram for the app architecture or request flow.
agent: documentation-editor
argument-hint: "Describe the diagram you want, for example system architecture or /ask request flow"
---

Inspect the current code and docs, especially:

- [backend/main.py](../../backend/main.py)
- [frontend/app.py](../../frontend/app.py)
- [ARCHITECTURE.md](../../ARCHITECTURE.md)
- [README.md](../../README.md)

Create a Mermaid diagram that reflects the current implementation.

Requirements:

1. Prefer a simple, readable Mermaid flowchart or sequence diagram.
2. Match the current backend behavior, including routing, query execution, and answer synthesis when relevant.
3. If the user asked for a document update, patch the relevant Markdown file.
4. If the user only asked for a draft, return the Mermaid block and a short explanation.

Requested diagram:

${input:diagramRequest:System architecture, request flow, or another diagram target}