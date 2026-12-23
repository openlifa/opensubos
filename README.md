# opensubos

What a SubOS is and how the programs that make, fill and run one talk to each other: the instance and its
directory, the content table, policy and intent, the interfaces between a package manager and an environment
(A, B, C), the format table, the root format, scope, records, declarations, variables, light environments, result
records, the `machine` level, the definition of an environment as data, and a run.

The specification is [`SPEC.md`](SPEC.md) (version 0.1, draft). Its clauses name the conformance case that covers
each **must**; the cases are in the implementations' requirement ledgers until a conformance package is published
here.

Implementations: Luban OS's base (`luban-os/base`, `luban.subos`), subos (`luban-os/subos`, chapter 16), xlings
(`openxlings/xlings`) and Luban (`luban-os/luban`, chapter 17 in its `run/`).

The text is under [`LICENSE-SPEC`](LICENSE-SPEC); code, when there is some, under [`LICENSE`](LICENSE).
