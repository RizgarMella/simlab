"""Keyboard input handler for the reactor terminal interface.

Maps keyboard keys to simulator commands (rod control, throttle, boron,
pressurizer heaters/spray, alarm acknowledge, SCRAM, time warp,
automation scripts, save state) and dispatches actions through the
Simulator API. Logs operator actions to the event log.

Key bindings (left-hand ergonomic layout):
    W/S  - Rod Group 1 raise/lower
    E/D  - Rod Group 2 raise/lower
    R/F  - Throttle open/close (5% steps)
    A/Z  - Boron borate/dilute (continuous)
    X    - Stop boron change
    H    - Toggle pressurizer heaters
    J    - Toggle pressurizer spray
    K    - Acknowledge all active alarms
    T    - Time warp cycle (1x -> 10x -> 100x -> 1x)
    G    - Go-critical automation toggle (start/abort)
    P    - Power ascension to 50% (start/abort)
    L    - Load follow to 75% (start/abort)
    F5   - Save reactor state to timestamped JSON file
    SPACE - SCRAM (immediate, no confirmation)
    Q    - Quit

Both uppercase and lowercase versions are handled for each letter key.

Manual rod or SCRAM keys abort any active automation via
AutomationManager.abort_if_active() (operator interlock -- research Pitfall 3).

Exports:
    KEY_MAP          - Dict mapping key codes to (label, action) tuples
    handle_input     - Process a keypress and dispatch to simulator
    format_key_legend - Return compact key bindings list for display
"""

from __future__ import annotations

import curses
from typing import TYPE_CHECKING, Callable

from simlab.engine.simulation import Simulator
from simlab.terminal.event_log import EventLog

if TYPE_CHECKING:
    from simlab.automation.manager import AutomationManager
    from simlab.monitoring.alarms import AlarmSystem

# ---------------------------------------------------------------------------
# Key mapping: ord(key) -> (display_label, action_name)
# ---------------------------------------------------------------------------

KEY_MAP: dict[int, tuple[str, str]] = {
    ord('w'): ("ROD 1 RAISE", "rod1_out"),
    ord('s'): ("ROD 1 LOWER", "rod1_in"),
    ord('e'): ("ROD 2 RAISE", "rod2_out"),
    ord('d'): ("ROD 2 LOWER", "rod2_in"),
    ord('r'): ("THROTTLE OPEN", "throttle_up"),
    ord('f'): ("THROTTLE CLOSE", "throttle_down"),
    ord('a'): ("BORATE", "borate"),           # Add boron (negative reactivity)
    ord('z'): ("DILUTE", "dilute"),           # Remove boron (positive reactivity)
    ord('x'): ("STOP BORON", "stop_boron"),   # Stop boron change
    ord('h'): ("HEATERS", "toggle_heaters"),
    ord('j'): ("SPRAY", "toggle_spray"),
    ord('k'): ("ACK ALARMS", "ack_alarms"),
    ord('t'): ("TIME WARP", "time_warp"),
    ord('g'): ("GO CRITICAL", "go_critical"),
    ord('p'): ("POWER ASCEND", "power_ascension"),
    ord('l'): ("LOAD FOLLOW", "load_follow"),
    ord(' '): ("SCRAM", "scram"),
    ord('q'): ("QUIT", "quit"),
}

# Add uppercase versions for caps-lock tolerance
_uppercase_entries: dict[int, tuple[str, str]] = {}
for _key, _val in KEY_MAP.items():
    _char = chr(_key)
    if _char.isalpha():
        _uppercase_entries[ord(_char.upper())] = _val
KEY_MAP.update(_uppercase_entries)

# F5 key for save (curses.KEY_F5 is an integer, not a letter key)
KEY_MAP[curses.KEY_F5] = ("SAVE", "save_state")

# Throttle step size: 5% per keypress (0.05 fraction)
_THROTTLE_STEP: float = 0.05

# Time warp cycle sequence
_WARP_CYCLE: list[int] = [1, 10, 100]

# Rod action log throttling: track last logged action to avoid spam
_last_rod_action: dict[str, str] = {}


def handle_input(
    key: int,
    sim: Simulator,
    event_log: EventLog,
    wall_dt: float,
    auto_manager: AutomationManager | None = None,
    alarm_system: AlarmSystem | None = None,
    save_callback: Callable[[], None] | None = None,
) -> bool:
    """Process a keypress and dispatch the corresponding simulator command.

    Returns False if the user pressed quit, True otherwise. For
    unrecognized keys or -1 (timeout / no input), does nothing and
    returns True.

    Rod movement keys call step_out/step_in which are internally
    rate-limited by the ControlRodGroup (72 steps/min). Log entries
    for rod movement are throttled to avoid flooding the event log
    on key repeat.

    Manual rod keys (W/S/E/D) and SCRAM (SPACE) abort any active
    automation before processing the rod/scram command.

    Args:
        key: Key code from stdscr.getch(). -1 means no input.
        sim: Simulator instance to dispatch commands to.
        event_log: EventLog for recording operator actions.
        wall_dt: Wall-clock time since last frame (for rod stepping).
        auto_manager: Optional AutomationManager for G/P/L keys and interlock.
        alarm_system: Optional AlarmSystem for K key alarm acknowledge.
        save_callback: Optional callback invoked on F5 to save reactor state.

    Returns:
        True to continue running, False to quit.
    """
    global _last_rod_action

    if key == -1:
        return True

    entry = KEY_MAP.get(key)
    if entry is None:
        return True

    label, action = entry
    sim_time = sim.state.sim_time

    # --- Save State (F5) ---
    if action == "save_state":
        if save_callback is not None:
            save_callback()
        return True

    # --- Go-Critical Automation ---
    if action == "go_critical":
        if auto_manager is not None:
            if auto_manager.go_critical.is_active:
                auto_manager.abort(event_log, sim_time)
            else:
                auto_manager.start_go_critical(event_log, sim_time)
        return True

    # --- Power Ascension Automation ---
    if action == "power_ascension":
        if auto_manager is not None:
            if auto_manager.power_ascension.is_active:
                auto_manager.abort(event_log, sim_time)
            else:
                auto_manager.start_power_ascension(0.5, event_log, sim_time)
        return True

    # --- Load Follow Automation ---
    if action == "load_follow":
        if auto_manager is not None:
            if auto_manager.load_follow.is_active:
                auto_manager.abort(event_log, sim_time)
            else:
                auto_manager.start_load_follow(0.75, event_log, sim_time)
        return True

    # --- Rod Group 1 ---
    if action == "rod1_out":
        if auto_manager is not None:
            auto_manager.abort_if_active(event_log, sim_time)
        old_pos = sim.rod1.position
        sim.rod1.step_out(wall_dt)
        new_pos = sim.rod1.position
        if new_pos != old_pos and _last_rod_action.get("rod1") != "out":
            event_log.add(sim_time, f"ROD 1 RAISING  step {new_pos}")
            _last_rod_action["rod1"] = "out"
        elif new_pos != old_pos:
            # Update position in log periodically (every step change)
            event_log.add(sim_time, f"ROD 1 RAISING  step {new_pos}")
        return True

    if action == "rod1_in":
        if auto_manager is not None:
            auto_manager.abort_if_active(event_log, sim_time)
        old_pos = sim.rod1.position
        sim.rod1.step_in(wall_dt)
        new_pos = sim.rod1.position
        if new_pos != old_pos and _last_rod_action.get("rod1") != "in":
            event_log.add(sim_time, f"ROD 1 LOWERING step {new_pos}")
            _last_rod_action["rod1"] = "in"
        elif new_pos != old_pos:
            event_log.add(sim_time, f"ROD 1 LOWERING step {new_pos}")
        return True

    # --- Rod Group 2 ---
    if action == "rod2_out":
        if auto_manager is not None:
            auto_manager.abort_if_active(event_log, sim_time)
        old_pos = sim.rod2.position
        sim.rod2.step_out(wall_dt)
        new_pos = sim.rod2.position
        if new_pos != old_pos and _last_rod_action.get("rod2") != "out":
            event_log.add(sim_time, f"ROD 2 RAISING  step {new_pos}")
            _last_rod_action["rod2"] = "out"
        elif new_pos != old_pos:
            event_log.add(sim_time, f"ROD 2 RAISING  step {new_pos}")
        return True

    if action == "rod2_in":
        if auto_manager is not None:
            auto_manager.abort_if_active(event_log, sim_time)
        old_pos = sim.rod2.position
        sim.rod2.step_in(wall_dt)
        new_pos = sim.rod2.position
        if new_pos != old_pos and _last_rod_action.get("rod2") != "in":
            event_log.add(sim_time, f"ROD 2 LOWERING step {new_pos}")
            _last_rod_action["rod2"] = "in"
        elif new_pos != old_pos:
            event_log.add(sim_time, f"ROD 2 LOWERING step {new_pos}")
        return True

    # --- Throttle ---
    if action == "throttle_up":
        old_val = sim.sg_heat_fraction
        sim.sg_heat_fraction = min(sim.sg_heat_fraction + _THROTTLE_STEP, 1.0)
        new_val = sim.sg_heat_fraction
        if new_val != old_val:
            event_log.add(sim_time, f"THROTTLE OPEN  {new_val * 100:.0f}%")
        return True

    if action == "throttle_down":
        old_val = sim.sg_heat_fraction
        sim.sg_heat_fraction = max(sim.sg_heat_fraction - _THROTTLE_STEP, 0.0)
        new_val = sim.sg_heat_fraction
        if new_val != old_val:
            event_log.add(sim_time, f"THROTTLE CLOSE {new_val * 100:.0f}%")
        return True

    # --- Boron Control ---
    if action == "borate":
        sim.borate()
        event_log.add(sim_time, f"BORATE START  {sim.boron_ppm:.0f} PPM")
        return True

    if action == "dilute":
        sim.dilute()
        event_log.add(sim_time, f"DILUTE START  {sim.boron_ppm:.0f} PPM")
        return True

    if action == "stop_boron":
        sim.stop_boron()
        event_log.add(sim_time, f"BORON STOP    {sim.boron_ppm:.0f} PPM")
        return True

    # --- Pressurizer Heaters ---
    if action == "toggle_heaters":
        if sim.params.przr_K_p_T == 0.0:
            event_log.add(sim_time, "PRESSURIZER DISABLED")
            return True
        new_state = sim.toggle_heaters()
        if new_state:
            event_log.add(sim_time, "PRZR HEATERS ON")
        else:
            event_log.add(sim_time, "PRZR HEATERS OFF")
        return True

    # --- Pressurizer Spray ---
    if action == "toggle_spray":
        if sim.params.przr_K_p_T == 0.0:
            event_log.add(sim_time, "PRESSURIZER DISABLED")
            return True
        new_state = sim.toggle_spray()
        if new_state:
            event_log.add(sim_time, "PRZR SPRAY ON")
        else:
            event_log.add(sim_time, "PRZR SPRAY OFF")
        return True

    # --- Acknowledge Alarms ---
    if action == "ack_alarms":
        if alarm_system is not None:
            count = alarm_system.acknowledge_all()
            if count > 0:
                event_log.add(sim_time, f"ALARMS ACKNOWLEDGED ({count})")
            else:
                event_log.add(sim_time, "NO ACTIVE ALARMS")
        else:
            event_log.add(sim_time, "ALARMS DISABLED")
        return True

    # --- Time Warp ---
    if action == "time_warp":
        current = sim.time_warp
        try:
            idx = _WARP_CYCLE.index(current)
            next_warp = _WARP_CYCLE[(idx + 1) % len(_WARP_CYCLE)]
        except ValueError:
            next_warp = _WARP_CYCLE[0]
        sim.set_time_warp(next_warp)
        event_log.add(sim_time, f"TIME WARP {next_warp}X")
        return True

    # --- SCRAM ---
    if action == "scram":
        if auto_manager is not None:
            auto_manager.abort_if_active(event_log, sim_time)
        sim.scram()
        event_log.add(sim_time, "*** SCRAM INITIATED ***")
        _last_rod_action.clear()
        return True

    # --- Quit ---
    if action == "quit":
        return False

    return True


def format_key_legend() -> list[str]:
    """Return two compact key binding lines for the bottom legend strip.

    Both lines fit within 80 columns for minimum terminal width.

    Returns:
        List of two legend strings for the two-row key legend.
    """
    return [
        "[W/S]ROD1 [E/D]ROD2 [R/F]THROT [A/Z]BORON [T]WARP [G]AUTO [SPC]SCRAM",
        "[H]HTRS [J]SPRAY [K]ACK [P]ASCEND [L]FOLLOW [F5]SAVE        [Q]QUIT",
    ]
