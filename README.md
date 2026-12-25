# opensubos

Environments and runs: what a program finds, how strong its boundary is, what becomes of what it changed, and how the
programs that make, fill and use an environment talk to each other.

A standard of [OpenLifa](https://github.com/openlifa). The specification; its conformance cases are in the ledgers of the
implementations.

[![CI](https://github.com/openlifa/opensubos/actions/workflows/ci.yml/badge.svg?event=pull_request)](https://github.com/openlifa/opensubos/actions/workflows/ci.yml)
[![spec](https://img.shields.io/badge/spec-0.1%20draft-blue)](SPEC.md)
[![code](https://img.shields.io/badge/code-Apache--2.0-green)](LICENSE)
[![text](https://img.shields.io/badge/text-CC%20BY--SA%204.0-lightgrey)](LICENSE-SPEC)

```toml
like = "confined"                              # an environment as data (chapter 16)

[has]
files   = [{ at = "~/notes" }, { at = "~/out", write = true }]
connect = ["packages", "api.example.org"]
tools   = ["xim:git"]

[bounds]
memory = "8G"
```

| Chapters of [SPEC.md](SPEC.md) | What they hold |
|---|---|
| 1 to 5 | the model, the instance and its directory, the content table, policy and intent |
| 6 to 12 | the interfaces between a package manager and an environment, formats, the root, scope, records, variables |
| 13 to 15 | light environments, result records, the `machine` level |
| 16, 17 | an environment as data; a run |

## What it is not

- Not an implementation: [subos](https://github.com/luban-os/subos) (chapter 16),
  [luban](https://github.com/luban-os/luban) (chapter 17), [base](https://github.com/luban-os/base) and
  [xlings](https://github.com/openxlings/xlings) (the others) are.
- Not a kernel's interface: how a boundary is held is the implementation's, which has to say what it cannot hold.

## Build and test

```bash
python3 tools/check_spec.py SPEC.md      # every must names its case
```

## License

The specification's text is [CC BY-SA 4.0](LICENSE-SPEC), code [Apache-2.0](LICENSE).
