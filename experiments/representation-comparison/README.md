# Representation Comparison Experiment 0.1

**Status:** Experimental serialization/reconstruction benchmark. It is not a cognitive experiment and does not measure human or AI reasoning ability.

## Research question

When the same directed relational structure is represented sequentially, as an adjacency graph, as a cycle with chords, or in a mathematical set notation, what information is preserved by each encoding and decoder?

## Controlled object

The prototype uses a small directed graph with four nodes, a directed ring, and one additional chord. Every encoding represents the same node set and the same directed edge set. The decoders reconstruct a canonical structure so the results can be compared without relying on visual appearance.

## Representations

- **Sequential:** one relation assertion per line.
- **Graph:** one adjacency row per node.
- **Cyclic:** an explicitly ordered directed ring plus separately listed chords.
- **Mathematical:** a vertex set and a binary relation set.

The cyclic form is deliberately specialised. It requires a cycle order and cannot represent arbitrary structures without extending the notation. That restriction is part of the experiment, not an implementation accident.

## Reproduce

From the repository root:

```sh
python experiments/representation-comparison/test_prototype.py -v
```

## Current measurable result

The unit tests verify exact round-trip reconstruction for the shared fixture and reject several malformed or under-specified inputs. This establishes only that these four encoders/decoders can preserve this particular structure under their stated constraints.

It does **not** establish:
- that one notation is easier to learn, read, remember, or reason with;
- that circular notation changes cognition or access to physical reality;
- that the encodings are equally expressive for arbitrary structures;
- that character count is a valid proxy for cognitive effort;
- that this toy fixture generalises to natural language or real computational tasks.

## Next controlled study

A human/agent task study should use multiple graph families and matched information, randomise notation order, counterbalance training, and measure:
- reconstruction accuracy;
- query-answer accuracy for relation, path, cycle, and reachability questions;
- response time;
- confidence calibration;
- errors introduced during translation;
- learning effects across repeated exposure.

Participants should receive equivalent training and the same task set. Report individual and aggregate results, including null or negative findings. Any AI evaluation must record model/version, prompt, decoding settings, and run count.

## Design implication to keep open

Different forms may expose different structural affordances, but no form should be assumed universally superior. NOEMA may eventually need explicit, inspectable transformations between representations, with loss and ambiguity reported rather than silently erased.
