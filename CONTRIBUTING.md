# Contributing Guide

Thank you for your interest in contributing to **Optimus Prime**.

Although this project is currently under private development, this document establishes the engineering standards and development workflow that every future contribution should follow.

The objective is to maintain a clean, consistent, and professional codebase throughout the lifetime of the project.

---

# Guiding Principles

Every contribution should improve the project in one or more of the following areas:

* Functionality
* Maintainability
* Readability
* Reliability
* Performance
* Documentation
* Testing
* Developer Experience

Every commit should leave the repository in a better state than before.

---

# Engineering Philosophy

Before implementing a solution, ask the following questions:

* Is it simple?
* Is it maintainable?
* Is it testable?
* Is it documented?
* Does it follow the existing architecture?
* Will another engineer understand it six months from now?

If the answer to any of these questions is **No**, reconsider the implementation.

---

# Development Workflow

Every feature should follow the same development lifecycle.

```text
Planning
    │
    ▼
Architecture
    │
    ▼
Implementation
    │
    ▼
Testing
    │
    ▼
Documentation
    │
    ▼
Code Review
    │
    ▼
Merge
```

No feature is considered complete until every stage has been completed.

---

# Branch Strategy

The project follows a simple branching strategy.

```text
main
│
├── feature/*
├── fix/*
├── docs/*
├── refactor/*
├── test/*
└── chore/*
```

Examples

```text
feature/browser-engine
feature/report-generator

fix/retry-timeout

docs/update-roadmap

refactor/config-system

test/monitoring-engine

chore/dependency-update
```

The `main` branch should always remain stable.

---

# Commit Message Convention

The project follows the **Conventional Commits** specification.

Examples

```text
feat(monitor): add website response time tracking

fix(config): handle missing configuration file

docs(readme): update installation guide

test(browser): add screenshot integration tests

refactor(report): simplify report generation

chore(deps): update project dependencies
```

Commit messages should describe **why** a change was made, not just **what** changed.

---

# Coding Standards

Every contribution should follow these principles.

## Code Style

* Prefer readability over cleverness.
* Keep functions focused on a single responsibility.
* Avoid unnecessary complexity.
* Use meaningful variable and function names.
* Keep modules cohesive.

---

## Type Hints

All new functions should include type hints whenever practical.

Example

```python
def monitor(url: str) -> bool:
    ...
```

---

## Docstrings

Public functions, classes, and modules should include descriptive docstrings.

Documentation should explain intent rather than restating the code.

---

## Logging

Avoid using `print()` for application diagnostics.

Application events should use the project's logging system.

---

## Error Handling

Handle expected exceptions gracefully.

Avoid broad exception handling such as:

```python
except Exception:
```

unless there is a well-documented reason.

---

# Testing Requirements

Every new feature should be accompanied by appropriate tests.

Testing may include:

* Unit Tests
* Integration Tests
* End-to-End Tests

Untested features should not be considered complete.

---

# Documentation Requirements

Documentation evolves together with the software.

Whenever a significant feature is introduced, review whether the following documents require updates:

* README.md
* CHANGELOG.md
* ROADMAP.md
* ARCHITECTURE.md
* PROJECT_PHILOSOPHY.md

Documentation is considered part of the implementation.

---

# Pull Requests

Every pull request should clearly explain:

* Purpose of the change
* Design decisions
* Testing performed
* Related issues (if applicable)
* Documentation updates

Large pull requests should be avoided whenever possible.

Smaller, focused changes are easier to review and maintain.

---

# Code Review Checklist

Before merging any contribution, verify:

* Architecture remains consistent.
* Code follows project conventions.
* Tests pass.
* Documentation is updated.
* Logging is appropriate.
* Error handling is sufficient.
* No unnecessary complexity has been introduced.

---

# Versioning

This project follows Semantic Versioning (SemVer).

```text
MAJOR.MINOR.PATCH
```

Releases represent engineering milestones rather than time-based milestones.

---

# Repository Standards

The project values:

* Clean Architecture
* Modular Design
* Meaningful Git History
* Professional Documentation
* Continuous Refactoring
* Continuous Improvement

Technical debt should be minimized whenever possible.

---

# Communication

Engineering discussions should prioritize technical reasoning over personal preference.

When proposing changes, explain:

* Why the change is needed.
* Alternatives considered.
* Trade-offs involved.
* Long-term impact on the project.

Good engineering decisions are based on evidence rather than opinion.

---

# Final Thought

Software is built one commit at a time.

Every contribution should make Optimus Prime easier to understand, easier to maintain, and more valuable than it was before.
