# The Wilson area law at strong coupling in four dimensions

**Lluís Eriksson · Östersund, Sweden · editor@airr.science · v1.0.0**

[![verify](https://github.com/lluiseriksson/wilson-area-law-4d-lean4/actions/workflows/verify.yml/badge.svg)](https://github.com/lluiseriksson/wilson-area-law-4d-lean4/actions/workflows/verify.yml)

Two independent blind reviews of the raw manuscript raised no unresolved material objection (Gemini: accept, 9.30/10; Claude Opus 5.5: minor revision, 7.50/10). Only editorial corrections followed. No theorem statement changed.

[Read the paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Theorem concordance](STATEMENT_CONCORDANCE.md) · [Combined Lean statement](verify/Joint.lean)

For the Wilson weight with exponent $\beta\,\mathrm{Re}\,\mathrm{tr}(U_p)/k$ on $\mathbb Z^3\times\mathbb Z$, the paper treats $k\ge 2$ and $0<\beta\le\log(393/392)/4$ at unit lattice spacing. A single Gibbs law is the limit both for prescribed exteriors along arbitrary exhaustions and for stationary fields on growing spatial tori. It has full hypercubic symmetry, exponential clustering of continuous local tests and a physical Osterwalder–Schrader reconstruction with a joint energy gap of at least $\log 2$.

For a coordinate rectangle of sides $a,b$, the mean normalized fundamental trace obeys

$$
\left|\mathbb E_\mu\left[\frac{\mathrm{tr}\,U_{\partial R}}{k}\right]\right|
\le \left(\frac{6\beta}{\log 2}\right)^{ab} \le e^{-5ab}.
$$

The string tension bound is a one-sided decay estimate. Existence of an asymptotic string tension is a separate question. Weak coupling, the continuum limit and the Clay problem remain open.

## Four layers

| Layer | Where to start | Purpose |
| --- | --- | --- |
| 1. Mathematical argument | [22-page paper](paper/main.pdf) | Definitions, complete argument, diagrams and references. The main statement is on page 2. |
| 2. Formal proof | [Revision table](verify/revisions.tsv) and [R10 endpoint](lean/R10/YangMills/OS/WilsonAreaLaw.lean) | Four exact closures of the project imports. Each carries its own toolchain, Lake configuration, dependency manifest and upstream licence. |
| 3. Independent checks | [Exact verifier](verify/verify_zero_float.py) and [tests](verify/tests/) | Rational bounds and finite tests of the geometric and probabilistic identities. |
| 4. Review evidence | [Concordance](STATEMENT_CONCORDANCE.md), [package checker](verify/check_package.py) and [SHA256SUMS](SHA256SUMS) | Trace 35 statements through the PDF, pinned sources, Lean outputs and kernel checks. |

## Run from the package root

~~~sh
make check
make pdf
~~~

`make check` needs Python 3.10 or later, pytest, GNU Make, Bash, GNU coreutils and Poppler's `pdftotext`. It works offline. It runs `python3 -W error verify/verify_zero_float.py`, `pytest -W error`, `python3 -W error verify/check_package.py` and a strict checksum comparison. It validates archived evidence. Live Lean runs are separate. The tests were run using Python 3.12.3 and pytest 9.2.0.

`make pdf` runs pdfLaTeX three times in a fresh temporary directory with shell escape disabled. It scans the final log for diagnostics and compares the PDF byte for byte. The archived [final log](paper/main.log) is from TeX Live 2023 on Debian. TeX versions, fonts and package revisions can affect byte identity. The bibliography and illustrations are part of `main.tex`.

## Reproduce the formal checks

The Lean release candidate is `leanprover/lean4:v4.29.0-rc6`. The Mathlib pin is `07642720480157414db592fa85b626dafb71355b`. The archive excludes third-party libraries, binaries, built worktrees and generated Lean objects.

| Command | Additional prerequisites and action |
| --- | --- |
| `make sources` | Reads Git objects for the four revisions in one repository. Set `SPINE_REPO` to the path of a checkout containing their history. |
| `make signatures` | Compares printed types, definitions, constants in types and the combined statement against the four built worktrees. |
| `make axioms` | Repeats 146 focused upstream queries and 30 additional support queries. |
| `make kernel` | Audits each import closure, checks the R7 changes, rebuilds nine R10 modules using 189 cached imports, then replays the R10 closure over Mathlib. |
| `make replay` | Runs the Git check and all three Lean checks, using the newly built area modules for the final round. |

For the worktree commands, set `SPINE_ROOT` to the parent of the four worktrees named in column 3 of [revisions.tsv](verify/revisions.tsv). The default is `/srv/work/pc-main/eriksson-prog-spine`. Set `LEAN_429_ROOT` to the pinned toolchain directory if it is outside the standard Elan location. These commands read existing builds and write temporary files locally. The [statement concordance](STATEMENT_CONCORDANCE.md) records the scope of the build and replay.

### Building independently from the archived sources

In a disposable copy with Elan, Git, Lake and network access to the pinned dependencies, run the following from the package root. The first step obtains the Mathlib build cache. The second builds the project closure from source. Use the named module target because the preserved upstream Lake configuration also describes libraries outside this archive.

~~~sh
cd lean/R10
lake exe cache get
lake build YangMills.OS.WilsonAreaLaw
lake env lean ../../verify/Joint.lean
lake env lean ../../verify/signatures/R10.lean
lake env lean ../../verify/oracles/R10.lean
lake env lean --run ../../verify/kernel/Replay.lean YangMills.OS.WilsonAreaLaw ../../verify/oracles/R10.lean
~~~

For an earlier round, use its directory, entry module and matching queries. The combined statement belongs to R10. Alternatively, with the matching `lean` on `PATH` and compiled external packages, run `python3 -B verify/build.py R10 /new/output/directory /path/to/.lake/packages` from the package root. Without a fourth argument this re-elaborates all 198 project imports including the entry module. The output directory must be new.

Each archived Lean tree retains the upstream GNU Affero General Public License, version 3. See [R10 licence](lean/R10/LICENSE) and the copies at the other three revisions.

## Licence

The paper, verification scripts and packaging are released under the [MIT License](LICENSE). The archived Lean sources under `lean/` are excluded from that grant. They remain under the upstream GNU Affero General Public License, version 3, as stated in each `lean/Rn/LICENSE`.
