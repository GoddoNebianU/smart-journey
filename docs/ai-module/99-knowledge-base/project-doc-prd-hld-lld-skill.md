---
name: project-doc-prd-hld-lld
description: Use when writing or refactoring project documents into a concise PRD/HLD/LLD/Journal structure with a clear long-term task thread for handoff.
---

# Project Document PRD/HLD/LLD Skill

Use this skill when writing project documents that must be concise, readable, and easy for later developers to continue.

## Core Rule

Separate documents by responsibility:

- PRD / requirements: what the project or module must accomplish.
- Technical selection: why these technologies fit the confirmed requirements.
- HLD: system architecture, module boundaries, data flow.
- LLD: concrete interfaces, contracts, classes, files, error handling.
- Plan / tracker: current stage, task status, next actions, DoD.
- Journal: what changed, what was verified, what is blocked.

Do not put architecture diagrams, code structure, class interfaces, or implementation details into requirements.

## Requirements Document Pattern

Keep requirements short. Prefer this structure:

```md
# PRD: <module name>

> Status:
> Last updated:
> Target readers:

## 1. Current Stage

## 2. Background

## 3. Goal

## 4. Non-goals

## 5. Functional Requirements

## 6. Requirement Boundaries

## 7. Success Criteria

## 8. Open Questions
```

## Technical Selection Pattern

Technical selection starts only after requirements are clear. Keep it decision-oriented:

```md
# Technical Selection: <module name>

## 1. Selection Principles

## 2. Decision Summary

## 3. Key Decisions

## 4. Risks

## 5. Open Questions
```

Each decision should say:

- Requirement it supports.
- Selected option.
- Why it fits.
- Why alternatives are not first choice.

## HLD Pattern

HLD explains architecture, not low-level code:

```md
# HLD: <module name>

## 1. Goal and Scope

## 2. Overall Architecture

## 3. Module Boundaries

## 4. Key Flows

## 5. HLD to LLD Mapping
```

## LLD Pattern

LLD may discuss code-level structure:

```md
# LLD: <module name>

## 1. Responsibility

## 2. Inputs and Outputs

## 3. Interfaces / Contracts

## 4. Data Structures

## 5. Error Handling

## 6. Tests
```

## Journal Pattern

Journal is append-only and brief:

- What changed.
- What was verified.
- What decision was made.
- What is blocked.
- What is next.

Avoid chat transcripts and long explanations.
