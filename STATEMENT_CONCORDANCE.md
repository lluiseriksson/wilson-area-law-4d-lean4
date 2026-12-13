# Statement concordance · The Wilson area law at strong coupling in four dimensions

**Published release v1.0.0.** Lluís Eriksson, Östersund, Sweden (editor@airr.science). The manuscript passed two independent blind reviews on the raw source with no unresolved material objections (Gemini: accept, 9.30/10; Claude Opus 5.5: minor revision, 7.50/10). Editorial corrections after review changed no theorem statement.

[Manuscript](paper/main.pdf) · [Source](paper/main.tex) · [One-law corollary](verify/Joint.lean) · [Reproduction instructions](README.md) · [File digests](SHA256SUMS)

## Scope to evaluate

The model is pure Wilson gauge theory at unit lattice spacing on $\mathbb Z^3\times\mathbb Z$ with gauge group $\mathrm{SU}(k)$, $k\ge 2$. Each unoriented plaquette contributes $+\beta\,\mathrm{Re}\,\mathrm{tr}(U_p)/k$ to the exponent. The interval is $0<\beta\le \tfrac14\log(393/392)$. All logarithms are natural. The three spatial axes account for `3d` in the endpoint name. The symmetry and loop assertions include time.

Start with Theorem 1 on page 2 and its [full Lean type](verify/signatures/R10.txt). The proof concludes on page 20. The separate [review corollary](verify/Joint.txt) applies the exhaustion, covariance and power theorems to the R10 witness. In particular the probability in the loop bound is the one used for reconstruction. The new corollary is outside the pinned source trees.

| Pages | Issue to check | Key evidence |
| --- | --- | --- |
| 3–6 | The region updates all outgoing links of each selected site. The set of bases is a union. Verify that stripping the energy gives the full conditional equation and that every site is eventually included in an exhaustion. Both the shapes and exteriors may vary. | [R8 definitions](verify/definitions/R8.txt), Theorems 3–11 |
| 7–9 | Separate prescribed exteriors from periodic images. Check the strict side threshold, the identity subsequence, and the step from local rates to qualitative continuous mixing. | [R7 types](verify/signatures/R7.txt), [R8 types](verify/signatures/R8.txt) |
| 10 | A reversed link shifts its positive base by one and inverts the matrix. The law is invariant under translations and all 384 signed permutations, including changes of time axis. | [R9 definitions](verify/definitions/R9.txt), Theorems 17–18 |
| 11–14 | Check the finite transfer bound before taking the volume limit. The site quotient uses physical tests. The link quotient uses all tests. The unrestricted site transfer has a nonzero kernel. | [Transfer lemmas](verify/support/Transfer.txt), Theorems 19–21 |
| 15–16 | The spectral statement uses joint approximate eigenvectors and a single vacuum point below $\log 2$. A spatial translation is unitary. Exponential spacetime estimates apply to local tests. General vectors have a qualitative cluster limit. | [R9 types](verify/signatures/R9.txt), Theorems 22–25 |
| 17–19 | Check signed crossings, the nontrivial eigenvalue at a single link, and the six incident real scores. An insertion loses at most one projected cell. The induction establishes all positive powers first, then the constant term at a possibly different link. | [R10 definitions](verify/definitions/R10.txt), Theorems 26–32 |
| 20 | The absolute value is outside the expectation. The factor $q=6\beta/\log 2$ gives $q^{ab}$ for all natural sides. The unit square has strictly positive real mean. | [R10 support](verify/support/R10.txt), Theorems 33–35 |

The quantity $\sigma(\beta)=-\log q\ge 5$ is the exponent in an upper bound on the modulus. The result gives no matching lower bound for large loops and asserts no existence theorem for a limiting tension. Weak coupling, a continuum limit and the Clay existence and mass gap problem remain open. The Hamiltonian gap is in lattice time units.

## Provenance

| Round | Commit | Entry module under `YangMills.OS` | Modules | Upstream queries |
| --- | --- | --- | ---: | ---: |
| R7 | `5a697c598955a5278d40a7cfa565efc472f2321c` | `WilsonStrongLimit` | 165 | 41 |
| R8 | `a0fb0b002e97a92e221ccbe3a514d4f19bd7b685` | `WilsonPeriodicDLR` | 179 | 35 |
| R9 | `7388977fb9eb7d3e88564e8575c6c61f6210afcd` | `WilsonEuclideanOS` | 189 | 30 |
| R10 | `654580a0da71e4f3247baea4caaa6422915f0113` | `WilsonAreaLaw` | 198 | 40 |

Each row names the root under `YangMills.OS`. The four objects are successive commits in a single history. The directory `lean/Rn/` contains the entire project closure for that round, including its endpoint, plus `lean-toolchain`, `lakefile.lean`, `lake-manifest.json` and `LICENSE`. The 731 module occurrences include repeated sources. R8 and R9 closures occur byte for byte in R10. Some R7 files changed in R8. Use the indicated historical tree for each numbered result.

The toolchain is Lean 4.29.0-rc6, a release candidate, commit `00659f8e6071d7e46131ed643bf8003b99b044e9`. Mathlib is pinned at `07642720480157414db592fa85b626dafb71355b`. All four dependency manifests have SHA-256 `1c72b465ab37a0418de6f82573c18bb0e79f9e0165e901fd9da0ddabecdb2611`.

## Theorem concordance

Use the round column to resolve paths. For R8, for instance, the source is relative to `lean/R8/`, the type line is in `verify/signatures/R8.txt` and the axiom line is in `verify/oracles/R8.txt`. All line and page numbers start at one. Rows identify primary declarations. The text specializes some statements to the standing assumptions and unpacks fields of structures. The supporting lemmas below record the additional steps.

<!-- rows -->
| Theorem | PDF page | Round | Commit | Source and line | Qualified Lean declaration | Type line | Axioms line |
| ---: | ---: | --- | --- | --- | --- | ---: | ---: |
| 1 | 2 | R10 | `654580a` | `YangMills/OS/WilsonAreaLaw.lean:42` | `YangMills.OS.SpatialGraph.sun_3d_area_law` | 1 | 41 |
| 2 | 3 | R7 | `5a697c5` | `YangMills/OS/WilsonSiteAction.lean:112` | `YangMills.OS.SpatialGraph.Thermo.action_bound` | 1 | 4 |
| 3 | 3 | R8 | `a0fb0b0` | `YangMills/OS/WilsonSpecification.lean:89` | `YangMills.OS.SpatialGraph.Thermo.resample_eq` | 1 | 2 |
| 4 | 4 | R8 | `a0fb0b0` | `YangMills/OS/WilsonDLR.lean:103` | `YangMills.OS.SpatialGraph.Thermo.dlr_iff_localLaw` | 9 | 22 |
| 5 | 4 | R8 | `a0fb0b0` | `YangMills/OS/WilsonDLRKernel.lean:97` | `YangMills.OS.SpatialGraph.Thermo.specification_tower` | 12 | 13 |
| 6 | 4 | R8 | `a0fb0b0` | `YangMills/OS/WilsonDLRKernel.lean:131` | `YangMills.OS.SpatialGraph.Thermo.DLR.conditional_integrable` | 16 | 20 |
| 7 | 5 | R7 | `5a697c5` | `YangMills/OS/WilsonBoundaryDecay.lean:36` | `YangMills.OS.SpatialGraph.Thermo.BallLaw.boundary_decay` | 3 | 20 |
| 8 | 6 | R7 | `5a697c5` | `YangMills/OS/WilsonUniqueness.lean:55` | `YangMills.OS.SpatialGraph.Thermo.LocalLaw.unique` | 13 | 23 |
| 9 | 6 | R8 | `a0fb0b0` | `YangMills/OS/WilsonDLRLimit.lean:84` | `YangMills.OS.SpatialGraph.Thermo.unique_dlr` | 24 | 23 |
| 10 | 6 | R8 | `a0fb0b0` | `YangMills/OS/WilsonDLRLimit.lean:45` | `YangMills.OS.SpatialGraph.Thermo.DLR.exhaustion` | 26 | 24 |
| 11 | 6 | R8 | `a0fb0b0` | `YangMills/OS/WilsonDLRLimit.lean:56` | `YangMills.OS.SpatialGraph.Thermo.DLR.boundary_rate` | 32 | 25 |
| 12 | 7 | R8 | `a0fb0b0` | `YangMills/OS/WilsonDLRSpatial.lean:74` | `YangMills.OS.SpatialGraph.Thermo.DLR.rate_complex` | 43 | 34 |
| 13 | 7 | R7 | `5a697c5` | `YangMills/OS/WilsonComplexDecay.lean:37` | `YangMills.OS.SpatialGraph.Thermo.Limit.cluster_complex` | 17 | 37 |
| 14 | 9 | R7 | `5a697c5` | `YangMills/OS/WilsonLocalLaw.lean:118` | `YangMills.OS.SpatialGraph.Thermo.Limit.localLaw` | 27 | 10 |
| 15 | 9 | R7 | `5a697c5` | `YangMills/OS/WilsonVolumeRate.lean:51` | `YangMills.OS.SpatialGraph.Thermo.Limit.volume_rate` | 30 | 29 |
| 16 | 9 | R7 | `5a697c5` | `YangMills/OS/WilsonStrongLimit.lean:115` | `YangMills.OS.SpatialGraph.sun_3d_unique_clustering` | 39 | 40 |
| 17 | 10 | R9 | `7388977` | `YangMills/OS/WilsonEuclideanOS.lean:26` | `YangMills.OS.SpatialGraph.Thermo.DLR.hypercubic` | 1 | 9 |
| 18 | 10 | R9 | `7388977` | `YangMills/OS/WilsonFrames.lean:85` | `YangMills.OS.SpatialGraph.Thermo.LatticeFrame.word_mean` | 5 | 12 |
| 19 | 12 | R7 | `5a697c5` | `YangMills/OS/WilsonStrongLimit.lean:131` | `YangMills.OS.SpatialGraph.sun_3d_unique_os` | 63 | 41 |
| 20 | 14 | R9 | `7388977` | `YangMills/OS/WilsonEuclideanOS.lean:59` | `YangMills.OS.SpatialGraph.Thermo.Reconstruction.frame_pair` | 10 | 22 |
| 21 | 14 | R9 | `7388977` | `YangMills/OS/WilsonEuclideanOS.lean:65` | `YangMills.OS.SpatialGraph.Thermo.Reconstruction.frame_link_pair` | 17 | 23 |
| 22 | 15 | R9 | `7388977` | `YangMills/OS/WilsonEuclideanOS.lean:131` | `YangMills.OS.SpatialGraph.sun_3d_euclidean_os` | 24 | 48 |
| 23 | 16 | R9 | `7388977` | `YangMills/OS/WilsonOSPair.lean:74` | `YangMills.OS.SpatialGraph.Thermo.Reconstruction.joint_rate` | 41 | 21 |
| 24 | 16 | R9 | `7388977` | `YangMills/OS/WilsonOSCluster.lean:101` | `YangMills.OS.SpatialGraph.Thermo.Reconstruction.joint_clustering` | 57 | 29 |
| 25 | 16 | R9 | `7388977` | `YangMills/OS/WilsonOSCluster.lean:62` | `YangMills.OS.SpatialGraph.Thermo.JointClustering.spatial_eigen` | 62 | 32 |
| 26 | 17 | R10 | `654580a` | `YangMills/OS/WilsonCenterCuts.lean:115` | `YangMills.OS.SpatialGraph.Thermo.Center.word_twist` | 25 | 4 |
| 27 | 17 | R10 | `654580a` | `YangMills/OS/WilsonRectangle.lean:141` | `YangMills.OS.SpatialGraph.Thermo.Center.rectangle_charged` | 31 | 28 |
| 28 | 18 | R10 | `654580a` | `YangMills/OS/WilsonCharge.lean:78` | `YangMills.OS.SpatialGraph.Thermo.Center.Charged.detect` | 35 | 9 |
| 29 | 18 | R10 | `654580a` | `YangMills/OS/WilsonCharge.lean:104` | `YangMills.OS.SpatialGraph.Thermo.Center.Charged.face` | 43 | 10 |
| 30 | 18 | R10 | `654580a` | `YangMills/OS/WilsonLinkTilt.lean:134` | `YangMills.OS.SpatialGraph.Thermo.Center.tilt_zero` | 52 | 14 |
| 31 | 19 | R10 | `654580a` | `YangMills/OS/WilsonAreaDecay.lean:127` | `YangMills.OS.SpatialGraph.Thermo.Center.charge_moments` | 63 | 17 |
| 32 | 19 | R10 | `654580a` | `YangMills/OS/WilsonRectangleLaw.lean:22` | `YangMills.OS.SpatialGraph.Thermo.DLR.rectangle_power` | 71 | 29 |
| 33 | 20 | R10 | `654580a` | `YangMills/OS/WilsonAreaDecay.lean:36` | `YangMills.OS.SpatialGraph.Thermo.stringTension_lower` | 78 | 21 |
| 34 | 20 | R10 | `654580a` | `YangMills/OS/WilsonAreaLaw.lean:23` | `YangMills.OS.SpatialGraph.Thermo.DLR.unit_rectangle_positive` | 80 | 36 |
| 35 | 20 | R10 | `654580a` | `YangMills/OS/WilsonAreaLaw.lean:61` | `YangMills.OS.SpatialGraph.su3_area_law` | 87 | 42 |
<!-- end rows -->

## Reading the statements

- Theorems 4–6 use the R8 definitions `LawAt`, `LocalLaw`, `DLR`, `specification` and `outside`. The formal conditional identity includes integrable tests. `DLR.positive_local` in [WilsonDLRLimit.lean](lean/R8/YangMills/OS/WilsonDLRLimit.lean#L65) supplies local support. For Theorem 7 the prose retains the stronger activity from [R8, line 34](lean/R8/YangMills/OS/WilsonBoundaryDecay.lean#L34) before specializing to the R7 half bound.
- The periodic law is recorded by `Limit hb id μ`. At sequence index $j$ the side is $j+2$. The [R7 definitions](verify/definitions/R7.txt) include the extra structural hypotheses of `Limit`. Theorem 16 uses the full sequence. Theorems 9–12 apply to the DLR witness independently of the transfer construction.
- Theorems 19 and 22 unpack `InfiniteOS`, `EuclideanOS`, `SpatialMassGap`, `JointClustering` and the reconstruction data. The [30 support queries](verify/support/Transfer.lean) include the finite graph gap, reflected amplitudes, strict positivity, the excluded gauge sector and infinite-volume construction. The text deduces faithfulness from clustering and derives small Rayleigh quotients directly by conditioning one link under the identified law. The formal proof uses the periodic comparison. See [WilsonInfiniteEvolution.lean](lean/R10/YangMills/OS/WilsonInfiniteEvolution.lean#L125). The text writes the generator using spectral calculus. Inspect the printed domain, evolution and spectrum definitions for the formal implementation.
- Theorems 26–31 need the transformation law of a charged test under a sheet. The measure identity used for cancellation comes from a single block after tilting. Theorem 32 uses `areaFactor` directly. Theorem 1 writes the bound as an exponential with `stringTensionBound`. Theorem 35 fixes three colors at the endpoint.

## What was checked

**Source and correspondence.** `make sources` compares Git blob identities for 747 files, checks the three parent links, checks that the changed project modules are present and compares four focused query sections with `oracle_check.lean`. Their imports are narrowed to the archived roots. `make check` independently compares project imports with Lean's recorded module lists, matches the 35 headings to PDF pages, locates declarations and checks type blocks against the supporting readouts. This comparison checks the mapping. The mathematical equivalence of the prose and Lean statements requires human judgment.

**Lean evidence.** Each query has a matching text file. The four `oracles/` queries contain 146 upstream `#print axioms` requests. `Transfer` supplies 30 more. `Joint.lean` adds the common-law corollary. Each report lists exactly `propext`, `Classical.choice` and `Quot.sound`. [Constants.lean](verify/definitions/Constants.lean) enumerates project constants used directly by the elaborated types, including implicit arguments. Their names appear in `definitions/*.names`. The 308 `#print` requests include all of them and additional definitions used to read the statements. Counts include repeats across revisions.

**Kernel and build coverage.** [Replay.lean](verify/kernel/Replay.lean) imports each endpoint, verifies that each required name is a theorem, rejects project axiom declarations and traverses dependencies of all project constants. The four readouts have 4,795, 4,922, 5,173 and 5,360 declaration occurrences respectively. Each dependency union is exactly the same three axioms. The bundled `leanchecker` also [replayed the 15 modules changed in R7](verify/kernel/R7-replay.txt).

For R10, [nine new project modules](verify/kernel/build-R10.log) were elaborated from the archived sources with 189 cached imports whose source files agree with R9. The [R10 replay](verify/kernel/R10.txt) starts from Mathlib with no project imports. Its input has 5,347 distinct project constants. Lean's replay skips unsafe or partial declarations, counted as 12 occurrences during collection. The script checks that every safe total input is present afterwards. This is a replay using the bundled Lean kernel. A complete clean source build of every round and a check by an independent kernel remain outside this evidence. See [README](README.md) for a separate source build.

**Exact checks.** `make exact` runs a standalone verifier and `pytest -W error`. `AST=(0,0,0)` counts inexact numeric literals, true division operators and explicit floating or complex conversion calls in the verifier. It uses integers and rational arithmetic, including series enclosures for the constants. The suite exercises 432 ordered rectangles, 384 frames, 240 quaternion twists and 512 states across two boundary choices. The two-site center model uses $\beta=\log 2$ to keep its weights rational, outside the theorem window. That model and the finite replica chain test algebraic identities. The conclusions for general SU(k) in infinite volume rest on the mathematical proof.

**Typesetting and integrity.** `make pdf` recompiles in scratch space, checks the final log and compares the PDF bytes. `SHA256SUMS` inventories the review files apart from itself. The public repository contains the listed files, the manifest and the licence.

| File | SHA-256 |
| --- | --- |
| `paper/main.tex` | `7d3f0365ada293c0071f9ea12de31bf355d1cffc25f1e50fdef48c176eb0e754` |
| `paper/main.pdf` | `376afd7dcfe9b3d3c0ed173740e64ae62eff9e411044db0d2414f14201d6aa94` |
| `verify/verify_zero_float.py` | `7448011d4b8db818b5c94be4ec6f9930f32aea0b9492e88d6e7d282a8b53ae42` |
| `verify/tests/test_verify.py` | `70d3fde3dd49e541dc774b0396f7faa6f7a1e08c9a0e55b23cc14de26ca15223` |
| `verify/tests/test_evidence.py` | `0ec180d2471b84713235021cd5670a58c1788afea54288dcd69fb6e08f02b3a0` |
| `verify/Joint.lean` | `901ac39305936d3244b9049611145208327dec8902a600f7e12aea446388c69d` |
| `verify/check_package.py` | `cc163a7e2c5d8dc5b15752001995c96088390dc1ec3cf76ccd04d88b5f4bb174` |

## Reporting issues

For each finding, record the page, theorem or formula, the precise issue, the relevant Lean declaration if applicable, and a proposed correction or counterexample. Distinguish a false statement from a missing argument and a presentation issue.
