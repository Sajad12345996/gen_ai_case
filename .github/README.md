# Copilot customizations in this repository

This folder contains workspace-level GitHub Copilot customizations for this project.

## What is included

- `copilot-instructions.md`: repository-wide guidance applied automatically
- `instructions/`: path-specific guidance for backend, frontend, and docs
- `agents/`: custom agents for architecture, implementation, and documentation tasks
- `prompts/`: reusable slash prompts for common tasks
- `skills/`: reusable multi-step skills that also appear in the `/` menu

## How to use

### Slash prompts

Type `/` in chat and pick one of these prompt names:

- `/docs-sync`
- `/validate-readme`
- `/mermaid-architecture`
- `/case-study-update`

### Slash skills

These also appear in the `/` menu:

- `/demo-validation`
- `/doc-consistency`

### Custom agents

Switch to one of these agents from the chat agent picker:

- `solution-architect`
- `implementation-engineer`
- `documentation-editor`

## Notes

- Prompt files and skills are best for repeatable workflows.
- Custom agents are best when you want a persistent persona or role.
- Repository and path-specific instruction files are applied automatically when relevant.