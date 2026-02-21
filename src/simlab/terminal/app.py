"""Main curses application loop for the SIMLAB reactor terminal interface.

Wires together the Simulator, DisplayLayout, EventLog, and InputHandler
into a single-threaded real-time loop running at ~10 FPS. The loop uses
curses non-blocking input (stdscr.timeout) for frame pacing.

Single-threaded design: curses is NOT thread-safe. All input, physics,
and rendering happen on the same thread in sequence each frame.

Frame sequence:
    1. Measure wall-clock delta (time.perf_counter)
    2. Advance physics (sim.step)
    3. Process input (stdscr.getch -> handle_input)
    4. Handle terminal resize (KEY_RESIZE -> layout.recreate)
    5. Render display (render_frame)

Exports:
    run  - Entry point that launches curses.wrapper(main_loop)

# Requires: pip install windows-curses (Windows only)
"""

from __future__ import annotations

import curses
import sys
import time

from simlab.engine.simulation import Simulator
from simlab.terminal.display import DisplayLayout, TerminalTooSmall, render_frame
from simlab.terminal.event_log import EventLog
from simlab.terminal.gauges import init_colors
from simlab.terminal.input_handler import handle_input


def main_loop(stdscr: curses.window) -> None:
    """Main curses application loop.

    Sets up the display, creates simulator and event log, then runs
    the frame loop until the user quits or the simulation stops.

    Args:
        stdscr: The curses standard screen from curses.wrapper().

    Raises:
        TerminalTooSmall: If terminal is below minimum dimensions.
    """
    # --- Setup ---
    curses.curs_set(0)  # Hide cursor
    init_colors()
    stdscr.timeout(100)  # 10 FPS frame pacing, non-blocking input

    # Create simulator at cold shutdown
    sim = Simulator()
    sim.sg_heat_fraction = 0.0  # Throttle starts closed -- operator must open it

    # Create event log
    event_log = EventLog()

    # Create display layout (may raise TerminalTooSmall)
    layout = DisplayLayout(stdscr)

    # Frame timing
    prev_time = time.perf_counter()

    # Startup event
    event_log.add(sim.state.sim_time, "SIMLAB REACTOR CONTROL ONLINE")

    # --- Main loop ---
    while sim.running:
        # 1. Measure wall-clock delta
        now = time.perf_counter()
        wall_dt = now - prev_time
        prev_time = now

        # 2. Advance physics
        sim.step(wall_dt)

        # 3. Process input
        key = stdscr.getch()
        if key != -1:
            if not handle_input(key, sim, event_log, wall_dt):
                break  # User pressed quit

        # 4. Handle terminal resize
        if key == curses.KEY_RESIZE:
            stdscr.clear()
            try:
                layout.recreate(stdscr)
            except TerminalTooSmall:
                # Terminal became too small during resize -- keep trying
                # next frame when user may have finished resizing
                pass

        # 5. Render display
        try:
            render_frame(layout, sim, event_log)
        except curses.error:
            # Transient boundary issues during resize -- skip frame
            pass


def run() -> None:
    """Launch the SIMLAB terminal interface.

    Entry point called from main.py. Wraps main_loop in
    curses.wrapper() for proper terminal initialization and cleanup.
    """
    try:
        curses.wrapper(main_loop)
    except TerminalTooSmall as e:
        print(
            f"Error: {e}",
            file=sys.stderr,
        )
        print(
            "Please resize your terminal to at least 80x24 and try again.",
            file=sys.stderr,
        )
        sys.exit(1)
    except KeyboardInterrupt:
        pass  # Clean exit on Ctrl+C
