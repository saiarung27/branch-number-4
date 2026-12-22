import Lean
import Lean.Replay

/-! Resubmit every project declaration to the Lean kernel, starting from the
imports of the first module (core Lean only). No project declaration is in the
initial environment. -/
open Lean

def main : IO Unit := do
  initSearchPath (← findSysroot)
  let modules := #[`Branch.Spec, `Branch.Bound, `Branch.Extension, `Branch.Hadamard,
    `Branch.Witness, `Branch.Main, `Branch]
  let (first, _) ← readModuleData (← findOLean `Branch.Spec)
  let mut env ← importModules first.imports {}
  if env.contains `Branch.Target then
    throw (IO.userError "target already imported")
  let mut total := 0
  for mod in modules do
    let (data, _) ← readModuleData (← findOLean mod)
    let mut defs : Std.HashMap Name ConstantInfo := {}
    for c in data.constants do
      if !c.isPartial && !c.isUnsafe && !env.constants.contains c.name then
        if c.isAxiom then throw (IO.userError s!"local axiom: {c.name}")
        defs := defs.insert c.name c
    env ← Environment.ofKernelEnv <$> Kernel.Environment.replay defs env.toKernelEnv
    total := total + defs.size
    IO.println s!"Kernel replay: {mod} / {defs.size} declarations"
  for name in #[`Branch.main, `Branch.second_witness, `Branch.inputs_faithful,
      `Branch.rows_equidistant, `Branch.base_words_are_rows, `Branch.bound] do
    unless env.constants.contains name do
      throw (IO.userError s!"missing after replay: {name}")
  IO.println s!"Kernel replay complete: {total} declarations."
