"""Reusable curses gauge drawing functions for the reactor display.

Provides horizontal bar gauges (linear and log-scale), numeric value
displays, color pair management, and simulation time formatting.

Color pairs:
    NORMAL  (1) - Green on default background, normal operating values
    WARNING (2) - Yellow on default background, approaching limits
    ALARM   (3) - Red on default background, at or beyond limits
    HEADER  (4) - Cyan on default background, section headers
    DEFAULT (5) - White on default background, general text

Gauge visual style:
    Linear bar:  LABEL  [########............]  72.3%
    Log bar:     LABEL  [########............]  (same, log-mapped)
    Numeric:     LABEL  value_formatted

All drawing functions use addnstr() to avoid curses boundary errors.
Labels are right-justified to a fixed width (12 chars) for alignment.
"""

from __future__ import annotations

import curses
import math

# ---------------------------------------------------------------------------
# Color pair indices (pair 0 is reserved by curses)
# ---------------------------------------------------------------------------

NORMAL: int = 1   # Green - normal operating range
WARNING: int = 2  # Yellow - approaching operational limit
ALARM: int = 3    # Red - at or beyond operational limit
HEADER: int = 4   # Cyan - section headers and titles
DEFAULT: int = 5  # White - general text and labels

# Fixed label width for gauge alignment
LABEL_WIDTH: int = 12


def init_colors() -> None:
    """Initialize curses color pairs for the reactor display.

    Must be called after curses.initscr() / inside curses.wrapper().
    Uses use_default_colors() so -1 maps to the terminal's default
    background color rather than forcing black.
    """
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(NORMAL, curses.COLOR_GREEN, -1)
    curses.init_pair(WARNING, curses.COLOR_YELLOW, -1)
    curses.init_pair(ALARM, curses.COLOR_RED, -1)
    curses.init_pair(HEADER, curses.COLOR_CYAN, -1)
    curses.init_pair(DEFAULT, curses.COLOR_WHITE, -1)


def status_color(
    value: float,
    warn_threshold: float,
    alarm_threshold: float,
) -> int:
    """Return curses attribute for a value based on warning/alarm thresholds.

    Thresholds are compared in absolute terms:
        value >= alarm_threshold  -> ALARM (red, bold)
        value >= warn_threshold   -> WARNING (yellow)
        otherwise                 -> NORMAL (green)

    Args:
        value: Current value to evaluate.
        warn_threshold: Threshold for warning state.
        alarm_threshold: Threshold for alarm state.

    Returns:
        Curses attribute (color_pair OR'd with A_BOLD for alarm).
    """
    if value >= alarm_threshold:
        return curses.color_pair(ALARM) | curses.A_BOLD
    if value >= warn_threshold:
        return curses.color_pair(WARNING)
    return curses.color_pair(NORMAL)


def draw_bar(
    win: curses.window,
    row: int,
    col: int,
    label: str,
    value: float,
    max_val: float,
    width: int,
    color_pair: int,
    suffix: str = "",
) -> None:
    """Draw a horizontal bar gauge with label and value.

    Format: ``LABEL  [########............]  72.3%``

    The bar region is ``width`` characters wide including the brackets.
    The fill character is ``#`` and the empty character is ``.``.

    Args:
        win: Curses window to draw in.
        row: Row position in the window.
        col: Column position in the window.
        label: Gauge label (right-justified to LABEL_WIDTH).
        value: Current value.
        max_val: Maximum value for 100% fill.
        width: Total width of the bar including brackets.
        color_pair: Curses attribute for the bar and text.
        suffix: Optional text appended after the bar (e.g. "72.3%").
    """
    _, win_width = win.getmaxyx()

    # Compute fill
    fill_width = max(width - 2, 1)  # minus brackets
    fraction = min(value / max_val, 1.0) if max_val > 0 else 0.0
    fraction = max(fraction, 0.0)
    filled = int(fill_width * fraction)
    empty = fill_width - filled

    bar = "[" + "#" * filled + "." * empty + "]"
    text = f"{label:>{LABEL_WIDTH}s}  {bar}  {suffix}"

    try:
        win.addnstr(row, col, text, win_width - col - 1, color_pair)
    except curses.error:
        pass


def draw_log_bar(
    win: curses.window,
    row: int,
    col: int,
    label: str,
    value: float,
    log_min: float,
    log_max: float,
    width: int,
    color_pair: int,
    suffix: str = "",
) -> None:
    """Draw a log-scale horizontal bar gauge.

    Maps the value through log10 before computing fill fraction.
    Handles value <= 0 by clamping to log_min.

    Args:
        win: Curses window to draw in.
        row: Row position in the window.
        col: Column position in the window.
        label: Gauge label (right-justified to LABEL_WIDTH).
        value: Current value (will be log10-transformed).
        log_min: Minimum log10 value (e.g. -8.0 for 1e-8).
        log_max: Maximum log10 value (e.g. 0.1 for ~1.26).
        width: Total width of the bar including brackets.
        color_pair: Curses attribute for the bar and text.
        suffix: Optional text appended after the bar.
    """
    _, win_width = win.getmaxyx()

    # Log-scale mapping
    if value <= 0:
        log_val = log_min
    else:
        log_val = math.log10(value)
        log_val = max(log_min, min(log_val, log_max))

    log_range = log_max - log_min
    fraction = (log_val - log_min) / log_range if log_range > 0 else 0.0
    fraction = max(0.0, min(1.0, fraction))

    fill_width = max(width - 2, 1)
    filled = int(fill_width * fraction)
    empty = fill_width - filled

    bar = "[" + "#" * filled + "." * empty + "]"
    text = f"{label:>{LABEL_WIDTH}s}  {bar}  {suffix}"

    try:
        win.addnstr(row, col, text, win_width - col - 1, color_pair)
    except curses.error:
        pass


def draw_value(
    win: curses.window,
    row: int,
    col: int,
    label: str,
    value: float,
    fmt: str,
    color_pair: int,
) -> None:
    """Draw a numeric value with label.

    Format: ``LABEL  value_formatted``

    Args:
        win: Curses window to draw in.
        row: Row position in the window.
        col: Column position in the window.
        label: Value label (right-justified to LABEL_WIDTH).
        value: Numeric value to display.
        fmt: Format string for the value (e.g. "{:6.1f}").
        color_pair: Curses attribute for the text.
    """
    _, win_width = win.getmaxyx()
    formatted = fmt.format(value)
    text = f"{label:>{LABEL_WIDTH}s}  {formatted}"

    try:
        win.addnstr(row, col, text, win_width - col - 1, color_pair)
    except curses.error:
        pass


def format_sim_time(sim_time: float) -> str:
    """Format simulation time as HH:MM:SS.

    Uses divmod chain for clean hour/minute/second extraction.
    Handles hours > 99 gracefully (displays as-is, e.g. "123:45:06").

    Args:
        sim_time: Simulation time in seconds.

    Returns:
        Formatted time string "HH:MM:SS".
    """
    total_seconds = int(sim_time)
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
