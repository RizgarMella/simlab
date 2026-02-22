---
phase: 05-theory-manual
plan: 01
subsystem: documentation
tags: [theory-manual, point-kinetics, reactivity-feedback, subcritical-multiplication, reactivity-balance, latex-math]

# Dependency graph
requires:
  - phase: 04-operations
    provides: "Complete v1.0 codebase with all physics models implemented"
provides:
  - "Theory manual README with master table of contents and notation conventions"
  - "Introduction chapter with state vector, unit conventions, and simplifications"
  - "Point kinetics chapter with full derivation from transport equation to 6-group delayed neutron equations"
  - "Reactivity feedback chapter with FTC (Doppler) and MTC derivations"
  - "Subcritical multiplication chapter with equilibrium derivation and 1/M method"
  - "Reactivity balance chapter with total rho equation and balance tables"
affects: [05-02, 05-03, 06-developer-manual, 08-lesson-plans]

# Tech tracking
tech-stack:
  added: []
  patterns: ["LaTeX math in Markdown for equations", "code traceability tables mapping equations to source files", "end-of-chapter navigation links"]

key-files:
  created:
    - docs/theory/README.md
    - docs/theory/01-introduction.md
    - docs/theory/02-point-kinetics.md
    - docs/theory/03-reactivity-feedback.md
    - docs/theory/04-subcritical-multiplication.md
    - docs/theory/12-reactivity-balance.md
  modified: []

key-decisions:
  - "Used end-of-section mapping table format for code traceability (equation -> function -> file)"
  - "Separate files per chapter for navigability (12 planned chapters total)"
  - "Notation conventions table in README maps LaTeX symbols to code variable names"
  - "Chapters 5-11 listed in README as placeholders with plan references"

patterns-established:
  - "Chapter structure: physical context -> derivation -> parameters -> intuition -> code traceability"
  - "Boxed equations for key results using LaTeX \\boxed{}"
  - "Navigation links at bottom of each chapter (Previous/Next)"

requirements-completed: [THRY-01, THRY-02, THRY-03, THRY-12]

# Metrics
duration: 8min
completed: 2026-02-22
---

# Phase 5 Plan 01: Foundational Theory Manual Chapters Summary

**Point kinetics derived from transport equation with 6 delayed neutron groups, Doppler/MTC feedback derivations, subcritical multiplication equilibrium, and complete reactivity balance accounting across 6 files**

## Performance

- **Duration:** 8 min
- **Started:** 2026-02-22T07:36:30Z
- **Completed:** 2026-02-22T07:44:09Z
- **Tasks:** 2
- **Files created:** 6

## Accomplishments
- Complete point kinetics derivation chain: Boltzmann transport -> diffusion approximation -> point kinetics with adjoint weighting -> 6-group delayed neutron equations with all symbols defined and Keepin parameter table
- Fuel temperature coefficient (Doppler broadening) and moderator temperature coefficient (MTC) derived with physical mechanisms, linear models, numerical examples, and the "natural thermostat" intuition
- Subcritical multiplication derived from point kinetics steady state, 1/M method explained, cold shutdown equilibrium computed numerically, and core_excess necessity justified
- Total reactivity balance equation with all 6 contributions, balance tables at 3 operating points (cold shutdown, just critical, full power), and the initialize_at_power algorithm documented

## Task Commits

Each task was committed atomically:

1. **Task 1: Create theory manual structure and foundational chapters** - `c61b544` (feat)
2. **Task 2: Write subcritical multiplication and reactivity balance chapters** - `7400c0d` (feat)

## Files Created/Modified
- `docs/theory/README.md` - Master table of contents for all 12 theory manual chapters with notation conventions and symbol mapping
- `docs/theory/01-introduction.md` - Chapter 1: physics scope, 15-element state vector, unit conventions, key simplifications table
- `docs/theory/02-point-kinetics.md` - Chapter 2: full derivation from transport equation to point kinetics, Keepin 6-group parameters, prompt jump, external source
- `docs/theory/03-reactivity-feedback.md` - Chapter 3: Doppler coefficient (FTC), moderator temperature coefficient (MTC), natural thermostat behavior
- `docs/theory/04-subcritical-multiplication.md` - Chapter 4: subcritical equilibrium, 1/M method, cold shutdown initialization, core_excess justification
- `docs/theory/12-reactivity-balance.md` - Chapter 12: total reactivity balance, balance tables at 3 operating points, initialize_at_power algorithm

## Decisions Made
- Used end-of-section mapping table format for code traceability (equation -> function -> file) rather than inline code references
- Separate Markdown files per chapter rather than a single document for better navigability
- Placed notation conventions in README with full symbol-to-variable mapping table
- Listed future chapters (5-11) in README as placeholders referencing their plan numbers
- Included "boxed" LaTeX for key results to highlight the most important equations

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Theory manual structure established; plans 05-02 and 05-03 can fill in chapters 5-11
- README table of contents already has placeholders for all remaining chapters
- Code traceability pattern and chapter structure template are established for consistency

## Self-Check: PASSED

- All 6 documentation files exist in docs/theory/
- SUMMARY.md exists in .planning/phases/05-theory-manual/
- Commit c61b544 (Task 1) verified in git log
- Commit 7400c0d (Task 2) verified in git log

---
*Phase: 05-theory-manual*
*Completed: 2026-02-22*
