"""Rebuild the manuscript modules in isolation and check them with Lean's kernel."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
FORBIDDEN = re.compile(
    r"\b(axiom|opaque|sorry|sorryAx|admit|unsafe|native_decide|extern|implemented_by|"
    r"run_tac|run_elab|run_cmd|setEnv|addDecl|elab|initialize|macro_rules|skipKernelTC)\b"
)
TARGETS = """\
#check FirstLimit.statement_check
open Polynomial in
example : FirstLimit.spectrum = {x : ℝ | ∃ P : Polynomial ℤ,
    Irreducible P ∧ P.coeff 0 ≠ 0 ∧ P.reverse ≠ P ∧ P.reverse ≠ -P ∧
      (P.map (Int.castRingHom ℂ)).mahlerMeasure = x} := by
  ext x
  simp only [FirstLimit.spectrum, FirstLimit.eligible, FirstLimit.M, Set.mem_ofPred_eq]
  tauto

example : FirstLimit.rho = Real.exp (Real.circleAverage (fun x : ℂ =>
    Real.circleAverage (fun y : ℂ => Real.log ‖1 + x + y‖) 0 1) 0 1) := rfl

#print axioms Manuscript.D23.sparse
#print axioms Manuscript.D26.boyd_lawton
#print axioms Manuscript.D26.dobrowolski_lower_bound
#print axioms Manuscript.D26.finite_relations_for_bivariate_resultant
#print axioms Manuscript.D26.bounded_exponent_of_height_degree
#print axioms Manuscript.D26.finrank_le_bivariate_bezout_off_common_components
#print axioms Manuscript.D26.planePolynomial_zero_iff
#print axioms Manuscript.D26.finite_perpendicular_relations
#print axioms Manuscript.D26.exponent_difference_mul_height_le
#print axioms Manuscript.D26.height_bound_or_translated_common_zeros
#print axioms Manuscript.D26.large_exponent_section_or_translate
#print axioms FirstLimit.eligible_toLaurent_relPrime
#print axioms FirstLimit.Sparse.specialize_reduced_forms
#print axioms FirstLimit.Sparse.primitive_common_factor
#print axioms FirstLimit.Sparse.specialization_log_measure
#print axioms FirstLimit.Sparse.specialization_measure_limit
#print axioms FirstLimit.Sparse.ordinary_sparse_quotient
#print axioms FirstLimit.Sparse.bounded_words_subsequence
#print axioms Manuscript.D26.small_rank_eventually_constant
#print axioms FirstLimit.multivariate_lower_bound
#print axioms FirstLimit.rho_mem_derivedSet
#check FirstLimit.FiniteRelationBound
#print axioms FirstLimit.torsion_specialization_of_finite_relations
#print axioms FirstLimit.lower_bound_of_torsion_specialization
"""
GOAL = """\
example : IsLeast (derivedSet FirstLimit.spectrum) FirstLimit.rho := FirstLimit.first_limit
example : FirstLimit.clusterByRoots FirstLimit.rho ∧
    ∀ x : ℝ, FirstLimit.clusterByRoots x → FirstLimit.rho ≤ x :=
  FirstLimit.statement_check.mp FirstLimit.first_limit
#print axioms FirstLimit.first_limit
"""
REPLAY = """\
import Lean.CoreM
import Lean.Replay

open Lean

unsafe def checkModule (name : Name) : IO Unit := do
  let file ← findOLean name
  let server := OLeanLevel.server.adjustFileName file
  let privateFile := OLeanLevel.private.adjustFileName file
  let mut files := #[file]
  if ← server.pathExists then
    files := files.push server
    if ← privateFile.pathExists then
      files := files.push privateFile
  let parts ← readModuleDataParts files
  let some (exported, _) := parts[0]? | throw (IO.userError s!"Missing module data for {name}")
  let some (full, _) := parts.back? | throw (IO.userError s!"Missing constants for {name}")
  let (_, state) ← (importModulesCore exported.imports).run
  let env ← finalizeImport state exported.imports {} 0 false false (isModule := true)
  let mut constants := {}
  for name in full.constNames, info in full.constants do
    constants := constants.insert name info
  discard (env.toKernelEnv.replay constants)
  env.freeRegions

unsafe def main (modules : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  for name in modules do
    checkModule name.toName
    IO.println s!"replaying {name}"
"""


def source_order(sources):
    ordered = []
    visiting = set()

    def visit(module):
        if module in ordered:
            return
        if module in visiting:
            raise SystemExit(f"Cyclic import through {module}")
        visiting.add(module)
        for imported in re.findall(r"^import (\S+)", sources[module], re.MULTILINE):
            if imported in sources:
                visit(imported)
            elif not imported.startswith("Mathlib."):
                raise SystemExit(f"Unknown import {imported} in {module}")
        ordered.append(module)
        visiting.remove(module)

    for module in sorted(sources):
        visit(module)
    return ordered


def dependency_check(modules):
    names = ", ".join(f"`{module}" for module in modules)
    return f"""\
open Lean in
set_option maxHeartbeats 0 in
run_cmd do
  let env ← getEnv
  let modules : List Name := [{names}]
  let declarations := env.constants.fold (init := #[]) fun names name _ =>
    if (env.getModuleIdxFor? name).any (fun i => modules.contains env.header.moduleNames[i]!)
    then names.push name
    else names
  let allowed := [`propext, `Classical.choice, `Quot.sound]
  for decl in declarations do
    let found ← Lean.collectAxioms decl
    for ax in found do
      unless allowed.contains ax do
        throwError "Unexpected dependency {{ax}} in {{decl}}"
  logInfo m!"Standard axiom whitelist checked for {{declarations.size}} declarations."
"""


def check(partial):
    lock = json.loads((HERE / "sources.json").read_text(encoding="utf-8-sig"))
    for name, expected in lock.items():
        source = HERE.parent / "manuscript/en" / name
        if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Manuscript changed: {name}")
    print(f"Checked manuscript hashes for {len(lock)} files.", flush=True)

    source_files = {p.stem: p.read_bytes() for p in HERE.glob("*.lean")}
    sources = {module: data.decode("utf-8-sig") for module, data in source_files.items()}
    for module, source in sources.items():
        match = FORBIDDEN.search(source)
        if match:
            raise SystemExit(f"Forbidden token {match.group()} in {module}")
    modules = source_order(sources)

    toolchain = os.getenv("LEAN_AUDIT_TOOLCHAIN") or subprocess.check_output(
        ["lean", "--print-prefix"], cwd=HERE, text=True, encoding="utf-8"
    ).strip()
    sysroot = Path(toolchain).resolve()
    packages = os.getenv("LEAN_AUDIT_PACKAGES")
    if packages:
        manifest = json.loads((HERE.parent / "lake-manifest.json").read_text(encoding="utf-8"))
        libraries = [
            Path(packages).resolve() / package["name"] / ".lake/build/lib/lean"
            for package in manifest["packages"]
        ]
    else:
        lake_path = os.getenv("LEAN_PATH")
        if not lake_path:
            raise SystemExit("Run this script with lake env after fetching the Mathlib cache.")
        libraries = [
            (HERE.parent / path).resolve() for path in lake_path.split(os.pathsep) if path
        ]

    with tempfile.TemporaryDirectory(prefix="firstlimit-") as tmp:
        root = Path(tmp)
        env = os.environ.copy()
        env["LEAN_NUM_THREADS"] = "3"
        env["LEAN_PATH"] = os.pathsep.join(map(str, [root, *libraries, sysroot / "lib/lean"]))
        env["PATH"] = str(sysroot / "bin") + os.pathsep + env["PATH"]
        lean = sysroot / "bin" / ("lean.exe" if os.name == "nt" else "lean")

        def run(tool, *args):
            result = subprocess.run(
                [str(lean), *args],
                cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                encoding="utf-8", errors="replace",
            )
            if result.returncode:
                raise SystemExit(result.stdout or f"{tool} exited with code {result.returncode}")
            return result.stdout

        print(run("lean", "--version").strip(), flush=True)
        for module in modules:
            (root / f"{module}.lean").write_bytes(source_files[module])
            output = run("lean", "-j3", "-o", f"{module}.olean", f"{module}.lean")
            if "warning:" in output:
                raise SystemExit(output)
            digest = hashlib.sha256((root / f"{module}.lean").read_bytes()).hexdigest()
            print(f"Built {module} {digest}", flush=True)

        audit = "import Lean\n" + "".join(f"import {module}\n" for module in modules)
        audit += TARGETS + dependency_check(modules)
        if not partial:
            audit += GOAL
        (root / "Audit.lean").write_text(audit, encoding="utf-8")
        print(run("lean", "-j3", "-o", "Audit.olean", "Audit.lean"), end="", flush=True)
        # Replay each module against its imports as leanchecker does, using the
        # known module names to avoid recursive scans of the library paths.
        (root / "Replay.lean").write_text(REPLAY, encoding="utf-8")
        replay = run("lean", "--run", "Replay.lean", *modules, "Audit")
        if any(f"replaying {name}" not in replay.splitlines() for name in [*modules, "Audit"]):
            raise SystemExit(replay or "Missing kernel replay output")
        print(replay, end="", flush=True)
        print(f"Kernel replay passed for {len(modules)} manuscript modules.", flush=True)
        if partial:
            print("Partial verification. The final theorem was not checked.", flush=True)
        else:
            print("The final statement and its root-product form were checked.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--partial", action="store_true", help="audit the modules built so far")
    check(parser.parse_args().partial)
