import Lean
open Lean
def main (args : List String) : IO Unit := do
  let [sig] := args | throw <| IO.userError "expected query"
  let lines := (← IO.FS.readFile sig).splitOn "\n"
  let moduleName := (lines.head!.drop 7).toString.toName
  initSearchPath (← findSysroot)
  let env ← importModules #[{module := moduleName}] {}
  let mut names : Array String := #[]
  for l in lines do
    if l.startsWith "#check " then
      let some x := env.find? (l.drop 7).toString.toName | throw <| IO.userError l
      for n in x.type.getUsedConstants do
        if (`YangMills).isPrefixOf n && !names.contains n.toString then
          names := names.push n.toString
  for n in names.qsort (· < ·) do IO.println n
