# SimLab Developer Manual

**Architecture, Module Reference, and Extension Guides for the SimLab PWR Simulator**

This manual provides the technical reference material a developer needs to understand, maintain, and extend the SimLab command-line Pressurized Water Reactor simulator. It covers the codebase structure from high-level architecture down to individual module interfaces, documents the data flow through the system, and provides step-by-step guides for common extension tasks.

## Audience

This manual is for developers who want to:

- **Understand** how the simulator is structured and why architectural decisions were made
- **Maintain** the codebase by tracing bugs through the physics pipeline and rendering stack
- **Extend** the simulator with new physics models, scenarios, or terminal UI elements

Familiarity with Python and basic ODE concepts is assumed. For the mathematical derivations behind each physics model, see the [Theory Manual](../theory/).

## Chapters

1. **[Architecture Overview](01-architecture.md)** -- High-level component diagram, package purposes, design principles, and dependency structure

2. **[Module Reference](02-module-reference.md)** -- Module-by-module documentation for all 42 source files: purpose, key classes/functions, interfaces

3. **[Data Flow](03-data-flow.md)** -- Physics tick walkthrough, coupling diagram, rendering path, and input handling path

4. **[Adding a New Physics Model](04-extending-physics.md)** -- Three integration patterns (ODE extension, auxiliary state, read-only observer) with Samarium-149 actual implementation as worked example

5. **[Adding a New Scenario](05-extending-scenarios.md)** -- Step-by-step guide with Load Following worked example: ScenarioDefinition subclass, setup/check_objective/get_status_text, registration

6. **[Extending the Terminal UI](06-extending-terminal.md)** -- Three guides: adding gauges/values, adding screen regions, adding key bindings; curses constraints and patterns

## Build, Install, and Test Instructions

### Prerequisites

- **Python 3.10+** (uses `from __future__ import annotations`, dataclasses, `match` expressions)
- **`windows-curses`** on Windows only (`pip install windows-curses`) -- the standard `curses` module ships with Python on macOS and Linux

No external scientific libraries are required. SimLab is pure Python with zero dependencies beyond the standard library (plus `windows-curses` on Windows).

### Installation

Clone the repository:

```
git clone <repository-url>
cd simlab
```

No package manager setup is needed. There is no `setup.py`, `pyproject.toml`, or `requirements.txt` because the simulator has no external dependencies. The source is run directly from the repository.

On Windows, install the curses binding:

```
pip install windows-curses
```

### Running the Simulator

SimLab is invoked as a Python module from the repository root:

```
python -m simlab                   # Launch sandbox mode (default)
python -m simlab --scenario 1      # Launch Scenario 1: Startup to Power
python -m simlab --scenario 2      # Launch Scenario 2: Xenon Transient
python -m simlab --scenario 3      # Launch Scenario 3: Emergency Shutdown
python -m simlab --test            # Run physics validation test harness
```

**Sandbox mode** starts the reactor at cold shutdown with all controls available. The operator has full manual control plus the go-critical automation.

**Scenario mode** configures specific initial conditions and checks mission objectives (win/lose conditions) each frame. Pass `--scenario N` where N is 1, 2, or 3.

**Test harness** (`--test`) runs the Phase 1 and Phase 2 physics validation scenarios with assertions. This exercises the neutronics, thermal-hydraulics, control rod, xenon transient, decay heat, and detector models without launching the curses terminal interface.

### Testing and Validation

SimLab does not use a formal test framework (pytest, unittest). Validation is performed through two mechanisms:

1. **`--test` flag**: Runs `main.py:run_tests()`, which executes 7 automated scenarios with `assert` statements covering subcritical multiplication, power operation with feedback, SCRAM dynamics, time warp, xenon transients, decay heat persistence, and detector range transitions.

2. **`if __name__ == "__main__"` self-test blocks**: Most physics modules include a self-test block at the bottom of the file that can be run directly:
   ```
   python -m simlab.physics.neutronics
   python -m simlab.physics.reactivity
   python -m simlab.physics.control_rods
   python -m simlab.physics.thermal
   python -m simlab.physics.xenon
   python -m simlab.physics.decay_heat
   python -m simlab.physics.instruments
   python -m simlab.engine.integrator
   python -m simlab.automation.go_critical
   python -m simlab.scenarios.base
   ```

Each self-test prints diagnostic output and runs assertions that verify correctness.

## Navigation

- **Next:** [Chapter 1: Architecture Overview](01-architecture.md)
- **Theory Manual:** [../theory/](../theory/) -- Mathematical derivations of all physics models
- **User Manual:** ../user/ *(planned)*

---

*SimLab Developer Manual -- generated for SimLab v2.0*
*See also: [Theory Manual](../theory/)*
