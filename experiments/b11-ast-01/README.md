# Finite B11 migrated typed AST carrier /0.1

A distinct recursive typed-constructor migration of the reviewed synthetic B11 canonical checkpoint, not historical Candidate C or a general AST semantic standard. It carries named Role subtrees, explicit Ref/Literal/Origin, nested Arguments, Readings and RefSet, with header + eight meaningful ordered TurnBlocks.

The [grammar](AST-SPECIFICATION.md) was fixed before independent author and adapter. The [actual authored tree](author-ast.json) contains 733 unique AST nodes: 37 object constructors, 38 fact constructors, eight nested reading constructors; 27 structural metadata nodes and 706 record subtree nodes. The [independent review](author-ast-review.md) and [one-way author script](author_ast.py) establish an authored migration from the pinned reviewed canonical fixture, not the graph/DRT adapters or blind model inference.

Preimplementation freeze `394501495659d874df7fe6650a4b57a5deb76141`: authored tree SHA-256 `1d49e7bbac0f522c4c7b8a09a2dd21503123367ae7476ad5547f90d8ca3c2c0d`, nine independent exact subtree/path trace targets and 79 exact mutation controls SHA-256 `b85a69b4011dd660f5f7e4ba942d76e905f2f6b84ecb1dd4a0012037379083dd`. No author or frozen expectation edited after code.

## Run locally

```sh
python experiments/b11-ast-01/ast_cli.py check < experiments/b11-ast-01/author-ast.json
python experiments/b11-ast-01/ast_cli.py project < experiments/b11-ast-01/author-ast.json
python -m unittest discover -s experiments/b11-ast-01 -v
```

[Actual projection bundle](actual-projection-bundle.json), SHA-256 `1093a4510931c303cc6baaeb92984ecdff05d2b78d64328980fc42dc46d97b06`, is measured output, not gold. Every 733 AST node is consumed exactly once, with 75 exact local record traces, actual JSON Pointer paths, subtree/target/source ID sets and ordered block structure trace. All nine independent selected traces match including nested readings. Full normalized 37 objects/38 facts/37 origins equals the separately frozen reviewed source fixture. Projection consumes actual typed children only; test disables gold loading entirely and projection remains exact. Canonical validator separately rejects missing or changed records.

All 79 frozen controls matched on first implementation run: 2 accepted (including local-ID rename and reordering explicitly unordered siblings), 77 rejected at expected stages (39 canonical completeness,15 mapping,7 structural,5 identity,5 canonical roles,4 chain,2 canonical source). All seven focused test groups passed. Meaningful block order is mandatory, local-ID/path changes alter trace binding, wrong valid role/source actual projection is not repaired, missing facts are not inferred. No scientific truth, authority, historical candidate conformance, broad semantic superiority or ranking is established.