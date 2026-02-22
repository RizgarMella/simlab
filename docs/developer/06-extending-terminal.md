# Chapter 6: Extending the Terminal UI

**Previous:** [Adding a New Scenario](05-extending-scenarios.md)

---

## Overview

The terminal UI uses Python's `curses` library with a windowed layout manager. All rendering is single-threaded and happens in the `render_frame()` function in `terminal/display.py`. New UI elements are added as sub-render functions within the display module.

The UI follows a retro 1970s mainframe aesthetic: uppercase headers, color for status indication (green/yellow/red), fixed-width gauge alignment, and no box-drawing characters.

## Architecture Recap

The terminal package has five modules, each with a single responsibility:

| Module | Purpose |
|--------|---------|
| `gauges.py` | Rendering primitives: `draw_bar()`, `draw_log_bar()`, `draw_value()`, `status_color()`, `init_colors()`, `format_sim_time()` |
| `event_log.py` | Circular buffer event log with `EventLog` class (add/render) |
| `display.py` | Window layout manager (`DisplayLayout`) and `render_frame()` orchestrator with `_render_*` sub-functions |
| `input_handler.py` | Keyboard dispatch: `KEY_MAP` dict, `handle_input()`, `format_key_legend()` |
| `app.py` | Main loop wiring: `run()` entry point, `main_loop()` frame loop |

**Data flow:** `app.py:main_loop()` calls `render_frame(layout, sim, event_log, mode_text)` at ~10 FPS. `render_frame()` reads all display values from the `Simulator`, calls each `_render_*` sub-function, and finishes with `curses.doupdate()` for an atomic screen update.

---

## Guide 1: Adding a New Gauge or Display Value

Use this when you want to add a new numeric readout or bar gauge to an existing screen region (e.g., showing samarium worth alongside xenon worth).

### Step 1: Add Rendering Logic in the Appropriate `_render_*` Function

Each screen region has its own sub-render function in `display.py`:

| Region | Function | Rows | Content |
|--------|----------|------|---------|
| Header | `_render_header()` | 3 | Title, clock, time warp, mode text |
| Power | `_render_power()` | 4 | Log-scale power gauge, detector readout |
| Temperatures | `_render_temperatures()` | 5 | T_fuel, T_hot, T_cold, T_ave bar gauges |
| Control Rods | `_render_rods()` | 4 | Group 1 and Group 2 position gauges |
| Steam/Xenon | `_render_steam_xenon()` | 4 | Throttle gauge, xenon worth, decay heat |
| Event Log | `_render_event_log()` | variable | Scrolling timestamped events |
| Key Legend | `_render_legend()` | 2 | Key bindings strip |

**To add a value to an existing region**, find the appropriate `_render_*` function and add a rendering call. For example, to add samarium worth below xenon worth in the Steam/Xenon region:

```python
def _render_steam_xenon(win, throttle_pct, xenon_worth_pcm, decay_heat_pct,
                        sm_worth_pcm):  # NEW parameter
    # ... existing rendering (rows 0-3) ...

    # Samarium worth (row 4)
    sm_attr = curses.color_pair(DEFAULT)
    draw_value(win, 4, 1, "SM-149 WORTH", sm_worth_pcm, "{:+8.1f} PCM", sm_attr)
```

If adding a row, increase the region's height constant at the top of `display.py`:

```python
STEAM_XENON_H: int = 5  # was 4, now 5 to accommodate SM-149
```

**Using gauge rendering primitives** from `gauges.py`:

```python
# Linear bar gauge: [########............]  72.3%
draw_bar(win, row, col, "LABEL", value, max_val, bar_width, color_attr, "suffix")

# Logarithmic bar gauge (spans decades): [########............]
draw_log_bar(win, row, col, "LABEL", value, log_min, log_max, bar_width, color_attr, "suffix")

# Numeric value display: LABEL  formatted_value
draw_value(win, row, col, "LABEL", value, "{:7.1f} C", color_attr)
```

**Using `status_color()` for threshold-based coloring:**

```python
from simlab.terminal.gauges import status_color

# Returns NORMAL (green) / WARNING (yellow) / ALARM (red+bold) curses attribute
color = status_color(value, warn_threshold=800.0, alarm_threshold=1000.0)
```

**Gauge label alignment:** Labels are right-justified to `LABEL_WIDTH` (12 characters). This ensures all bar gauges align vertically. If your label is longer than 12 characters, it will push the gauge right -- keep labels concise and uppercase.

### Step 2: Pass New Data from the Simulator

If the new gauge displays data not already extracted in `render_frame()`, you need to add it there. The `render_frame()` function reads all display values from the `Simulator` before calling sub-render functions:

```python
def render_frame(layout, sim, event_log, mode_text=""):
    state = sim.state
    params = sim.params

    # Existing data extraction:
    power_n = state.n                          # Neutron population
    T_fuel = state.T_fuel                      # Fuel temperature
    T_hot = state.T_hot                        # Hot leg temperature
    T_cold = state.T_cold                      # Cold leg temperature
    rod1_pos = sim.rod1.position               # Rod group 1 position
    throttle_pct = sim.sg_heat_fraction * 100  # Throttle percentage
    xenon_worth_pcm = to_pcm(sim.get_xenon_worth())
    decay_heat_pct = sim.get_decay_heat_fraction() * 100

    # NEW: Add samarium worth
    sm_worth_pcm = to_pcm(sim.get_samarium_worth())

    # Pass to sub-render function
    _render_steam_xenon(layout.steam_xenon_win, throttle_pct,
                        xenon_worth_pcm, decay_heat_pct, sm_worth_pcm)
```

**Available Simulator accessors:**

| Accessor | Returns | Type |
|----------|---------|------|
| `sim.state` | Full `ReactorState` dataclass | `ReactorState` |
| `sim.state.n` | Neutron population (0-1 normalized) | `float` |
| `sim.state.T_fuel` | Fuel temperature (degC) | `float` |
| `sim.state.T_hot` / `T_cold` | Coolant temperatures (degC) | `float` |
| `sim.state.I_135` / `Xe_135` | Xenon/Iodine concentrations | `float` |
| `sim.state.sim_time` | Simulation clock (seconds) | `float` |
| `sim.rod1` / `sim.rod2` | Control rod groups | `ControlRodGroup` |
| `sim.rod1.position` | Rod step position (0=in, 228=out) | `int` |
| `sim.rod1.is_scrammed` | Whether SCRAM is active | `bool` |
| `sim.get_power_percent()` | Power as percentage | `float` |
| `sim.get_reactivity_breakdown()` | Dict of reactivity terms (dk/k) | `dict[str, float]` |
| `sim.get_xenon_worth()` | Xenon reactivity (dk/k) | `float` |
| `sim.get_decay_heat_fraction()` | Decay heat fraction | `float` |
| `sim.params` | `ReactorParams` with all constants | `ReactorParams` |

For new physics models, add a getter method to the `Simulator` class first (e.g., `get_samarium_worth()`), then call it in `render_frame()`.

---

## Guide 2: Adding a New Screen Region

Use this when you need a new visual section that does not fit into any existing region (e.g., a reactivity breakdown panel, a trend graph, or a new system display).

### Step 1: Update `DisplayLayout` to Allocate a New Window

Open `display.py` and modify the layout constants and window creation:

**1a. Add a height constant** for the new region:

```python
REACTIVITY_H: int = 5  # 1 header + 4 data rows
```

**1b. Update `_FIXED_H`** to include the new region:

```python
_FIXED_H = HEADER_H + POWER_H + TEMP_H + ROD_H + STEAM_XENON_H + REACTIVITY_H + LEGEND_H
```

**1c. Add a window attribute** in `DisplayLayout._create_windows()`:

```python
def _create_windows(self, stdscr):
    height, width = stdscr.getmaxyx()

    if height < MIN_HEIGHT or width < MIN_WIDTH:
        raise TerminalTooSmall(height, width)

    event_h = height - _FIXED_H
    if event_h < 2:
        event_h = 2

    y = 0
    self.header_win = curses.newwin(HEADER_H, width, y, 0)
    y += HEADER_H

    self.power_win = curses.newwin(POWER_H, width, y, 0)
    y += POWER_H

    self.temp_win = curses.newwin(TEMP_H, width, y, 0)
    y += TEMP_H

    self.rod_win = curses.newwin(ROD_H, width, y, 0)
    y += ROD_H

    self.steam_xenon_win = curses.newwin(STEAM_XENON_H, width, y, 0)
    y += STEAM_XENON_H

    # NEW: Reactivity region
    self.reactivity_win = curses.newwin(REACTIVITY_H, width, y, 0)
    y += REACTIVITY_H

    self.event_win = curses.newwin(event_h, width, y, 0)
    y += event_h

    legend_y = height - LEGEND_H
    self.legend_win = curses.newwin(LEGEND_H, width, legend_y, 0)
```

Windows are created with `curses.newwin(height, width, y, x)` and stacked top-to-bottom by incrementing the `y` position. The event log region fills whatever vertical space remains after all fixed-height regions.

### Step 2: Create a `_render_*` Sub-Function

Follow the erase-draw-noutrefresh pattern used by all existing sub-render functions:

```python
def _render_reactivity(
    win: curses.window,
    breakdown: dict[str, float],
) -> None:
    """Render the reactivity breakdown region.

    Shows individual reactivity contributions in pcm.
    """
    win.erase()  # Clear previous frame
    _, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    # Section header (row 0)
    try:
        win.addnstr(0, 1, "REACTIVITY BREAKDOWN", width - 2, header_attr)
    except curses.error:
        pass

    # Data rows (rows 1-4)
    row = 1
    for key in ("core", "rod1", "rod2", "doppler", "moderator", "xenon"):
        if row >= 5:
            break
        pcm = breakdown.get(key, 0.0) * 1e5
        draw_value(win, row, 1, key.upper(), pcm, "{:+8.1f} PCM",
                   curses.color_pair(DEFAULT))
        row += 1

    win.noutrefresh()  # Mark for batch update (NOT refresh())
```

**Critical pattern:** Always call `win.noutrefresh()` at the end, NOT `win.refresh()`. The `render_frame()` function calls `curses.doupdate()` once after all sub-render functions complete, producing an atomic screen update with no flicker.

### Step 3: Register the Call in `render_frame()`

Add the call to `render_frame()` alongside the other sub-render calls:

```python
def render_frame(layout, sim, event_log, mode_text=""):
    # ... existing data extraction ...

    # NEW: Get reactivity breakdown
    breakdown = sim.get_reactivity_breakdown()

    # Render each region (order matches screen top-to-bottom)
    _render_header(layout.header_win, sim_time, time_warp, mode_text)
    _render_power(layout.power_win, power_n, params)
    _render_temperatures(layout.temp_win, T_fuel, T_hot, T_cold, T_ave, T_secondary)
    _render_rods(layout.rod_win, rod1_pos, rod1_total, rod1_scrammed,
                 rod2_pos, rod2_total, rod2_scrammed)
    _render_steam_xenon(layout.steam_xenon_win, throttle_pct, xenon_worth_pcm,
                        decay_heat_pct)
    _render_reactivity(layout.reactivity_win, breakdown)  # NEW
    _render_event_log(layout.event_win, event_log)
    _render_legend(layout.legend_win)

    curses.doupdate()  # Atomic screen update
```

### Step 4: Update Minimum Terminal Dimensions if Needed

If the new region increases the total fixed height beyond what fits in 24 rows, update `MIN_HEIGHT`:

```python
MIN_HEIGHT: int = 29  # was 24, increased by REACTIVITY_H (5 rows)
```

**Check:** Sum all `*_H` constants plus at least 2 rows for the event log. If the sum exceeds `MIN_HEIGHT`, increase it.

---

## Guide 3: Adding a New Key Binding

Use this when you want to add a new keyboard command (e.g., a key to toggle a display panel, cycle a parameter, or trigger a simulator action).

### Step 1: Add Entry to `KEY_MAP` in `input_handler.py`

The `KEY_MAP` dictionary maps `ord(key)` to `(label, action_name)` tuples:

```python
KEY_MAP: dict[int, tuple[str, str]] = {
    ord('w'): ("ROD 1 RAISE", "rod1_out"),
    ord('s'): ("ROD 1 LOWER", "rod1_in"),
    ord('e'): ("ROD 2 RAISE", "rod2_out"),
    ord('d'): ("ROD 2 LOWER", "rod2_in"),
    ord('r'): ("THROTTLE OPEN", "throttle_up"),
    ord('f'): ("THROTTLE CLOSE", "throttle_down"),
    ord('t'): ("TIME WARP", "time_warp"),
    ord('g'): ("GO CRITICAL", "go_critical"),
    ord(' '): ("SCRAM", "scram"),
    ord('q'): ("QUIT", "quit"),

    # NEW: Toggle xenon speed between 60x and 360x
    ord('x'): ("XENON SPEED", "xenon_speed"),
}
```

**Both uppercase and lowercase** are handled automatically. The code block after `KEY_MAP` iterates over letter keys and adds the uppercase variant:

```python
_uppercase_entries: dict[int, tuple[str, str]] = {}
for _key, _val in KEY_MAP.items():
    _char = chr(_key)
    if _char.isalpha():
        _uppercase_entries[ord(_char.upper())] = _val
KEY_MAP.update(_uppercase_entries)
```

So adding `ord('x')` automatically registers both `x` and `X`. No additional code needed for caps-lock tolerance.

### Step 2: Add Handler in `handle_input()`

Add a new `if action == "..."` block in the `handle_input()` function, following the existing pattern:

```python
def handle_input(key, sim, event_log, wall_dt, go_critical=None):
    # ... existing KEY_MAP lookup and early returns ...

    # --- Xenon Speed Toggle ---
    if action == "xenon_speed":
        if sim.xenon_speed == 60.0:
            sim.set_xenon_speed(360.0)
            event_log.add(sim_time, "XENON SPEED 360X")
        else:
            sim.set_xenon_speed(60.0)
            event_log.add(sim_time, "XENON SPEED 60X")
        return True

    # ... existing handlers ...
```

**Operator interlock pattern:** If the new key binding affects rod control or could interfere with the go-critical automation, check and abort the automation before processing:

```python
if action == "some_rod_action":
    if go_critical is not None and go_critical.is_active:
        go_critical.abort(event_log, sim_time)
    # ... then do the action ...
```

This pattern is already implemented for all rod movement keys (`rod1_out`, `rod1_in`, `rod2_out`, `rod2_in`) and `scram`. Apply it to any new key that could conflict with automated rod withdrawal.

### Step 3: Log the Action to EventLog

Always log meaningful state changes to the event log with `sim.state.sim_time`:

```python
event_log.add(sim_time, "XENON SPEED 360X")
```

**Important:** Only log on actual state change, not on every keypress. This prevents event log spam when a key is held down. The rod movement handlers demonstrate this pattern -- they check `if new_pos != old_pos` before logging.

### Step 4: Update the Key Legend (Optional)

If you want the new key to appear in the bottom legend strip, update `format_key_legend()`:

```python
def format_key_legend() -> str:
    return "[W/S] ROD1 [E/D] ROD2 [R/F] THROT [T] WARP [G] AUTO [X] XE SPD [SPACE] SCRAM [Q] QUIT"
```

Keep the legend string under 80 characters to fit the minimum terminal width. If it does not fit, abbreviate or omit less-important bindings.

---

## Important Constraints

### Threading

**curses is NOT thread-safe.** Never spawn threads for UI work. All rendering, input handling, and display updates happen in the main loop's single thread. The frame sequence in `app.py:main_loop()` is:

1. Measure wall-clock delta
2. Advance physics (`sim.step()`)
3. Step go-critical automation
4. Check scenario objective
5. Process input (`handle_input()`)
6. Handle terminal resize
7. Build mode text
8. Render display (`render_frame()`)

All of these run sequentially on the same thread.

### Batch Update Pattern

Always use `noutrefresh()` per window, then `curses.doupdate()` once at the end. This is the curses batch update pattern that prevents flicker:

```python
# In each _render_* function:
win.erase()
# ... draw content ...
win.noutrefresh()   # Mark window for update (does NOT flush to screen)

# In render_frame() after all _render_* calls:
curses.doupdate()   # Flush all marked windows to screen at once
```

Never call `win.refresh()` from a sub-render function. That would cause a partial screen update and visible flicker.

### Terminal Resize Handling

When the user resizes the terminal, curses sends `KEY_RESIZE`. The main loop catches this and calls `layout.recreate(stdscr)`, which destroys all windows and creates new ones from the updated terminal dimensions:

```python
if key == curses.KEY_RESIZE:
    stdscr.clear()
    try:
        layout.recreate(stdscr)
    except TerminalTooSmall:
        pass  # Keep trying next frame
```

If your new region adds to the fixed height, make sure `MIN_HEIGHT` is updated so `TerminalTooSmall` is raised correctly.

### Color Pairs

Colors are initialized in `gauges.py:init_colors()` using `curses.use_default_colors()` with -1 as the background color (inherits terminal default):

| Pair | Name | Foreground | Use |
|------|------|------------|-----|
| 1 | `NORMAL` | Green | Normal operating values |
| 2 | `WARNING` | Yellow | Approaching limits |
| 3 | `ALARM` | Red | At or beyond limits |
| 4 | `HEADER` | Cyan | Section headers |
| 5 | `DEFAULT` | White | General text |

To add a new color pair, add an index constant and an `init_pair()` call in `init_colors()`:

```python
SPECIAL: int = 6
# In init_colors():
curses.init_pair(SPECIAL, curses.COLOR_MAGENTA, -1)
```

### Error Handling

All `addnstr()` calls are wrapped in `try/except curses.error: pass` because curses raises an error when writing to the last character of the last row of a window. This is a known curses behavior. Always use `addnstr()` (not `addstr()`) to prevent buffer overruns, and always wrap in a try/except.

---

**Previous:** [Adding a New Scenario](05-extending-scenarios.md)
