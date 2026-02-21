"""Scrolling event log with circular buffer for the reactor display.

Stores timestamped event messages in a fixed-size deque and renders
the most recent events into a curses window. Events are displayed
with the most recent event at the bottom of the window.

Usage:
    log = EventLog(max_events=50)
    log.add(sim.state.sim_time, "Rod Group 1 stepped out to 142")
    log.render(event_window)
"""

from __future__ import annotations

import curses
from collections import deque

from simlab.terminal.gauges import format_sim_time


class EventLog:
    """Circular buffer event log with curses rendering.

    Stores up to ``max_events`` timestamped messages. When the buffer
    is full, the oldest event is automatically discarded.

    Attributes:
        events: Deque of formatted event strings ("HH:MM:SS  message").
    """

    def __init__(self, max_events: int = 50) -> None:
        """Initialize the event log.

        Args:
            max_events: Maximum number of events to retain.
        """
        self.events: deque[str] = deque(maxlen=max_events)

    def add(self, sim_time: float, message: str) -> None:
        """Add a timestamped event to the log.

        The event is appended (newest last) so that render() can
        display the most recent events at the bottom of the window.

        Args:
            sim_time: Simulation time when the event occurred (seconds).
            message: Human-readable event description.
        """
        timestamp = format_sim_time(sim_time)
        self.events.append(f"{timestamp}  {message}")

    def render(self, win: curses.window) -> None:
        """Render the most recent events into a curses window.

        Fills the window from top to bottom with the most recent
        events that fit. The most recent event appears at the bottom.
        Uses erase() + noutrefresh() for efficient batch updates.

        Args:
            win: Curses window to render into.
        """
        win.erase()
        height, width = win.getmaxyx()

        # Select the most recent events that fit in the window
        visible = list(self.events)[-height:]

        # Pad so most recent event is at the bottom
        start_row = height - len(visible)

        for i, event in enumerate(visible):
            row = start_row + i
            try:
                win.addnstr(row, 0, event, width - 1)
            except curses.error:
                pass

        win.noutrefresh()
