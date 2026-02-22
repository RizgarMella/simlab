---
phase: 06-developer-manual
plan: 02
subsystem: docs
tags: [markdown, extension-guides, physics, scenarios, terminal-ui, developer-guide]

# Dependency graph
requires:
  - phase: 06-developer-manual
    provides: "Architecture overview, module reference, data flow documentation"
provides:
  - "Step-by-step guide for adding new physics models (Samarium-149 worked example)"
  - "Step-by-step guide for adding new scenarios (Load Following worked example)"
  - "Step-by-step guide for extending terminal UI (gauges, regions, key bindings)"
  - "Complete developer manual with 6 chapters indexed in README"
affects: [07-user-manual]

# Tech tracking
tech-stack:
  added: []
  patterns: ["Extension guide format: overview, worked example with numbered steps, checklist/key rules"]

key-files:
  created:
    - docs/developer/04-extending-physics.md
    - docs/developer/05-extending-scenarios.md
    - docs/developer/06-extending-terminal.md
  modified:
    - docs/developer/README.md

key-decisions:
  - "Samarium-149 used as worked example for physics extension (realistic fission product, different behavior from Xe-135)"
  - "Load Following used as worked example for scenario extension (intermediate complexity, requires operator skill)"
  - "Terminal UI guide split into three sub-guides (gauge, region, key binding) matching different extension scales"

patterns-established:
  - "Extension guides use concrete worked examples with complete code snippets and file paths"
  - "Each guide ends with a checklist of files to modify"

requirements-completed: [DEVL-04, DEVL-05, DEVL-06]

# Metrics
duration: 5min
completed: 2026-02-22
---

# Phase 6 Plan 2: Extension Guides Summary

**Three step-by-step extension guides for physics models (Sm-149 worked example), scenarios (Load Following worked example), and terminal UI (gauges, regions, key bindings) completing the 6-chapter developer manual**

## Performance

- **Duration:** 5 min
- **Started:** 2026-02-22T08:17:18Z
- **Completed:** 2026-02-22T08:22:16Z
- **Tasks:** 2
- **Files created:** 3
- **Files modified:** 1

## Accomplishments
- Physics extension guide with 7-step walkthrough using Samarium-149 as a concrete worked example, covering constants, parameters, state vector, physics module, coupled wiring, simulator updates, and UI integration
- Scenario extension guide with 6-step walkthrough using Load Following as a concrete worked example, covering ScenarioDefinition subclass, setup/check_objective/get_status_text, and registration in SCENARIOS list
- Terminal UI extension guide with three sub-guides: adding a gauge/value to an existing region, adding a new screen region with DisplayLayout, and adding a new key binding with KEY_MAP
- Developer manual README updated with all 6 chapters linked (replacing the "planned" placeholder for extension guides)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create extension guide for new physics models and new scenarios** - `fdfca3e` (feat)
2. **Task 2: Create extension guide for terminal UI and finalize manual** - `84eaa86` (feat)

## Files Created/Modified
- `docs/developer/04-extending-physics.md` - 7-step guide for adding physics models with Sm-149 example, file modification checklist (352 lines)
- `docs/developer/05-extending-scenarios.md` - 6-step guide for adding scenarios with Load Following example, key rules section (321 lines)
- `docs/developer/06-extending-terminal.md` - Three sub-guides for terminal UI extension with curses constraints documentation (445 lines)
- `docs/developer/README.md` - Updated TOC with all 6 chapters linked

## Decisions Made
- Used Samarium-149 as the physics extension worked example because it is a real fission product absorber with fundamentally different behavior from Xe-135 (Sm-149 is stable, accumulates without decay), making it a distinct and instructive example.
- Used Load Following as the scenario worked example because it has intermediate complexity -- more interesting than a simple parameter check but does not require new physics.
- Split the terminal UI guide into three sub-guides (gauge, region, key binding) because each represents a different scale of modification with different files involved.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Developer manual is complete with all 6 chapters: architecture, module reference, data flow, and three extension guides
- Ready for Phase 07 (User Manual) or Phase 08 (Final Integration)
- All documentation uses Markdown with inline code snippets (no LaTeX math needed for developer docs)

## Self-Check: PASSED

All 3 created files verified present. README.md update verified. Both task commits (fdfca3e, 84eaa86) verified in git log.

---
*Phase: 06-developer-manual*
*Completed: 2026-02-22*
