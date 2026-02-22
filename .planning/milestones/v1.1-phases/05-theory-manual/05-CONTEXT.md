# Phase 5: Theory Manual - Context

**Gathered:** 2026-02-22
**Status:** Ready for planning

<domain>
## Phase Boundary

Complete theory manual documenting the mathematical basis of every physics model in the simulator. Covers point kinetics, reactivity feedback, subcritical multiplication, neutron detectors, fission products (Xe/I), decay heat, control rod worth, thermal-hydraulics, coolant loop, steam generator, coupled ODE system, and reactivity balance. 12 requirements (THRY-01 through THRY-12).

This phase produces documentation only — no code changes.

</domain>

<decisions>
## Implementation Decisions

### Audience & derivation depth
- Mixed audience: works for both students (learning the physics) and instructors (verifying correctness and assumptions)
- Point kinetics derivation: brief overview of the Boltzmann transport equation as context, then full step-by-step derivation starting from the neutron diffusion equation through to the point kinetics equations with 6 delayed neutron groups
- Secondary models (decay heat, thermal-hydraulics, control rod worth): full derivations for simulator-specific models; standard engineering correlations (e.g., Dittus-Boelter) stated with references, not re-derived
- No specific textbook alignment — cite relevant sources as needed per topic

### Claude's Discretion
- Document structure and chapter ordering — Claude determines the best flow based on how the physics topics naturally build on each other (physics-logical, code-module, or hybrid)
- Single document vs. separate files per chapter — Claude decides based on total length and navigability
- Repository location for the manual (e.g., docs/theory/ or docs/ flat)
- Whether to include diagrams, and if so, format (ASCII/Mermaid vs. image files) — Claude judges where diagrams add value
- Physical intuition vs. equation-focused — Claude decides per section where plain-language explanations of the physics add value vs. where the math speaks for itself
- Code traceability approach — Claude picks between inline code references, end-of-section mapping tables, or code snippets based on what best balances readability with usefulness
- Whether to call out simplifications/approximations — Claude judges which are significant enough to flag vs. obvious to the audience
- Whether to include numerical parameter values (delayed neutron fractions, heat transfer coefficients, etc.) vs. referencing code locations — Claude determines where values help understanding vs. create maintenance burden
- How to document the magic time scaler's effect on physics models — dedicated section vs. in-context discussion, based on how pervasive it is
- Notation conventions — standard nuclear engineering notation vs. code-aligned, with symbol-to-variable mapping as needed
- Symbol table approach — master nomenclature, per-section, or both, based on document length and symbol reuse
- Equation numbering — Claude determines if derivation chains benefit from numbered cross-referencing

</decisions>

<specifics>
## Specific Ideas

No specific requirements — open to standard approaches

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope

</deferred>

---

*Phase: 05-theory-manual*
*Context gathered: 2026-02-22*
