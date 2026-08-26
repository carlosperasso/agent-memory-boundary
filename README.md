# Agent Memory Boundary

[English](README.md) | [Español](README.es.md)

A small policy layer that classifies candidate memories and decides whether they may be persisted, kept only for the session, require confirmation, or must not be stored.

## What it does

- Separates session facts, temporary facts, user preferences, and sensitive content.
- Supports expiration and subject-level deletion.
- Produces explicit storage decisions before memory is written.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
agent-memory-boundary "Remember that I prefer written reports" --explicit-persist
```

## Example

```text
Classification: preference
Decision: PERSIST
Expires: none
```

## Design

The project exposes a deterministic Python core and a small command-line interface. It has no mandatory external services and can be extended through adapters without changing its decision logic.

## Limitations

- Pattern detection is conservative and not a complete personal-data classifier.
- Persistent stores should add encryption and access control.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Author

Carlos Perasso

## License

MIT
