---
name: local-lean4human-formalize
description: Use by default to formalize a source proposition, develop or repair a Lean proof or disproof, or diagnose Lean elaboration in a Lean4Human problem repository. Reuse TrureTuring's formalization skills with the topic's pinned Mathesis environment.
---

# Formalize in a Lean4Human problem repository

Read the formalization and collaboration section of `PROJECT.md`. Topic paths below are relative to the topic repository root.

1. Read the exact source and Lean target named by `lean/targets.json`, or the supplied source when preparing a new target. Identify whether the work is target preparation or a proof of an admitted target. Follow `lean/PROPOSITION.md` for preparation or `lean/PROOF_SUBMISSION.md` for an admitted target.
2. Open the pinned TrureTuring `skills/codex-formalize/SKILL.md` before writing Lean. Apply **Echo the statement before proving it** and **Search the library before proving**. Map every quantifier, domain, hypothesis and conclusion to Lean. Search by statement shape in the topic's pinned Mathlib and use TrureTuring's frozen declarations and OmegaMath as additional leads. Reuse a result only after checking the exact application with the topic's admitted imports and axioms. For slow or failing elaboration caused by resource use, also load `skills/lean-optimize/SKILL.md` and its `references/techniques.md` as needed. Resolve relative upstream links at the same commit. Read the files directly from GitHub or use `git show <commit>:<path>` in an existing upstream checkout that contains the commit. [Pinned TrureTuring source](https://github.com/the-omega-institute/trureturing/tree/bd3a269e8a59ce4a22434cb53d05e6df7eceb2e1)
3. For an admitted target, keep the exact statement and environment fixed. Work in its registered `Solution.lean` and allowed `Modules/` files. Use the topic's required proof or disproof declaration. TrureTuring's D5, Scribe, deposit and freeze procedures belong to separately scoped work in that repository. When an upstream source cannot be read, report the missing input and continue with the topic's available repository and Lean evidence.
4. Use the local validation instructions in `lean/PROOF_SUBMISSION.md`. Record which checks ran and their results. Link the original Mathesis proof receipt when it exists. Leave the formal outcome open when the applicable checks have yet to establish it.
5. When preparing a proof PR, use the submission guide’s PR body and list any incorporated third-party sources and licenses. Leave the CC BY 4.0 declaration for the contributor to confirm.
