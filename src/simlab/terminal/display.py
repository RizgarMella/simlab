"""Screen layout manager and full-frame rendering for the reactor display.

Manages curses windows for each screen region and renders the complete
reactor state into a retro 1970s mainframe terminal aesthetic. The display
adapts to terminal dimensions with a minimum 80x32 enforced.

Screen regions (top to bottom):
    Header          - Title, simulation clock, time warp factor
    Power           - Log-scale power gauge, detector range readout
    Temperatures    - T_fuel, T_hot, T_cold, T_ave bar gauges, steam temp
    Rods            - Group 1 and Group 2 position gauges with step counts
    Systems         - Throttle, xenon worth, decay heat, boron, samarium,
                      pressurizer pressure, pressurizer level
    Alarms          - Active alarm annunciator panel (up to 3 alarms)
    Event Log       - Scrolling timestamped event messages
    Key Legend      - Key bindings strip

Layout uses whitespace and alignment for separation -- no box-drawing
characters. Uppercase headers for retro feel. Color for status indication.
Bold/reverse for critical values. No ANSI blink.

Exports:
    MIN_HEIGHT, MIN_WIDTH   - Minimum terminal dimensions
    TerminalTooSmall        - Exception for undersized terminals
    DisplayLayout           - Window manager for all screen regions
    render_frame            - Full-frame render from Simulator state
"""

from __future__ import annotations

import curses

from simlab.engine.simulation import Simulator
from simlab.physics.instruments import (
    active_detector_ranges,
    intermediate_range_reading,
    power_range_reading,
    source_range_reading,
)
from simlab.physics.reactivity import to_pcm
from simlab.terminal.event_log import EventLog
from simlab.terminal.input_handler import format_key_legend
from simlab.terminal.gauges import (
    ALARM,
    DEFAULT,
    HEADER,
    LABEL_WIDTH,
    NORMAL,
    WARNING,
    draw_bar,
    draw_log_bar,
    draw_value,
    format_sim_time,
    status_color,
)

# ---------------------------------------------------------------------------
# Minimum terminal dimensions
# ---------------------------------------------------------------------------

MIN_HEIGHT: int = 32
MIN_WIDTH: int = 80

# ---------------------------------------------------------------------------
# Region height allocation
# ---------------------------------------------------------------------------

HEADER_H: int = 3
POWER_H: int = 4
TEMP_H: int = 5
ROD_H: int = 4
SYSTEMS_H: int = 9   # Throttle, xenon, decay heat, boron, samarium, przr press, przr level
ALARMS_H: int = 4    # Alarm annunciator panel (header + 3 alarm slots)
LEGEND_H: int = 2

# Minimum space for event log (remaining rows)
_FIXED_H: int = HEADER_H + POWER_H + TEMP_H + ROD_H + SYSTEMS_H + ALARMS_H + LEGEND_H

# Bar gauge width (characters including brackets)
BAR_WIDTH: int = 30


class TerminalTooSmall(Exception):
    """Raised when terminal dimensions are below minimum requirements.

    Attributes:
        height: Current terminal height.
        width: Current terminal width.
    """

    def __init__(self, height: int, width: int) -> None:
        self.height = height
        self.width = width
        super().__init__(
            f"Terminal too small: {width}x{height} (minimum {MIN_WIDTH}x{MIN_HEIGHT})"
        )


class DisplayLayout:
    """Manages curses windows for all screen regions.

    Creates a window for each display region based on terminal dimensions.
    Windows are stored as instance attributes for direct access by
    render functions.

    Attributes:
        header_win: Title and clock region.
        power_win: Power gauge and detector readout.
        temp_win: Temperature bar gauges.
        rod_win: Rod position gauges.
        systems_win: Throttle, xenon, decay heat, boron, samarium, pressurizer.
        alarms_win: Active alarm annunciator panel.
        event_win: Scrolling event log.
        legend_win: Key bindings strip.
    """

    def __init__(self, stdscr: curses.window) -> None:
        """Create display layout from current terminal dimensions.

        Args:
            stdscr: The curses standard screen.

        Raises:
            TerminalTooSmall: If terminal is below MIN_HEIGHT x MIN_WIDTH.
        """
        self._create_windows(stdscr)

    def _create_windows(self, stdscr: curses.window) -> None:
        """Create or recreate all curses windows based on terminal size.

        Args:
            stdscr: The curses standard screen.

        Raises:
            TerminalTooSmall: If terminal is below minimum dimensions.
        """
        height, width = stdscr.getmaxyx()

        if height < MIN_HEIGHT or width < MIN_WIDTH:
            raise TerminalTooSmall(height, width)

        # Event log fills remaining vertical space
        event_h = height - _FIXED_H
        if event_h < 2:
            event_h = 2

        # Vertical positions (top-down stacking)
        y = 0
        self.header_win = curses.newwin(HEADER_H, width, y, 0)
        y += HEADER_H

        self.power_win = curses.newwin(POWER_H, width, y, 0)
        y += POWER_H

        self.temp_win = curses.newwin(TEMP_H, width, y, 0)
        y += TEMP_H

        self.rod_win = curses.newwin(ROD_H, width, y, 0)
        y += ROD_H

        self.systems_win = curses.newwin(SYSTEMS_H, width, y, 0)
        y += SYSTEMS_H

        self.alarms_win = curses.newwin(ALARMS_H, width, y, 0)
        y += ALARMS_H

        self.event_win = curses.newwin(event_h, width, y, 0)
        y += event_h

        # Legend at the very bottom
        legend_y = height - LEGEND_H
        self.legend_win = curses.newwin(LEGEND_H, width, legend_y, 0)

    def recreate(self, stdscr: curses.window) -> None:
        """Handle terminal resize by recreating all windows.

        Call this when KEY_RESIZE is received. Destroys old windows
        and creates new ones from the new terminal dimensions.

        Args:
            stdscr: The curses standard screen (with updated dimensions).

        Raises:
            TerminalTooSmall: If new dimensions are below minimum.
        """
        self._create_windows(stdscr)


# ---------------------------------------------------------------------------
# Sub-render functions (one per region)
# ---------------------------------------------------------------------------


def _render_header(
    win: curses.window,
    sim_time: float,
    time_warp: int,
    mode_text: str = "",
) -> None:
    """Render the header region: title, clock, time warp, and mode/scenario.

    DISP-01: Retro aesthetic with uppercase title.
    DISP-06: Simulation clock and warp factor.
    Row 2: Mode and scenario status text (if any).
    """
    win.erase()
    _, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    # Title centered on row 0
    title = "SIMLAB REACTOR CONTROL"
    title_col = max(0, (width - len(title)) // 2)
    try:
        win.addnstr(0, title_col, title, width - title_col - 1, header_attr)
    except curses.error:
        pass

    # Clock and warp on row 1, right-aligned
    clock_str = format_sim_time(sim_time)
    warp_str = f"WARP: {time_warp}X"
    info = f"CLOCK: {clock_str}    {warp_str}"
    info_col = max(0, width - len(info) - 2)
    try:
        win.addnstr(1, info_col, info, width - info_col - 1, header_attr)
    except curses.error:
        pass

    # Mode/scenario status on row 2
    if mode_text:
        try:
            win.addnstr(2, 2, mode_text, width - 4, header_attr)
        except curses.error:
            pass

    win.noutrefresh()


def _render_power(
    win: curses.window,
    power_n: float,
    params: object,
) -> None:
    """Render the power region: log-scale gauge and detector readout.

    DISP-02: Log-scale power gauge spanning full operating range.
    DISP-04: Active detector range readout.
    """
    win.erase()
    _, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    # Section header
    try:
        win.addnstr(0, 1, "REACTOR POWER", width - 2, header_attr)
    except curses.error:
        pass

    # Power color: alarm if > 105%
    power_pct = power_n * 100.0
    if power_pct > 105.0:
        pwr_color = curses.color_pair(ALARM) | curses.A_BOLD
    elif power_pct > 100.0:
        pwr_color = curses.color_pair(WARNING)
    else:
        pwr_color = curses.color_pair(NORMAL)

    # Log-scale power gauge
    bar_w = min(BAR_WIDTH, width - LABEL_WIDTH - 20)
    suffix = f"{power_pct:8.4f} %"
    draw_log_bar(win, 1, 1, "POWER (LOG)", power_n, -8.0, 0.1, bar_w, pwr_color, suffix)

    # Active detector range readout
    ranges = active_detector_ranges(power_n, params)
    if "POWER" in ranges:
        reading = power_range_reading(power_n, params)
        det_text = f"POWER RANGE     {reading:8.2f} %"
    elif "INTERMEDIATE" in ranges:
        reading = intermediate_range_reading(power_n, params)
        det_text = f"INTERM RANGE    {reading:+6.2f} DEC"
    elif "SOURCE" in ranges:
        reading = source_range_reading(power_n, params)
        det_text = f"SOURCE RANGE    {reading:10.1f} CPS"
    else:
        det_text = "NO RANGE ACTIVE"

    det_attr = curses.color_pair(DEFAULT)
    try:
        win.addnstr(2, LABEL_WIDTH + 3, det_text, width - LABEL_WIDTH - 4, det_attr)
    except curses.error:
        pass

    win.noutrefresh()


def _render_temperatures(
    win: curses.window,
    T_fuel: float,
    T_hot: float,
    T_cold: float,
    T_ave: float,
    T_secondary: float,
) -> None:
    """Render the temperature region: fuel, hot, cold, ave gauges + steam temp.

    DISP-02: Bar gauges for temperatures.
    DISP-03: Hot leg, cold leg, T_ave display.
    DISP-05: Secondary/steam temperature (STEM-03).
    """
    win.erase()
    _, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    try:
        win.addnstr(0, 1, "TEMPERATURES", width - 2, header_attr)
    except curses.error:
        pass

    bar_w = min(BAR_WIDTH, width - LABEL_WIDTH - 20)

    # T_fuel: range 0-1200 degC, warn at 800, alarm at 1000
    fuel_color = status_color(T_fuel, 800.0, 1000.0)
    draw_bar(win, 1, 1, "T FUEL", T_fuel, 1200.0, bar_w, fuel_color,
             f"{T_fuel:7.1f} C")

    # T_hot: range 200-350 degC (display range, gauge 0-400 for context)
    hot_color = curses.color_pair(NORMAL)
    draw_bar(win, 2, 1, "T HOT LEG", T_hot, 400.0, bar_w, hot_color,
             f"{T_hot:7.1f} C")

    # T_cold: range 200-350 degC
    cold_color = curses.color_pair(NORMAL)
    draw_bar(win, 3, 1, "T COLD LEG", T_cold, 400.0, bar_w, cold_color,
             f"{T_cold:7.1f} C")

    # T_ave + steam temp on row 4 as numeric values
    ave_attr = curses.color_pair(DEFAULT)
    draw_value(win, 4, 1, "T AVE", T_ave, "{:7.1f} C", ave_attr)

    # Steam temp (STEM-03) to the right
    steam_text = f"STEAM TEMP  {T_secondary:7.1f} C"
    steam_col = LABEL_WIDTH + bar_w + 8
    if steam_col + len(steam_text) < width:
        try:
            win.addnstr(4, steam_col, steam_text, width - steam_col - 1,
                        curses.color_pair(DEFAULT))
        except curses.error:
            pass

    win.noutrefresh()


def _render_rods(
    win: curses.window,
    rod1_pos: int,
    rod1_total: int,
    rod1_scrammed: bool,
    rod2_pos: int,
    rod2_total: int,
    rod2_scrammed: bool,
) -> None:
    """Render the rod position region: group 1 and group 2 gauges.

    DISP-02: Bar gauges with step counts for each rod group.
    Uses ALARM + A_REVERSE if rod is scrammed.
    """
    win.erase()
    _, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    try:
        win.addnstr(0, 1, "CONTROL RODS", width - 2, header_attr)
    except curses.error:
        pass

    bar_w = min(BAR_WIDTH, width - LABEL_WIDTH - 20)

    # Rod 1
    if rod1_scrammed:
        rod1_color = curses.color_pair(ALARM) | curses.A_REVERSE
    else:
        rod1_color = curses.color_pair(NORMAL)
    rod1_suffix = f"{rod1_pos:3d}/{rod1_total}"
    if rod1_scrammed:
        rod1_suffix += " SCRAM"
    draw_bar(win, 1, 1, "GROUP 1", float(rod1_pos), float(rod1_total),
             bar_w, rod1_color, rod1_suffix)

    # Rod 2
    if rod2_scrammed:
        rod2_color = curses.color_pair(ALARM) | curses.A_REVERSE
    else:
        rod2_color = curses.color_pair(NORMAL)
    rod2_suffix = f"{rod2_pos:3d}/{rod2_total}"
    if rod2_scrammed:
        rod2_suffix += " SCRAM"
    draw_bar(win, 2, 1, "GROUP 2", float(rod2_pos), float(rod2_total),
             bar_w, rod2_color, rod2_suffix)

    win.noutrefresh()


def _render_systems(
    win: curses.window,
    throttle_pct: float,
    xenon_worth_pcm: float,
    decay_heat_pct: float,
    boron_ppm: float,
    boron_worth_pcm: float,
    boron_active: bool,
    samarium_worth_pcm: float,
    przr_pressure: float,
    przr_pressure_min: float,
    przr_pressure_max: float,
    przr_level: float,
    przr_level_min: float,
    przr_level_max: float,
    heater_on: bool,
    spray_on: bool,
) -> None:
    """Render the systems region: throttle, xenon, decay, boron, samarium, pressurizer.

    DISP-05: Throttle position gauge.
    Xenon worth in pcm with color thresholds.
    Decay heat as percentage.
    Boron PPM and worth with active-change highlighting.
    Samarium worth in pcm.
    Pressurizer pressure and level with bar gauges and heater/spray status.
    """
    win.erase()
    _, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    try:
        win.addnstr(0, 1, "SYSTEMS", width - 2, header_attr)
    except curses.error:
        pass

    bar_w = min(BAR_WIDTH, width - LABEL_WIDTH - 20)

    # Row 1: Throttle position (0-100%)
    throttle_color = curses.color_pair(NORMAL)
    draw_bar(win, 1, 1, "THROTTLE", throttle_pct, 100.0, bar_w, throttle_color,
             f"{throttle_pct:5.1f} %")

    # Row 2: Xenon worth (pcm, negative value) -- warn at -2000, alarm at -3000
    abs_xe = abs(xenon_worth_pcm)
    if abs_xe >= 3000.0:
        xe_color = curses.color_pair(ALARM) | curses.A_BOLD
    elif abs_xe >= 2000.0:
        xe_color = curses.color_pair(WARNING)
    else:
        xe_color = curses.color_pair(NORMAL)
    draw_value(win, 2, 1, "XENON WORTH", xenon_worth_pcm, "{:+8.1f} PCM", xe_color)

    # Row 3: Decay heat (%)
    dh_attr = curses.color_pair(DEFAULT)
    draw_value(win, 3, 1, "DECAY HEAT", decay_heat_pct, "{:6.2f} %", dh_attr)

    # Row 4: Boron (PPM + worth in pcm, WARNING color when actively changing)
    boron_attr = curses.color_pair(WARNING) if boron_active else curses.color_pair(NORMAL)
    boron_label = f"{'BORON':>{LABEL_WIDTH}s}"
    boron_val = f" {boron_ppm:6.0f} PPM  {boron_worth_pcm:+8.0f} PCM"
    try:
        win.addnstr(4, 1, boron_label, LABEL_WIDTH, boron_attr)
        win.addnstr(4, 1 + LABEL_WIDTH, boron_val, width - LABEL_WIDTH - 2, boron_attr)
    except curses.error:
        pass

    # Row 5: Samarium worth (pcm)
    sm_attr = curses.color_pair(NORMAL)
    draw_value(win, 5, 1, "SAMARIUM", samarium_worth_pcm, "{:+8.1f} PCM", sm_attr)

    # Row 6: Pressurizer pressure with bar gauge and heater status
    przr_p_color = curses.color_pair(NORMAL)
    htrs_text = "HTRS: ON" if heater_on else "HTRS: OFF"
    htrs_color = curses.color_pair(WARNING) if heater_on else curses.color_pair(DEFAULT)
    przr_p_range = przr_pressure_max - przr_pressure_min
    przr_p_val = przr_pressure - przr_pressure_min
    draw_bar(win, 6, 1, "PRZR PRESS", przr_p_val, przr_p_range, bar_w, przr_p_color,
             f"{przr_pressure:6.0f} PSI")
    # Heater status indicator after the bar value
    htrs_col = LABEL_WIDTH + bar_w + 16
    if htrs_col + len(htrs_text) < width:
        try:
            win.addnstr(6, htrs_col, htrs_text, width - htrs_col - 1, htrs_color)
        except curses.error:
            pass

    # Row 7: Pressurizer level with bar gauge and spray status
    przr_l_color = curses.color_pair(NORMAL)
    spray_text = "SPRAY: ON" if spray_on else "SPRAY: OFF"
    spray_color = curses.color_pair(WARNING) if spray_on else curses.color_pair(DEFAULT)
    przr_l_range = przr_level_max - przr_level_min
    przr_l_val = przr_level - przr_level_min
    draw_bar(win, 7, 1, "PRZR LEVEL", przr_l_val, przr_l_range, bar_w, przr_l_color,
             f"{przr_level:5.1f} %")
    # Spray status indicator after the bar value
    spray_col = LABEL_WIDTH + bar_w + 16
    if spray_col + len(spray_text) < width:
        try:
            win.addnstr(7, spray_col, spray_text, width - spray_col - 1, spray_color)
        except curses.error:
            pass

    win.noutrefresh()


def _render_alarms(
    win: curses.window,
    alarm_system: object | None,
) -> None:
    """Render the alarm annunciator panel.

    Shows up to 3 active alarms with color-coded severity (WARNING=yellow,
    ALARM=red) and status indicators (! for ACTIVE, * for ACKNOWLEDGED).
    Displays "ALL CLEAR" when no alarms are active.

    Args:
        win: Curses window for the alarms region.
        alarm_system: AlarmSystem instance, or None if alarms disabled.
    """
    win.erase()
    _, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    if alarm_system is None:
        try:
            win.addnstr(0, 1, "ALARMS", width - 2, header_attr)
            win.addnstr(1, 3, "DISABLED", width - 4, curses.color_pair(DEFAULT))
        except curses.error:
            pass
        win.noutrefresh()
        return

    # Import here to avoid circular dependency at module level
    from simlab.monitoring.alarms import AlarmSeverity, AlarmStatus

    active = alarm_system.active_alarms()
    count = alarm_system.active_count()

    # Header with count
    if count > 0:
        header_text = f"ALARMS ({count} ACTIVE)"
    else:
        header_text = "ALARMS"
    try:
        win.addnstr(0, 1, header_text, width - 2, header_attr)
    except curses.error:
        pass

    if not active:
        # No active alarms
        try:
            win.addnstr(1, 3, "ALL CLEAR", width - 4, curses.color_pair(NORMAL))
        except curses.error:
            pass
    else:
        # Show up to 3 alarms
        display_count = min(len(active), 3)
        for i in range(display_count):
            if i == 2 and len(active) > 3:
                # Last row shows overflow indicator
                overflow = len(active) - 2
                try:
                    win.addnstr(3, 3, f"+{overflow} more", width - 4,
                                curses.color_pair(DEFAULT))
                except curses.error:
                    pass
                break

            alarm = active[i]
            row = i + 1

            # Severity color
            if alarm.definition.severity == AlarmSeverity.ALARM:
                sev_color = curses.color_pair(ALARM) | curses.A_BOLD
                sev_tag = "ALARM"
            else:
                sev_color = curses.color_pair(WARNING)
                sev_tag = "WARN "

            # Status indicator
            if alarm.status == AlarmStatus.ACTIVE:
                status_char = "!"
            else:
                status_char = "*"

            alarm_text = f"{status_char} {sev_tag}  {alarm.definition.name}"
            try:
                win.addnstr(row, 3, alarm_text, width - 4, sev_color)
            except curses.error:
                pass

    win.noutrefresh()


def _render_event_log(
    win: curses.window,
    event_log: EventLog,
) -> None:
    """Render the event log region with header and scrolling events.

    Adds EVENT LOG header in row 0, then delegates event rendering
    to the EventLog.render() method in the remaining space.
    """
    win.erase()
    height, width = win.getmaxyx()
    header_attr = curses.color_pair(HEADER) | curses.A_BOLD

    try:
        win.addnstr(0, 1, "EVENT LOG", width - 2, header_attr)
    except curses.error:
        pass

    # Create a sub-region for the event log content (skip header row)
    if height > 1:
        # Render events manually in the same window starting at row 1
        visible_height = height - 1
        events = list(event_log.events)[-visible_height:]
        start_row = 1 + (visible_height - len(events))
        for i, event in enumerate(events):
            row = start_row + i
            try:
                win.addnstr(row, 1, event, width - 2, curses.color_pair(DEFAULT))
            except curses.error:
                pass

    win.noutrefresh()


def _render_legend(win: curses.window) -> None:
    """Render the key bindings legend strip (one or two lines).

    Displays actual key bindings from the input handler module.
    Supports both single-string (legacy) and list-of-strings (two-row) return.
    """
    win.erase()
    _, width = win.getmaxyx()
    legend_attr = curses.color_pair(HEADER)

    legend = format_key_legend()
    if isinstance(legend, list):
        for i, line in enumerate(legend):
            try:
                win.addnstr(i, 1, line, width - 2, legend_attr)
            except curses.error:
                pass
    else:
        try:
            win.addnstr(0, 1, legend, width - 2, legend_attr)
        except curses.error:
            pass

    win.noutrefresh()


# ---------------------------------------------------------------------------
# Main render function
# ---------------------------------------------------------------------------


def render_frame(
    layout: DisplayLayout,
    sim: Simulator,
    event_log: EventLog,
    mode_text: str = "",
    alarm_system: object | None = None,
) -> None:
    """Render one complete frame of the reactor display.

    Reads all display values from the Simulator, calls each sub-render
    function, and finishes with curses.doupdate() for an atomic screen
    update.

    This function is designed to be called at ~10 FPS from the main loop.

    Args:
        layout: DisplayLayout with all curses windows.
        sim: Simulator instance with current reactor state.
        event_log: EventLog with recent events.
        mode_text: Optional mode/scenario status text for header row 2.
        alarm_system: Optional AlarmSystem instance for alarm display.
    """
    # Extract all display values from the simulator
    state = sim.state
    params = sim.params

    # Power
    power_n = state.n

    # Temperatures
    T_fuel = state.T_fuel
    T_hot = state.T_hot
    T_cold = state.T_cold
    T_ave = (T_hot + T_cold) / 2.0
    T_secondary = params.T_secondary

    # Rods
    rod1_pos = sim.rod1.position
    rod1_total = sim.rod1.total_steps
    rod1_scrammed = sim.rod1.is_scrammed
    rod2_pos = sim.rod2.position
    rod2_total = sim.rod2.total_steps
    rod2_scrammed = sim.rod2.is_scrammed

    # Throttle
    throttle_pct = sim.sg_heat_fraction * 100.0

    # Xenon worth (convert dk/k to pcm)
    xenon_worth_pcm = to_pcm(sim.get_xenon_worth())

    # Decay heat (percentage)
    decay_heat_pct = sim.get_decay_heat_fraction() * 100.0

    # Boron
    boron_ppm = sim.boron_ppm
    boron_worth_pcm = to_pcm(sim.get_boron_worth())
    boron_active = sim.boron_rate != 0.0

    # Samarium worth
    samarium_worth_pcm = to_pcm(sim.get_samarium_worth())

    # Pressurizer
    przr_pressure = sim.przr_pressure
    przr_level = sim.przr_level
    heater_on = sim.heater_on
    spray_on = sim.spray_on

    # Time
    sim_time = state.sim_time
    time_warp = sim.time_warp

    # Render each region
    _render_header(layout.header_win, sim_time, time_warp, mode_text)
    _render_power(layout.power_win, power_n, params)
    _render_temperatures(layout.temp_win, T_fuel, T_hot, T_cold, T_ave, T_secondary)
    _render_rods(layout.rod_win, rod1_pos, rod1_total, rod1_scrammed,
                 rod2_pos, rod2_total, rod2_scrammed)
    _render_systems(layout.systems_win, throttle_pct, xenon_worth_pcm,
                    decay_heat_pct, boron_ppm, boron_worth_pcm, boron_active,
                    samarium_worth_pcm,
                    przr_pressure, params.przr_pressure_min, params.przr_pressure_max,
                    przr_level, params.przr_level_min, params.przr_level_max,
                    heater_on, spray_on)
    _render_alarms(layout.alarms_win, alarm_system)
    _render_event_log(layout.event_win, event_log)
    _render_legend(layout.legend_win)

    # Atomic screen update
    curses.doupdate()
