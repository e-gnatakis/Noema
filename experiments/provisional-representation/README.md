# Provisional Representation Experiment 0.1

**Status:** Experimental data-model prototype. Not a cognitive model, a theory of thought, or a stable NOEMA specification.

## Question

Can NOEMA preserve a participant-supplied distinction or representation before the participant has a settled lexical label for it?

This experiment addresses a design risk: requiring every meaningful contribution to arrive as a fully named concept or a well-formed sentence. It does not assume that an unarticulated thought is a particular kind of hidden object. The system can record only what a participant or interface explicitly supplies.

## Scope

The prototype models a `ProvisionalRepresentation` with:
- participant and artifact identifiers;
- revision and optional parent revision;
- an articulation state: unnamed, tentative, or articulated;
- optional distinctions and relations;
- zero or more representation forms tagged by modality;
- an optional provisional label and uncertainty note.

An unnamed record may contain a distinction, a diagram-like string, or relations without having a lexical label. A later revision can add or change a label while retaining a link to an earlier revision.

## Hypothesis

A representation system that permits unnamed and tentative records can preserve useful distinctions that a label-first model would reject, without forcing the system to pretend it knows what the participant meant.

## Reproduce

From the repository root:

```sh
PYTHONPATH=experiments/provisional-representation python -m unittest discover -s experiments/provisional-representation -p 'test_*.py' -v
```

The tests cover unnamed records, non-text modality tags, cyclic relations, revision ancestry, and invalid states.

## What this does not demonstrate

- It does not prove that thought exists before language.
- It does not inspect private mental states or model consciousness.
- It does not show that a circular notation changes physical reality or improves reasoning.
- Modality payloads are currently simple strings; there is no image, audio, gesture, or mathematical renderer.
- It does not yet define semantic identity across revisions, branching, contradiction handling, privacy enforcement, or persistence.

## Next experiments

1. **Frame comparison:** encode the same small relational situation as a sequence, a directed graph, and a cycle; compare which queries each representation makes explicit and what information is lost on translation.
2. **Articulation progression:** ask independent participants to move from an unnamed distinction to a tentative expression and then a stable label; record what changes, not merely whether a label appears.
3. **Translation loss:** translate between text, graph, and mathematical forms and identify preserved, omitted, and newly introduced relations.
4. **Adversarial interpretation:** have a second participant interpret the artifact without access to the creator's later explanation; measure ambiguity and disagreement.

The experiment should be judged by observable preservation, reconstruction, and task performance—not by claims that a representation unlocks an objectively new kind of thought.
