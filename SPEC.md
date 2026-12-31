# opensubos Specification, version 0.1 (draft)

> Status: draft. Owner: OpenLifa (`openlifa/opensubos`). Implementations: Luban OS's base (`luban.subos`, the
> instance model, the root format and the sandbox), xlings (interface A, the content table, scope and records),
> Luban (interface B, the presenters, chapter 17) and subos (`luban.subos-core`, chapter 16). The specification names no implementation; this paragraph is not part of it.

## 0. How to read this

- Clauses are numbered `<chapter>.<n>` and use **must**, **must not** and **may**. Explanatory text is set apart
  from clauses and binds nothing.
- Every **must** names the conformance case that covers it, in brackets; the ID is the one in the requirement
  ledger. A **must** without a case does not pass review.
- An optional part is a named capability (opencaps). An implementation states which it provides; a user decides by
  capability, never by version or platform.
- Every format two programs read carries a `schema`. A reader that meets a newer one refuses and names what to
  upgrade; "could not read" is never "empty".
- The specification names no implementation. Back ends, runners and formats are rows of tables whose shape is
  specified here.

## 1. Model

1.1 A **SubOS** is an environment: content, a view of it, and a kernel it runs on.

| Dimension | Values | Who answers |
|---|---|---|
| content | the workspace (which packages and versions), variables, policy, identity, user data | the content's owner (a package manager for packages and variables; the environment's owner for the rest) |
| view (level) | `overlay`, `sandbox`, `root`, `machine` | the environment's owner |
| kernel | the host's own, or another one in a machine | the environment's owner |

1.2 **Conformance levels.** An implementation conforms to one or more levels; each level has its group of cases.

| Level | A process sees | Mechanism |
|---|---|---|
| `overlay` | the host, plus this environment's program names and variables | a table of program names (shims) |
| `sandbox` | only the granted directories and network | a confined process tree (chapter 13) |
| `root` | its own root: a generation of `/usr`, `/etc`, an identity | a root and a session |
| `machine` | another kernel | a machine (chapter 15) |

1.3 An instance declares its **kind** when it is made: `view` (levels `overlay` and `sandbox`) or `rootfs` (it can
be presented as `/`: levels `root` and `machine`). [ROOT-ROLE-TABLE]

1.4 A **role** is a fact of the running machine: the instance that is `/` now is the `host`; the ones the boot
configuration names are `boot entries`. Every operation on an instance (enter, remove, policy, packages, copy,
boot, export, rollback) must be decided by one table of operation × kind × role, which gives a reason and the
command to run instead when it refuses. [ROOT-ROLE-TABLE]

1.5 **VIEW-KERNEL-EQ.** The same content declaration must give the same root view on every kernel an implementation
supports. [VIEW-KERNEL-EQ]

## 2. The instance directory

2.1 An instance has two directories in its home: its own, `<home>/subos/<name>/`, and its configuration's,
`<home>/config/subos/<name>/`. A program started in the instance must not be able to write the second: it says how the
instance is held. Their files belong either to the content's side or to the environment's side:

| File | Directory | Side | Schema |
|---|---|---|---|
| `xlings.toml` (optional) | own | declaration (a person) | chapter 11 |
| `.xlings.json` | own | content: selections and records | chapter 10 |
| `content/` | own | content: the generations of its table | 3.5 |
| `usr`, `etc` | own | content: what its packages place into the system | |
| `root`, `root.gen/`, `rootfs/`, `generations/` | own | environment: a root's generations and its tree (kind `rootfs`) | 8.4 |
| `instance.json` | configuration's | environment: kind, presenter, creation facts | `schema` |
| `policy.json` | configuration's | environment: the policy | chapter 4 |

2.2 Each side writes only its own files. A reader of the other side's file must refuse a newer `schema` and name the
program to upgrade. [SHARED-FORMAT-SCHEMA]

2.3 An instance's user data (its home) is the user's: only a confirmed deletion of the instance removes it; derived
state (payloads, shims, generations, registrations) may be rebuilt by any flow. [SUBOS-USERDATA-DELETE]

2.4 `instance.json` names the **presenter**: `overlay` (the content owner writes shims itself) or the name of a
presenter a package declares (chapter 6, interface B). The record must not contain a command. [PRESENTER-BY-NAME]

2.5 `instance.json` names in `enters` who starts programs in the instance. `"enters": "owner"` says that its owner
does, by means of its own: whoever changes its content must not ask whether it could enter it, and must answer a request
to do so with the owner's command. Without the key it is the content's side; any other value must be refused.
[SUBOS-ENTERED-BY]

## 3. The content table

3.1 The **content table** of a scope is a versioned map from logical paths to payloads, plus variables, composed by
one function from the scope's chain (chapter 9). Each entry carries its **origin**: the layer, the file and the
key. [SCOPE-PIN-PRECEDENCE]

3.2 Entries:

| Entry | Fields |
|---|---|
| program | `name`, `identity` (chapter 10), `file` (relative to the payload root), `format`, `runner` (chapter 7) |
| library, header, file | `identity`, `src` (relative to the payload root), `dst` (relative to the root: `usr/`, `etc/` or `share/`) |
| variable | `name`, `op` (`set`, `prepend`), `value`, `source` (`user`, `package`) |

3.3 A **generation** is a content table with an integer number that only rises: the next one is after every generation
there is, not after the one in effect. A generation must not change once it is written. A presenter is given a generation;
a failed presentation must leave the previous generation in effect. [PRESENT-KEEPS-PREVIOUS]

3.4 Derived state (shims, a root's `/usr`, cached tables) must not take part in deciding what is in effect; it may
be rebuilt from declarations, selections and the store at any time. [DERIVED-REBUILD]

3.5 **The file.** A generation is one JSON object. Of an instance that is no root it is kept in the instance directory as
`content/<generation>.json`, and `content/current` holds the number in effect: the one the next change starts from. Of a
root it is one of the generation's facts (8.7), and `root` says which is in effect; the two names above are written as well
for as long as readers of the earlier form are served. A file whose `schema` is not 1 must be refused. A reader must refuse a
table that it cannot present before anything is written, with everything that is wrong in it, and must leave alone a
field it does not know. [CONTENT-TABLE-FORMAT, PRESENT-IN-PROCESS]

| Field | Type | What it holds |
|---|---|---|
| `schema` | integer | 1 |
| `generation` | integer from 1 | the generation's number |
| `scope` | string | `home:<instance>` |
| `presenter` | string | the presenter the table was written for (2.4) |
| `programs` | object | by name, `version` and, where it is known, the payload's `path` |
| `workspace` | object | the scope's own record of its packages and their versions: what a restore of this generation writes back. It is the content owner's, and nobody else reads it |
| `facts` | object, may be absent | the rest of that record: what was configured, and on what it relied. Restored with `workspace`; the content owner's likewise |
| `links` | object | what a root's `/usr` is made of (below) |
| `view` | object, of a `rootfs` alone | what of the homes a process in the root sees (below) |

`links` has `programs` and `libraries`, lists of `{name, target}`; `payloads`, a list of the active packages' payload
roots, in order; `runtime`, a list of `{path, target}`; and `sysroot_usr`, `sysroot_lib` and `sysroot_share`, directories.
All of them must be there, empty where there is nothing. Of two that claim one name, the first of `programs`,
`libraries`, `payloads` and the directories is taken.

`view` has `schema` (1), `scope`, `instance`, `stage` (a directory for what is made while the view lasts), `skeleton` (the
directories every home has), `homes`, `mounts` (`{source, destination}`), `owner` (the scope it was planned for) and
`steps`, carried out in their order. Each step names its `home`:

| `op` | Its fields | What it does |
|---|---|---|
| `bind` | `source`, `destination` | shows a file or directory, for reading |
| `document` | `destination`, `value` | shows a file that holds `value` |
| `link` | `path`, `target` | a link in the home |
| `instance` | `destination` | the instance, with the generation in effect as its `/usr` |

3.6 Whether a generation can be presented must not depend on whether the instance can be entered there: what presenting
writes, the cache of the libraries a loader finds included, is written from the table. [PRESENT-IN-PROCESS, ROOT-LDCACHE]

## 4. Policy

4.1 A **policy** is what an environment's owner allows: a preset, overrides, rules and policy packages. Its input
and output are those of one decision function `decide(policy, operation) → allow | ask | deny`, with a reason.

4.2 The same `decide` must be used for the early answer inside an environment and for the verdict outside it; the
outside verdict is the one that counts. [BROKER-SAME-DECIDE]

4.3 Policy belongs to the `sandbox`, `root` and `machine` levels. An `overlay` implementation has no policy.

## 5. Intent

5.1 An **intent** is what a confined process tree is asked to be, before any back end decides how: the directories
it may read and write (each a source, a name inside and a mode — the shape of an openkal pre-open), whether it has
a network, which job it belongs to, which variables pass. A policy and a call are lowered to an intent by one
function; a back end turns an intent into its own plan and never reads the policy. [INTENT-EQ]

5.2 The lowering is a golden: the same policy and call give byte-identical intents on every host (the intent-eq
fixtures). [INTENT-EQ]

5.3 A grant that may not be given is a refusal in the intent, with its reason; the process tree is then not
started. [ENV-SANDBOX-UNAVAILABLE]

## 6. Interfaces A, B, C

| Interface | Direction | Content |
|---|---|---|
| A packages | the environment's owner calls the content owner | install a plan into a scope; remove; query; preview; the scope's content table |
| B presentation | the content owner calls the scope's owner | a new generation of the content table, to be made what processes see |
| C delegation | a program inside an environment calls outside | an operation it cannot do, with its argv and three streams, judged by the environment's policy |

6.1 **Interface A** is NDJSON over standard streams (the transport of xlings' interface specification, `docs/specs/interface-ndjson-v1.md` §2 to §6).
Every capability takes a `Scope` (chapter 9) and declares in its `outputSchema` the record kinds it emits
(chapter 14). [CAPABILITY-RECORD-CONTRACT]

6.2 **Interface B.** The content owner writes and numbers the generation, then runs the presenter and waits for it.
A presenter is a short process; it must not call interface A (the caller of A is waiting on this change).
[PRESENT-KEEPS-PREVIOUS]

6.3 A presenter's command comes only from an installed package's declaration:
`presents = { <name> = { command = { "${program}", "__present", "${scope}" } } }`. A project's scope is always
`overlay`; another presenter is valid only for an instance inside the home. [PRESENTER-BY-NAME]

6.4 **Interface C.** An environment gives the programs it starts the local endpoint of its broker in one variable.
Without that variable the program is on the host. A request is the argv and the three streams; the answer is an
exit code. A request waiting for the owner's approval exits 75 with its id; a refusal exits 13. [BROKER-SAME-DECIDE]

6.5 **Versions.** Both directions state what they provide and need as opencaps capabilities and compare them in
the handshake; an unmet need names the side to upgrade. [CAPS-HANDSHAKE]

## 7. The format table

7.1 A **program format** is the name of a startable file's format. `native` and `ok` are built-in rows; other
formats are strings a package introduces by declaring that it runs them (`runs`).

7.2 Every platform's native format has a full name `<system>-<architecture>` (`linux-x86_64`, `macos-arm64`,
`windows-x86_64`); `native` is an alias of the full name of the kernel the environment runs on. [FORMAT-FULL-NAME]

7.3 A **runner** is a program that starts a format, with a command template. The table maps a format to its default
runner and is layered along the scope's chain. [RUNNER-SCOPE-CONFIG]

7.4 Resolution is one function: an exact runner version is that version; otherwise the scope's configured runner
for the format, else the built-in row, else the active version of the program in the scope that declares it runs
the format; a candidate that does not meet the program's condition is replaced by the highest installed version
that does, or the run fails as "needs install". [RUNNER-RESOLVE]

7.5 An environment's format table decides which formats it starts natively (a system may register `ok` with its
kernel). [FORMAT-NATIVE-REGISTER]

7.6 A runner is itself a program of a format, which its row states (`on`). Where that is not one the environment starts,
a runner for it is needed in turn, so a program is started by a **chain** of runners that ends in a format the
environment starts. The shortest chain must be taken; of chains of one length, one that needs no other kernel. A kernel
in a machine is a runner as well (chapter 16's `kernel`), whose own format is `ok`. [RUNNER-CHAIN]

7.7 The chain changes nothing of what the program is: it is recorded and shown as the program's, and the chain beside
it, for whoever asks. Where a link of it is missing, the start is refused with the package that has it. [RUNNER-SHOWN]

## 8. The root format

8.1 A root (kind `rootfs`) has `/usr` as the mount point of a generation, recorded in `etc/xlings/usr`
(opencaps `root-layout` level 2).

8.2 `/etc` is the root's own; the files a root needs to boot are written by rules of this chapter (`passwd`,
`group`, `hosts`, the loader cache) and checked by one function. [ROOT-CHECK]

8.3 `boot.json` names the default, fallback and trial boot entries; it has a `schema`. [ROOT-BOOT-JSON]

8.4 **What a presentation leaves** in the instance directory is all that whoever enters the root needs: [ROOT-GEN-ATOMIC]

| Name | What it is |
|---|---|
| `root` | a link to `root.gen/<n>`, the root's generation in effect |
| `root.gen/<n>/usr` | what `/usr` is in it |
| `root.gen/<n>/mounts.tsv` | the directories a package has whole: for each a line with `usr/<directory>`, a tab, and the directory that is shown there, by its path in the root. Absent where there is none |
| `root.gen/<n>/generation.json` | `number`, `created`, `reason`, `links` (how many) and `conflicts` |
| `root.gen/.<n>/` | the facts the generation was made from (8.7) |
| `root.gen/.<n>-prepared/` | a view that is whole and has not been in effect (8.8) |
| `root.gen/.files/` | files of the views, named by their content (8.9) |
| `rootfs/` | `/`: what is the root's own, with `/usr` as a mount point |
| `generations/<n>.content.json` | of a root made by the earlier form, `content`: the generation of the content table that the root's generation `n` was made from |

A directory `root.gen/<n>` holds the names of this table and no other: a reader may refuse one that has more.

Two of them say how far a root has come: where `rootfs/` is, a system has been made; where `root` leads to a
`root.gen/<n>` that has its `usr`, there is a generation to enter. A reader must go by these and not by the instance's
record, which says what the instance is and not how far it has been made.

8.5 A generation of a root must not change once `root` can lead to it. A reader must follow `root` once and use the
directory it led to for as long as it reads. `root` is replaced in one step, by the presenter, and by an owner that
enters the root itself (2.5) when it goes back to an earlier generation; nobody else may write it. [ROOT-GEN-ATOMIC]

8.6 **A generation has one number**, the root's, which its content table has too. The next is after every number there is of
a view, of facts and of a content table, the prepared included. A root made by the earlier form has two counts, joined by
8.4's record; it is read by that record, and its next generation is of this form. [ROOT-GEN-ONE-NUMBER]

8.7 **The facts** of generation `n` are in `root.gen/.<n>/`:

| File | What it holds |
|---|---|
| `content.json` | the content table (chapter 3) |
| `packages.json` | the content owner's selection: which versions, and what was configured. The content owner's; nobody else reads it |
| `origin.json` | `base` (the generation it was made from, 0 for the first), `reason`, `asked_by` where another program asked for it, `of`, what the content owner declares it to be (the edition it is of), and `view`, the SHA-256 of the view's `generation.json` |

The content owner may keep more files there. Facts whose `view` is not the digest of the view of their number belong to
another one: a program of the earlier form took the number. The generation is then read as one of that form.
**The previous generation** is the `base` of the one in effect, not the number before it, which may have been given up or
never been in effect: going back several times goes on back. [ROOT-GEN-FACTS]

8.8 **A generation is prepared, then taken.** Preparing makes the facts and the view whole and leaves the one in effect,
the SubOS's declaration and what programs in the root find as they are. A prepared generation can be read, and a program
tried in it, by its directory. A change whose content table, selection, `of` and view are those of the one in effect makes
no generation. What a file of the view says of the home around the root (the home's other environments, the program that
keeps it) is no part of this comparison: another environment made beside a root is no change of it. Taking names the
generation that is expected to be in effect: where another one is, nothing
is changed and both numbers are answered. The generation taken is the one in effect afterwards: nothing may be made after
it by the same act. It gives the view its number and then replaces `root`, in one step each; what
follows from the generation (`/etc`, the names of commands, the files of the earlier form) can be done again, and whoever
next holds the instance does it where it was cut short. An earlier generation is taken in the same way. A prepared one is
no generation for a reader that lists numbers. [ROOT-GEN-PREPARED, ROOT-ROLLBACK]

8.9 **A view leads to nothing that changes.** A link of a view leads into a payload, or to a file kept by its content; it
must not lead into a directory of the instance that a later change writes. What the root's `/etc` has from its content is
found by way of `/usr`, the cache of the loader included, so that a program that is running in the root goes on reading the
generation it opened. [ROOT-VIEW-FIXED]

8.10 **Who keeps generations.** The one in effect and those marked as kept (`root.gen/kept.json`) must not be removed. Of an
instance its owner enters (2.5), the content's side removes only what is not whole: the owner alone knows what still runs in
one. A payload that a generation there is holds must not be removed from the store. [ROOT-GEN-KEPT]

## 9. Scope

9.1 A **scope** is a value:

```
Scope {
  id         home:<name> | project:<directory>
  declares   the person-written file (chapter 11): a project's root (required); a home layer (optional)
  state      the command-written directory: a home environment's subos/<name>/; a project's <p>/.xlings/
  base       the scope it stacks on, or none
  presenter  overlay, or a presenter's name (6.3)
}
```

9.2 A scope is resolved by one function from the command line, the process environment and the working directory,
in this order: an explicit scope (`--subos`, `-g`), the project, the process's active environment, the home's
active environment. [SCOPE-BASE]

9.3 A scope's **chain** is, top down: the project, its base, the home's global layer, the built-in defaults. The
content table, the format table and the variables are composed along it. [SCOPE-BASE]

9.4 Only the scope module opens a scope's files. [lint: scope paths]

9.5 **Facts.** Every implementation of every level must keep these for the scopes it presents:

| | Fact | Case |
|---|---|---|
| F1 | A writing command whose scope is not the one the shell is in says it first; every result record carries `scope` | `SCOPE-BASE` |
| F2 | A registration that does not resolve to a payload is not installed | `SCOPE-FOREIGN-RECORD` |
| F3 | "in the store" and "in the scope" are two facts; an install never ends on the first alone | `SCOPE-STORE-HIT-REGISTERS` |
| F4 | What is installed can be reached: every program name in the content table has an entry point the dispatch reads from the same table | `DOCTOR-SCOPE-REACH` |
| F5 | The exit code tells the truth: it comes from a check of the new content table against what was asked | `SCOPE-TXN-POSTCONDITION` |

(F6, "a word that looks like an option never becomes data", is the command-line library's.)

9.6 **Transaction.** A command that writes a scope must go through one function: the wanted end state; three
questions (in the store? registered in the scope? in effect?); the steps; a new generation and the presenter; the
check of the new table against the wanted state; the `scope_change` record. No write path returns 0 without the
check. [SCOPE-TXN-POSTCONDITION]

## 10. Records

10.1 A registration records an **identity** and paths **relative to the payload root**, never an absolute path or
a home-prefixed one:

```json
{ "package": "xim:mcpp", "version": "2026.12.7.2", "store": "home",
  "programs": { "mcpp": { "file": "bin/mcpp" } } }
```

10.2 An identity is resolved to a path by the store when the content table is composed; the path is not written
back. A registration another home wrote resolves here or is "not in this home's store", which is an ordinary
"needs install". [SCOPE-FOREIGN-RECORD]

10.3 The kinds of `store`:

| `store` | Identity | Path |
|---|---|---|
| `home` | namespace, package, version | this home's store; a payload taken from an upstream home is a link entry here and is `home` too |
| `system` | as `home` | the store of the system a user view borrows from (a Luban system's `/xlings`) |
| `external` | the absolute path itself | a host program a user registered (an alias outside any payload); it is valid only in the home that wrote it |

10.4 Reading an older record (a path): a path under one of this home's stores becomes that identity; a path the
store's directory shape identifies becomes that identity; anything else is "could not read", named with its fix.
[RECORD-IDENTITY-MIGRATION]

## 11. Declaration

11.1 A person declares an environment in `xlings.toml`. The file means the same at every layer; a declaration comes
before the selections of its layer. [SCOPE-PIN-PRECEDENCE]

11.2 Shared sections (each reader reads the same file):

| Section | Meaning | Read by |
|---|---|---|
| `base` | the scope this one stacks on: not written, `"none"`, or an environment's name | the content owner |
| `[workspace]` | targets and versions, optionally per platform | the content owner |
| `[vars]` | variables (chapter 12) | the content owner; presenters apply them |
| `[runners]` | the runner per format | the content owner |
| `[isolation]` | the intent of a confined environment (chapter 13) | the light-environment kit; presenters |

11.3 A section a reader does not know stops the commands acting on that scope, with the section named; it must not
be ignored. [SCOPE-LEGACY-FILE]

11.4 The content owner's own keys and the mapping of an older file are its own specification (xlings:
`docs/specs/xlings-toml.md`).

## 12. Variables

12.1 Variables are content. Two sources are kept apart: a package's `envs` (removed with the package) and a person's
`vars` for a scope. They are composed into the content table. [SCOPE-VARS]

12.2 For one name: `vars` (upper layer first) > the value already in the process > a package's `set`; `prepend`
joins in front. [SCOPE-VARS]

12.3 The presenter applies them: `overlay` when it dispatches a program; the other levels when they start a process
tree or a session. A declaration changes what runs only through an install. [SCOPE-VARS-PROJECT-INSTALL]

## 13. Light environments

13.1 An **environment** for this chapter is `{ content table, variables, intent }`, and its one operation is
`run(environment, argv, three streams) → exit code`: start a confined process tree and wait for it. The kit that
implements it knows neither packages nor machines. [ENV-SANDBOX-DECLARED]

13.2 Back ends are rows of a table behind one interface (SPI): the kernel abstraction's own confined spawn, external
programs, and what the surrounding environment already provides; a native back end is registered through the same
interface. The first row that can enforce the intent is used. [ENV-SANDBOX-DECLARED]

13.3 When no row can enforce the intent, the program must not start; the diagnostic names what is missing and how
to get it (`env.isolation_unavailable`). It must not run unconfined. [ENV-SANDBOX-UNAVAILABLE]

13.4 Already inside the environment, `run` adds no second layer. [ENV-LAYER-ONLY]

## 14. Result records

14.1 Every capability declares the record kinds it emits. Rendering events (`styled_list`, `table`, `info_panel`,
`tip`, `help`) are not part of the contract; a capability whose only output is rendering does not conform.
[CAPABILITY-RECORD-CONTRACT]

14.2 `installed_packages`: `scope`, and per package `package`, `namespace`, `name`, `version`, `active`,
`programs`, `subos`, optionally `degraded`, `system`, `requested`. [LIST-RECORDS]

14.3 `scope_change`: `scope`, `targets` (each: `package`, `version`, `store`, `registered`, `active`),
`generation`, `satisfied`; a preview gives the same shape with `planned`. [SCOPE-TXN-POSTCONDITION]

14.4 A diagnostic is one shape: `level`, `code`, `summary`, `scope`, `origin`, `facts`, `actions[{label, command}]`,
`nothingChanged`. Every `actions[].command` must run as written and reach its label. [DIAG-ACTIONS-RUNNABLE]

14.5 Records only gain fields; a field never changes meaning.

## 15. The `machine` level

| Clause | Text | Case |
|---|---|---|
| 15.1 | The content table is the guest's root: the same table gives the same root view on `root` and `machine` | `VIEW-KERNEL-EQ` |
| 15.2 | The kernel is content: a package in the content table, its version fixed by the environment's generation | `MACHINE-KERNEL-CONTENT` |
| 15.3 | Variables are put into the program by the machine's first process. `[isolation]` is enforced no weaker than on `sandbox`; a declaration the machine cannot meet (a network the machine has no device for) does not start, with a way out | `MACHINE-ISOLATION` |
| 15.4 | `run(environment, argv, streams)` has the same meaning as on the other levels: the program's exit code comes back unchanged | `MACHINE-RUN-EXIT` |
| 15.5 | The machine's own failures are diagnostics and never pose as the program's exit code: `machine.backend_unavailable`, `machine.boot_timeout`, `machine.kernel_panic`, `machine.channel_lost`, each with a runnable way out; the process exit code is taken from a range reserved for them | `MACHINE-FAILURE-CODES` |
| 15.6 | A machine belongs to one environment: the first run starts it, later runs enter through the control channel, it exits when idle; concurrent first runs start one machine | `MACHINE-SINGLE-START` |
| 15.7 | The control channel accepts only the user who started the machine; the host-side endpoint is protected by that user's permissions | `MACHINE-CHANNEL-OWNER` |
| 15.8 | The host gives the guest only the content table's paths and the declared writable directories; no path the guest names may leave them | `MACHINE-PATH-CONFINED` |

The device profile a machine presents and the execution-context interface its back ends implement are openhal
part two.

## 16. An environment as data

16.1 The **definition** of an environment is data. It states what is there, how strong the boundary is, and what
becomes of what was changed; it names no program, no actor and no system. Making one starts nothing and opens nothing.

16.2 What is there:

| Word | Meaning |
|---|---|
| `kernel` | the one it is made in, or another (`linux`): a machine, chapter 15 |
| places | directories, each at a path from a root, given for reading or for writing. Parts of a written place may be **read-only** and names in it may be **hidden** |
| network | `all`; `named`, the hosts by name; `none` |
| `tools` | packages of the content owner, found before any other program |
| `devices` | devices by name (openhal) |
| variables | the names passed besides those every environment has |

16.3 The boundary (**isolation**) is one of three: `agreed`, held by nothing; `kernel`, held by the kernel it shares;
`separate`, a kernel of its own. Limits of memory, processors and time stand beside it. An implementation must say the
word of an environment as it is held there, and the stronger one only where all of it holds: an environment of which the
kernel holds a part is `agreed`, with that part named. [SUBOS-BOUNDARY-SAID]

16.4 A definition that cannot be meant must be refused before anything is started, with every problem in it, each
where it is. [SUBOS-DEFINITION-PROBLEMS]

16.5 **Presets.** An implementation must provide these five as definitions, without directories of their own:
[SUBOS-PRESETS]

| Preset | Found | Boundary | What is changed |
|---|---|---|---|
| `direct` | all that its maker finds | agreed | at once |
| `branch` | the same, with a branch in the place of each directory named | agreed | in the branch |
| `confined` | only the places | kernel | in the places |
| `system` | only the places, one of them at `/` | kernel | stays |
| `machine` | another kernel | separate | stays |

16.6 An implementation must say how it holds an environment with what the kernel abstraction claims, or everything
that is missing, before it starts a program there. What is held otherwise than the definition reads must be said.
[SUBOS-PLAN-COMPLETE]

16.7 A program must find a directory at the name its place states, by whatever call it opens files. Where no name can be
shown, the start is refused unless whoever asks accepts that the directory is found elsewhere. [SUBOS-BRANCH]

16.8 In a place, nothing hidden must be there, and nothing read-only must be written. Both are lists of names: one part is
meant wherever it stands in the place, several are read from its top, `*` stands for any letters of a part and `?` for
one. A list that reads like more than that (`!`, `**`, `[`, `{`), or whose place cannot be held to it, must be refused:
it would hide nothing, and say that it does. The absence of a hidden name is never reported as its removal, also not
by a version control system. [SUBOS-PLACES-AS-STATED, SUBOS-DEFINITION-PROBLEMS, RUN-TAKE]

16.9 A program whose boundary is the kernel's must find no other file, reach no listener and neither see nor end a
program outside. [SUBOS-CONFINED]

16.10 A network must be cut as far as it is stated, or the start refused. [SUBOS-NETWORK]

16.11 **Never wider.** An environment asked for inside another must be refused when it has a place, a way to write, a
host, a tool, a device, a time or a size that the outer one does not have, or shows what the outer one hides. What is
not stated is the outer one's. What the outer one hides or only reads is so under every name the least strict file system
takes for it; that the inner one hides or only reads it too counts by the name as the strictest reads it.
[SUBOS-NEVER-WIDER]

16.12 With another kernel an environment is two, each made in the ordinary way: the outer one holds the program that
runs the machine, with the same places and no network; the inner one is the definition itself, made inside.
[SUBOS-MACHINE-LAYERS]

16.13 The program of a start and what it starts are one **unit**. It must be possible to ask its program to end, to end
all of it, to hold all of it still and let it go on, and to say who is in it; an implementation must say of each unit
whether a program can leave it. [SUBOS-UNIT-STOP, SUBOS-UNIT-PAUSE, SUBOS-UNIT-MEMBERS, SUBOS-UNIT-KEPT]

16.14 Where a program that is no image is to start one, an implementation that claims it must let it be started as any
other program is, in this environment alone. [SUBOS-IMAGES]

16.15 **As a file** a definition is TOML:

```toml
like = "confined"                              # the definition it begins from; confined where nothing is said

[has]
kernel    = "linux"                            # not written: the kernel it is made in
files     = [{ at = "~/notes" },               # read
             { at = "~/data", apart = true },  # written, and what is written goes with the environment
             { at = "~/out", write = true },
             { at = "project", hide = ["keys"], read_only = ["docs"] }]
connect   = ["packages", "api.example.org"]    # hosts, names of groups of them, or "all"
tools     = ["xim:git"]
devices   = []
variables = ["DEPLOY_TOKEN"]
copies    = ["~/.npmrc"]                       # files its own home begins with
base      = "host"                             # `none`: without the directories of the system

[bounds]
isolation = "kernel"
memory    = "8G"
processors = 4
time      = "2h"

[keeps]                                        # what of it stays when it has ended
```

A word that is not known, or a value that cannot be read, must be refused with its line. [RUN-DEFINITION]

## 17. A run

17.1 A **run** is one start of a program by a description of how: the environment, the files, the actor. It ends when no
program of its unit is left, and not before.

17.2 The description, in a file as on a command line:

| Word | Meaning | Where it is not written |
|---|---|---|
| `program` | the file and its arguments | — |
| `in` | the environment: a preset, a name, a file, or the number of a run that goes on | `direct` for a command, `branch` for an agent |
| `files` | `project` or `branch` | the environment's |
| `as`, `agent` | the agent it is, by name, or a new one | whoever asks |
| `detached` | it goes on without whoever asked | it does not |
| `memory`, `time` | limits, beside the environment's | the environment's |
| `[needs]` | what the program needs of its environment, in the words of `[has]` | nothing |

17.3 Each word is decided by the first that says it: the command line, a file that is given, the person's word for the
program, what the implementation knows of it, the default; needs add up. A word that is not known must be refused, and
which source decided must be told when asked. [RUN-DESCRIPTION]

17.4 What a program is must be told from its first bytes, and the kernel is asked first. One that this system does not
start is started by the runners of chapter 7, and the run is the program's; where there is no chain it is refused with
what it is and what would start it. [RUN-KIND, RUN-RUNNER, RUN-REFUSED]

17.5 The status of a run must be its program's own; 128 and the number of the signal where the program was ended; 125
where nothing was started; 126 where the file cannot be started; 127 where there is none. [RUN-START]

17.6 A record of a run must be written before its program starts, and how it ended by whoever saw it. A number is given
once. The states are `preparing`, `running`, `paused`, `stopping`, `ended` and `lost`; a run of which it cannot be told
whether a program is left is `lost`, and must not be taken for ended. [RUN-RECORD, RUN-STATES, RUN-LOST]

17.7 **Who a program is** must be decided by the way it asks: each run is given a name of its own to ask by, and what a
message says of its sender changes nothing. An agent with a name has one run at a time. [RUN-IDENTITY]

17.8 A run asked for in a run is beneath it. Stopping and holding still reach what is beneath, and chapter 16's
"never wider" holds between the two. [RUN-PARENT, RUN-NEVER-MORE]

17.9 A run on a **branch** must have the project as it is at that moment, uncommitted changes included, and the project
must stay as it is. What the run changed waits until whoever asked for the run takes it or drops it. A run must not
decide on its own changes. A branch is dropped without a word only where nothing on it changed, where it could not be
made, or where the environment keeps no changes; nothing is decided while another run works on it. [RUN-BRANCH, RUN-TAKE,
RUN-DROP]

17.10 Taking must join what changed on both sides, and say what does not join before anything is written. A version
control system's settings, hooks and secrets are never taken, nor is a change of what was hidden or only to be read,
whether by file or by commit. [RUN-CONFLICT, RUN-TAKE]

17.11 A program started beside those of a run that goes on (`in` with its number) is no run of its own, and ends with
the run. Whoever waits for it must be told its own status where it ended by itself, else that it went with the run
(137). [RUN-JOIN]

17.12 The programs that keep the records, the versions and the connections between them may end at any point; runs must
go on, nothing recorded is lost, and the next question must be answered. None of them is left where nothing runs.
[RUN-SERVICES, RUN-GUARD, RUN-VERSIONS]

17.13 What a run wrote must not decide what a run is given, or what the programs of the system do outside of it. In a
directory that a run may write in, those must open a name from directory to directory and follow no link, also one that is
put there while they work. A repository that lies elsewhere is given with a project only where it says itself that the
project is a working tree of its. A program that a project's repository names, in its settings or as a hook, must not be
started outside of a run so that the run can start or what it changed can be shown. [RUN-NEVER-MORE, RUN-PROJECT]
