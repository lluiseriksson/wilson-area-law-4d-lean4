import Lean.Util.CollectAxioms
import Lean
import LeanChecker.Replay

open Lean

/-- Check the actual import graph, traverse private bodies, then send project
declarations to the bundled LeanChecker replay routine with only Mathlib loaded. -/
def main (args : List String) : IO Unit := do
  let [entry, query] := args | throw <| IO.userError "expected module and query"
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := entry.toName}] {}
  let mut names : Array Name := #[]
  let mut constants : Std.HashMap Name ConstantInfo := {}
  let mut mods := #[]
  let mut skipped := 0
  for i in [:env.header.moduleNames.size] do
    let m := env.header.moduleNames[i]!
    if (`YangMills).isPrefixOf m then
      mods := mods.push m.toString
      for n in env.header.moduleData[i]!.constNames do
        let some ci := env.find? n | throw <| IO.userError s!"unresolved {n}"
        if let .axiomInfo _ := ci then throw <| IO.userError s!"project axiom {n}"
        names := names.push n
        if ci.isUnsafe || ci.isPartial then skipped := skipped + 1
        constants := constants.insert n ci
  let mut required := 0
  for line in (← IO.FS.readFile query).splitOn "\n" do
    if line.startsWith "#print axioms " then
      let n := (line.drop 14).toString.toName
      let some (.thmInfo _) := constants[n]? | throw <| IO.userError s!"expected theorem {n}"
      required := required + 1
  let axioms := (((names.forM CollectAxioms.collect).run env).run {}).2.axioms
  let allowed := #[`propext, `Classical.choice, `Quot.sound]
  unless axioms.size == 3 && allowed.all (axioms.contains ·) do
    throw <| IO.userError s!"unexpected dependencies {axioms}"
  IO.println s!"Lean {Lean.versionString} {entry}"
  IO.println s!"{required} required theorems, {mods.size} modules, {names.size} declarations"
  IO.println "axioms: propext, Classical.choice, Quot.sound"
  if entry == "YangMills.OS.WilsonAreaLaw" then
    let base ← importModules #[{module := `Mathlib}] {}
    unless !base.header.moduleNames.any ((`YangMills).isPrefixOf ·) do
      throw <| IO.userError "project imports in base"
    let replayed ← base.replay' constants
    for (n, ci) in constants do
      unless ci.isUnsafe || ci.isPartial || (replayed.toKernelEnv.find? n).isSome do
        throw <| IO.userError s!"missing after replay {n}"
    IO.println s!"kernel replay: {constants.size} distinct constants, {skipped} unsafe/partial skipped"
  for m in mods.qsort (· < ·) do IO.println m
