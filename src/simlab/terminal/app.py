"""Main curses application loop for the SIMLAB reactor terminal interface.

Wires together the Simulator, DisplayLayout, EventLog, InputHandler,
AutomationManager, AlarmSystem, Scenario system, and ScenarioScorer into a
single-threaded real-time loop running at ~10 FPS. The loop uses curses
non-blocking input (stdscr.timeout) for frame pacing.

Single-threaded design: curses is NOT thread-safe. All input, physics,
automation, alarm evaluation, scoring, scenario checking, and rendering
happen on the same thread in sequence each frame.

Frame sequence:
    1. Measure wall-clock delta (time.perf_counter)
    2. Advance physics (sim.step)
    3. Step automation (AutomationManager dispatches to active script)
    3.5. Evaluate alarms (pure observer)
    3.6. Update scorer (pure observer, sim_time-based)
    4. Check scenario objective (if scenario mode)
    5. Process input (stdscr.getch -> handle_input)
    6. Handle terminal resize (KEY_RESIZE -> layout.recreate)
    7. Build mode_text string for display
    8. Render display (render_frame)

Supports two modes:
    SANDBOX  - Default mode with manual control and automation scripts
    SCENARIO - Mission mode with initial conditions, objectives, scoring

Exports:
    run  - Entry point that launches curses.wrapper(main_loop)

# Requires: pip install windows-curses (Windows only)
"""

from __future__ import annotations

import curses
import json
import sys
import time
from functools import partial
from pathlib import Path

from simlab.automation.manager import AutomationManager
from simlab.config import SimConfig
from simlab.engine.simulation import Simulator
from simlab.monitoring.alarms import (
    AlarmStatus,
    AlarmSystem,
    DEFAULT_ALARMS,
    ReactorSnapshot,
)
from simlab.physics.reactivity import to_pcm
from simlab.scenarios.base import ObjectiveStatus, ScenarioDefinition, SimMode
from simlab.scenarios.scoring import ScenarioScorer
from simlab.terminal.display import DisplayLayout, TerminalTooSmall, render_frame
from simlab.terminal.event_log import EventLog
from simlab.terminal.gauges import init_colors
from simlab.terminal.input_handler import handle_input


def main_loop(
    stdscr: curses.window,
    mode: SimMode = SimMode.SANDBOX,
    scenario: ScenarioDefinition | None = None,
    config: SimConfig | None = None,
    load_path: Path | None = None,
) -> None:
    """Main curses application loop.

    Sets up the display, creates simulator and event log, then runs
    the frame loop until the user quits or the simulation stops.

    Args:
        stdscr: The curses standard screen from curses.wrapper().
        mode: Simulation mode (SANDBOX or SCENARIO).
        scenario: Optional scenario definition for SCENARIO mode.
        config: Feature toggle configuration. Uses all-v2 defaults if None.
        load_path: Optional path to a save file to restore on startup.

    Raises:
        TerminalTooSmall: If terminal is below minimum dimensions.
    """
    # --- Setup ---
    curses.curs_set(0)  # Hide cursor
    init_colors()
    stdscr.timeout(100)  # 10 FPS frame pacing, non-blocking input

    # Create simulator at cold shutdown
    sim = Simulator(config=config)
    sim.sg_heat_fraction = 0.0  # Throttle starts closed -- operator must open it

    # Load saved state if --load was specified
    if load_path is not None:
        from simlab.persistence import load_from_file

        try:
            data = load_from_file(load_path)
        except FileNotFoundError:
            print(f"Error: save file not found: {load_path}", file=sys.stderr)
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: invalid save file: {e}", file=sys.stderr)
            sys.exit(1)
        sim.restore_state(data)
        mode = SimMode.SANDBOX  # Force sandbox on load
        scenario = None

    # Create event log
    event_log = EventLog()

    # Create automation manager (mutual exclusion for all automation scripts)
    auto_manager = AutomationManager()

    # Create alarm system (pure observer -- reads state, never modifies it)
    if load_path is not None:
        # Alarm system config comes from the loaded save, not CLI
        if sim.config.enable_alarms:
            alarm_system = AlarmSystem(DEFAULT_ALARMS)
        else:
            alarm_system = None
    elif config is None or config.enable_alarms:
        alarm_system = AlarmSystem(DEFAULT_ALARMS)
    else:
        alarm_system = None

    # Scenario setup: configure initial conditions and log objectives
    scorer: ScenarioScorer | None = None
    if mode == SimMode.SCENARIO and scenario is not None:
        scenario.setup(sim)
        event_log.add(sim.state.sim_time, f"SCENARIO: {scenario.name}")
        event_log.add(sim.state.sim_time, f"OBJECTIVE: {scenario.objective_text}")
        scorer = scenario.create_scorer()

    # Create display layout (may raise TerminalTooSmall)
    layout = DisplayLayout(stdscr)

    # Frame timing
    prev_time = time.perf_counter()

    # Startup event
    event_log.add(sim.state.sim_time, "SIMLAB REACTOR CONTROL ONLINE")
    if load_path is not None:
        event_log.add(sim.state.sim_time, f"STATE LOADED: {load_path.name}")

    # Save callback for F5 key (closure captures sim and event_log)
    def _save_action() -> None:
        from simlab.persistence import save_to_file

        filepath = save_to_file(sim)
        event_log.add(sim.state.sim_time, f"STATE SAVED: {filepath.name}")

    # Scenario completion flags (log success/failure only once)
    mission_complete_logged = False
    mission_failed_logged = False

    # --- Main loop ---
    while sim.running:
        # 1. Measure wall-clock delta
        now = time.perf_counter()
        wall_dt = now - prev_time
        prev_time = now

        # 2. Advance physics
        sim.step(wall_dt)

        # 3. Step automation (manager dispatches to active script)
        auto_manager.step(sim, wall_dt, event_log)

        # 3.5. Evaluate alarms (pure observer)
        if alarm_system is not None:
            T_ave = (sim.state.T_hot + sim.state.T_cold) / 2.0
            snapshot = ReactorSnapshot(
                power_pct=sim.get_power_percent(),
                T_fuel=sim.state.T_fuel,
                T_hot=sim.state.T_hot,
                T_cold=sim.state.T_cold,
                T_ave=T_ave,
                pressure=sim.przr_pressure,
                level=sim.przr_level,
                xenon_worth_pcm=to_pcm(sim.get_xenon_worth()),
                boron_ppm=sim.boron_ppm,
                total_rho_pcm=to_pcm(sim.get_reactivity_breakdown()["total"]),
            )
            # Track alarm transitions for event log
            prev_active = {id(a): a.status for a in alarm_system.alarms}
            alarm_system.evaluate(snapshot, sim.state.sim_time)
            for alarm in alarm_system.alarms:
                aid = id(alarm)
                prev = prev_active.get(aid)
                if prev != alarm.status:
                    if alarm.status == AlarmStatus.ACTIVE:
                        event_log.add(sim.state.sim_time, f"ALARM: {alarm.definition.name}")
                    elif alarm.status == AlarmStatus.CLEAR and prev is not None:
                        event_log.add(sim.state.sim_time, f"CLEAR: {alarm.definition.name}")

        # 3.6. Update scorer (pure observer, sim_time-based)
        if scorer is not None:
            scorer.update(sim, wall_dt * sim.time_warp)

        # 4. Check scenario objective (if scenario mode)
        if mode == SimMode.SCENARIO and scenario is not None:
            status = scenario.check_objective(sim)
            if status == ObjectiveStatus.SUCCESS and not mission_complete_logged:
                event_log.add(sim.state.sim_time, "*** MISSION COMPLETE ***")
                mission_complete_logged = True
                if scorer is not None:
                    report = scorer.finalize(sim)
                    for line in report.format_lines():
                        event_log.add(sim.state.sim_time, line)
            elif status == ObjectiveStatus.FAILED and not mission_failed_logged:
                event_log.add(sim.state.sim_time, "*** MISSION FAILED ***")
                mission_failed_logged = True
                if scorer is not None:
                    report = scorer.finalize(sim)
                    for line in report.format_lines():
                        event_log.add(sim.state.sim_time, line)

        # 5. Process input
        key = stdscr.getch()
        if key != -1:
            if not handle_input(key, sim, event_log, wall_dt, auto_manager, alarm_system, save_callback=_save_action):
                break  # User pressed quit

        # 6. Handle terminal resize
        if key == curses.KEY_RESIZE:
            stdscr.clear()
            try:
                layout.recreate(stdscr)
            except TerminalTooSmall:
                # Terminal became too small during resize -- keep trying
                # next frame when user may have finished resizing
                pass

        # 7. Build mode_text string for header display
        mode_text = ""
        if mode == SimMode.SCENARIO and scenario is not None:
            status_text = scenario.get_status_text()
            mode_text = f"SCENARIO: {scenario.name}  |  {scenario.objective_text}"
            if status_text:
                mode_text += f"  |  {status_text}"

        if auto_manager.is_active:
            auto_suffix = f"  [AUTO: {auto_manager.active_name}]"
            if mode_text:
                mode_text += auto_suffix
            else:
                mode_text = auto_suffix.strip()

        # 8. Render display
        try:
            render_frame(layout, sim, event_log, mode_text, alarm_system)
        except curses.error:
            # Transient boundary issues during resize -- skip frame
            pass


def run(
    mode: SimMode = SimMode.SANDBOX,
    scenario: ScenarioDefinition | None = None,
    config: SimConfig | None = None,
    load_path: Path | None = None,
) -> None:
    """Launch the SIMLAB terminal interface.

    Entry point called from main.py. Wraps main_loop in
    curses.wrapper() for proper terminal initialization and cleanup.

    Args:
        mode: Simulation mode (SANDBOX or SCENARIO).
        scenario: Optional scenario definition for SCENARIO mode.
        config: Feature toggle configuration. Uses all-v2 defaults if None.
        load_path: Optional path to a save file to restore on startup.
    """
    try:
        curses.wrapper(partial(main_loop, mode=mode, scenario=scenario, config=config, load_path=load_path))
    except TerminalTooSmall as e:
        print(
            f"Error: {e}",
            file=sys.stderr,
        )
        print(
            "Please resize your terminal to at least 80x32 and try again.",
            file=sys.stderr,
        )
        sys.exit(1)
    except KeyboardInterrupt:
        pass  # Clean exit on Ctrl+C
