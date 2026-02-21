# Stack Research: SimLab Command-Line PWR Simulator

> Research date: 2026-02-21
> Context: Greenfield Python project -- real-time command-line nuclear reactor simulator with point kinetics, thermal-hydraulics, and retro 1970s terminal UI.

---

## 1. Terminal UI Layer

### Recommendation: **Textual** ~1.x (via Rich)
**Confidence: HIGH**

| Option | Verdict | Rationale |
|--------|---------|-----------|
| **Textual** (textualize/textual) | **USE THIS** | Full widget-based TUI framework built on Rich. Supports CSS-like styling, reactive data binding, layout containers, timers, and custom widgets. Cross-platform (Windows, macOS, Linux) without requiring curses. The widget model maps directly to the simulator's panels: a gauge widget, a log panel, a status bar, a control indicator. Handles key bindings declaratively. |
| **Rich** (textualize/rich) | **USE AS DEPENDENCY** | Textual is built on Rich, so you get Rich's rendering for free -- styled text, tables, progress bars, panels, and Live display. Rich alone could work for simpler output but lacks Textual's input handling and layout management. |
| **curses / windows-curses** | **DO NOT USE** | The stdlib `curses` module requires `windows-curses` on Windows and has a painful API: manual coordinate math, no layout engine, raw terminal escape codes. Every widget must be hand-rolled. It would consume the majority of development time on UI plumbing instead of physics. The 1970s aesthetic is about how the text *looks*, not about using 1970s-era APIs. |
| **blessed** | **DO NOT USE** | A thin wrapper over curses. Better API than raw curses but still fundamentally cursor-addressed. No widget system, no layout engine, no reactive updates. You'd still build everything from scratch. Also has sporadic maintenance. |
| **urwid** | **DO NOT USE** | Mature curses-based TUI framework but aging API design, poor Windows support, and a steep learning curve. Textual supersedes it in every dimension relevant to this project. |

**Why Textual specifically:**
- **Cross-platform without pain.** The PROJECT.md requires Windows Terminal, iTerm2, and Linux terminal support. Textual handles all three natively -- no `windows-curses` hacks.
- **Declarative key bindings.** Define `BINDINGS = [("r", "raise_rods", "Raise Rods")]` and Textual routes input. This is exactly what the simulator needs for rod control, throttle, and time warp keys.
- **CSS-like theming.** The 1970s mainframe aesthetic (green-on-black, uppercase headers, blinking critical values) maps to Textual CSS: `color: green; text-style: bold blink; text-transform: uppercase;`.
- **Built-in timers.** `self.set_interval(0.1, self.update_display)` gives you the real-time update loop for gauges without threading complexity.
- **Rich renderables as widgets.** You can embed Rich tables, progress bars, and styled text directly inside Textual containers.

**Version note:** Textual has been stable at 1.x since late 2024. Pin to `textual>=1.0,<2.0`. Rich is a transitive dependency; pin `rich>=13.0,<15.0`.

---

## 2. Numerical Computation

### Recommendation: **NumPy** ~2.x for ODE state vectors; **SciPy** `integrate.solve_ivp` for stiff ODE solving
**Confidence: HIGH**

| Option | Verdict | Rationale |
|--------|---------|-----------|
| **NumPy** | **USE THIS** | Point kinetics with 6 delayed neutron groups produces a 7+ element state vector (neutron population + 6 precursor concentrations). Add Xe-135, I-135, fuel temp, coolant temp, and you have ~12 coupled ODEs. NumPy array operations on these vectors are cleaner and faster than pure Python lists. Not strictly necessary for 12 equations, but the code clarity benefit is significant. |
| **SciPy solve_ivp** | **USE THIS** | The point kinetics equations are *stiff* -- neutron lifetime is ~10^-5 seconds while delayed neutron precursor half-lives are ~0.2-55 seconds. Stiff ODEs require implicit solvers (BDF, Radau) or you need absurdly small timesteps with explicit Euler. SciPy's `solve_ivp` with `method='BDF'` or `method='Radau'` handles this correctly. Rolling your own stiff solver is an unnecessary risk. |
| **Pure Python (no NumPy)** | **DO NOT USE** | The PROJECT.md says "no heavy dependencies" but NumPy is not heavy -- it's the de facto standard. Writing 12 coupled ODEs with pure Python lists leads to error-prone index juggling. The physics code would be harder to read, harder to debug, and harder to extend. |
| **Custom Euler/RK4 integrator** | **DO NOT USE** | Explicit methods (Euler, RK4) are unstable on stiff systems unless the timestep is extremely small (microseconds for point kinetics). This destroys real-time performance or produces wrong answers. Use SciPy's adaptive stiff solvers. |
| **SymPy** | **DO NOT USE** | Symbolic math library. Overkill -- the equations are known analytically and just need numerical integration. |
| **JAX / PyTorch** | **DO NOT USE** | GPU-accelerated array frameworks. Massive overkill for 12 ODEs. Adds enormous dependency weight and complexity. |

**Why SciPy's stiff solver matters:**
The point kinetics equations have eigenvalues spanning ~6 orders of magnitude (prompt neutron lifetime ~25 microseconds vs longest delayed group half-life ~55 seconds). This is the textbook definition of a stiff system. An explicit RK4 solver would need dt < ~10^-5 s to stay stable, meaning 100,000 steps per simulated second. SciPy's BDF solver adapts its step size and handles this automatically, letting the simulation run at real-time with minimal CPU.

**Version note:** Pin `numpy>=2.0,<3.0` and `scipy>=1.14,<2.0`. Both are mature and stable.

---

## 3. Real-Time Simulation Loop

### Recommendation: **Textual's built-in timer system** with a physics engine class
**Confidence: HIGH**

The simulation needs two distinct tick rates:
1. **Physics tick** (~50-100 Hz effective via adaptive ODE solver): Advance the reactor state by dt seconds of simulated time.
2. **Display tick** (~10 Hz): Refresh the terminal UI with current state.

| Approach | Verdict | Rationale |
|----------|---------|-----------|
| **Textual `set_interval` timers** | **USE THIS** | Textual runs an async event loop internally. `set_interval(1/10, self.update_display)` fires 10 times per second for display refresh. A separate `set_interval(1/50, self.physics_step)` advances the simulation. This avoids manual threading entirely. |
| **asyncio event loop (manual)** | **FALLBACK** | If you need finer control than Textual timers provide, you can use `asyncio.create_task` inside Textual's async context. But Textual timers should suffice. |
| **threading.Thread for physics** | **DO NOT USE** | Introduces shared mutable state between the physics thread and the UI thread. Requires locks, risks race conditions, and makes debugging miserable. The GIL mitigates some issues but doesn't eliminate them. Textual's async model is simpler and sufficient. |
| **multiprocessing** | **DO NOT USE** | 12 ODEs do not need a separate process. The IPC overhead and complexity far exceed any performance benefit. |

**Time warp implementation:**
The time warp feature (1x, 10x, 100x) is implemented by scaling the dt passed to the ODE solver. At 1x, each physics tick advances by `wall_clock_dt * 1`. At 100x, each tick advances by `wall_clock_dt * 100`. The ODE solver handles the larger steps internally with sub-stepping. This is clean and does not require changing tick rates.

---

## 4. Project Structure and Tooling

### Recommendation: **uv** for project management, **pytest** for testing
**Confidence: HIGH**

| Tool | Verdict | Rationale |
|------|---------|-----------|
| **uv** | **USE THIS** | Modern Python project manager (from Astral, makers of ruff). Handles virtual environment creation, dependency resolution, and lockfiles in a single tool. Dramatically faster than pip. Use `uv init`, `uv add textual numpy scipy`, `uv run python -m simlab`. |
| **pytest** | **USE THIS** | Standard testing framework. The physics engine must be testable independently of the UI -- pytest makes this straightforward. Test that the ODE solver produces expected neutron populations for known reactivity insertions. |
| **ruff** | **USE THIS** | Fast Python linter and formatter (also from Astral). Replaces flake8, isort, and black in one tool. Keeps code clean during development. |
| **pip + venv (manual)** | **DO NOT USE** | Works but `uv` is strictly better -- faster, handles lockfiles, and the `uv run` command eliminates "forgot to activate venv" issues. |
| **poetry** | **DO NOT USE** | Slower than uv, more complex configuration, and the resolver can be frustrating. uv has superseded it for new projects. |
| **conda** | **DO NOT USE** | Designed for data science environments with compiled C dependencies. NumPy and SciPy install fine via pip/uv with prebuilt wheels. Conda adds unnecessary environment complexity. |

**Version note:** `uv>=0.5`, `pytest>=8.0`, `ruff>=0.8`.

---

## 5. Key Input Handling

### Recommendation: **Textual's built-in key binding system**
**Confidence: HIGH**

Textual provides declarative key bindings that map directly to the simulator's control scheme:

```python
BINDINGS = [
    Binding("up", "rod_group_raise", "Raise Rods", priority=True),
    Binding("down", "rod_group_lower", "Lower Rods", priority=True),
    Binding("right", "throttle_open", "Open Throttle"),
    Binding("left", "throttle_close", "Close Throttle"),
    Binding("1", "select_rod_group_1", "Rod Group 1"),
    Binding("2", "select_rod_group_2", "Rod Group 2"),
    Binding("plus", "time_warp_up", "Speed Up"),
    Binding("minus", "time_warp_down", "Slow Down"),
]
```

No additional library needed. Textual handles raw key events, modifier keys, and key repeat across all target platforms.

| Option | Verdict | Rationale |
|--------|---------|-----------|
| **Textual bindings** | **USE THIS** | Declarative, cross-platform, integrated with the widget focus system. Handles key-up/key-down, repeats, and priority routing. |
| **pynput** | **DO NOT USE** | Global keyboard listener -- captures keys even when the terminal is not focused. Wrong abstraction for a TUI app. Also requires root on some Linux configs. |
| **keyboard** | **DO NOT USE** | Same problem as pynput -- global hooks, not terminal-scoped. Also has licensing concerns. |
| **readchar** | **DO NOT USE** | Blocking single-key reader. Incompatible with an async event loop. |

---

## 6. Audio (Optional, Future)

### Recommendation: **None for MVP** -- revisit if desired
**Confidence: MEDIUM**

The PROJECT.md does not mention audio, but a reactor simulator could benefit from Geiger counter clicks or alarm sounds. If this becomes desired later:

| Option | Notes |
|--------|-------|
| **simpleaudio** | Lightweight WAV playback. No dependencies beyond system audio. |
| **Terminal bell** | `\a` character -- the most 1970s-authentic option. Textual supports `self.bell()`. |

For the retro aesthetic, the terminal bell (`\a`) for alarms is both authentic and zero-dependency.

---

## 7. What NOT to Install

These commonly appear in "Python TUI" searches but are wrong for this project:

| Library | Why Not |
|---------|---------|
| **pygame** | Game framework with its own window -- not a terminal app. |
| **prompt_toolkit** | Designed for building interactive command prompts (like IPython), not full-screen TUI dashboards. |
| **click / typer** | CLI argument parsers. Useful for the entry point (`simlab --scenario startup`) but not for the real-time interactive UI. Could add typer for CLI argument parsing if needed, but it's optional. |
| **matplotlib** | Cannot render in a terminal. The ASCII bar gauges are built with Rich/Textual renderables. |
| **plotext** | Terminal plotting library. Tempting for gauges but overkill -- Rich progress bars and custom Textual widgets give more control over the retro aesthetic. |

---

## 8. Final Stack Summary

| Layer | Library | Version | Confidence |
|-------|---------|---------|------------|
| **Terminal UI framework** | Textual | >=1.0, <2.0 | HIGH |
| **Rich text rendering** | Rich (transitive via Textual) | >=13.0, <15.0 | HIGH |
| **Numerical arrays** | NumPy | >=2.0, <3.0 | HIGH |
| **ODE integration (stiff solver)** | SciPy | >=1.14, <2.0 | HIGH |
| **Project management** | uv | >=0.5 | HIGH |
| **Testing** | pytest | >=8.0 | HIGH |
| **Linting/formatting** | ruff | >=0.8 | HIGH |
| **Python version** | CPython | >=3.10 | HIGH (per PROJECT.md constraint) |

### Dependency count: 3 direct runtime dependencies
```
textual >= 1.0, < 2.0    # brings rich as transitive dep
numpy >= 2.0, < 3.0
scipy >= 1.14, < 2.0
```

### Dev dependencies: 2
```
pytest >= 8.0
ruff >= 0.8
```

---

## 9. Architecture Implications for Roadmap

The stack choices directly shape the module boundaries:

1. **`simlab/physics/`** -- Pure NumPy/SciPy. No UI imports. Contains the ODE system (point kinetics + thermal-hydraulics), xenon model, rod worth curves, and the integrator wrapper. Fully testable with pytest against known analytical solutions.

2. **`simlab/ui/`** -- Pure Textual. No physics imports except reading state. Contains the App class, screen layout, custom gauge widgets, key bindings, and display update logic.

3. **`simlab/engine.py`** -- The bridge. Owns the simulation state dataclass, calls the physics solver, and exposes state to the UI via reactive attributes or a shared state object.

This separation means the physics can be developed and tested before any UI exists, and the UI can be styled and iterated without touching the physics.

---

## 10. Risks and Mitigations

| Risk | Likelihood | Mitigation |
|------|-----------|------------|
| Textual timer resolution too coarse for physics | LOW | SciPy's adaptive solver compensates -- even if the timer fires irregularly, the solver integrates accurately over whatever dt is provided. |
| Stiff solver too slow for real-time at 100x warp | LOW | 12 ODEs is trivial for BDF. Profile early and fall back to semi-implicit Euler if needed. |
| Textual CSS cannot achieve exact 1970s aesthetic | LOW | Textual supports custom Rich renderables -- worst case, build gauge widgets with raw ANSI escape sequences inside a Textual Static widget. |
| NumPy/SciPy feel "heavy" for what was described as a lightweight project | LOW | These are the standard scientific Python stack. They install in seconds via uv, add ~30 MB, and eliminate entire categories of numerical bugs. The alternative (hand-rolling a stiff ODE solver in pure Python) is far riskier. |

---

*Research complete. This document feeds into roadmap creation.*
