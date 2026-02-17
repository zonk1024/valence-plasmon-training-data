# valence-plasmon-training-data

Public training data for [Plasmon](https://github.com/zonk1024/valence-plasmon) — the NL↔triples transduction layer for Valence.

## Structure

```
data/
  decompose/   # NL → triples
  compose/     # triples → NL
  query/       # NL → graph operation plans
  validation/  # held-out eval sets
```

## Format

JSONL with `input` and `output` fields. Task prefix in input: `[DECOMPOSE]`, `[COMPOSE]`, or `[QUERY]`.

Separator between input/output context: `---`

## Stats

- **4,401 examples** (23 files)
- Decompose: 2,488 | Compose: 953 | Query: 880 | Validation: 80

## License

Apache 2.0
