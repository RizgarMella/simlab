# Troubleshooting

This section covers common issues you may encounter when running SimLab, organized by category. Each entry describes the problem, its cause, and the solution.

## Terminal Issues

### "Terminal too small: NxM (minimum 80x24)"

**Cause:** Your terminal window is smaller than the minimum required dimensions. SimLab needs at least 80 columns by 24 rows to render the reactor display.

**Solution:** Resize your terminal window to at least 80 columns wide and 24 rows tall. On most systems, you can drag the window edges or use your terminal's preferences to set a default size.

---

### Garbled or missing display characters

**Cause:** Your terminal emulator does not properly support curses or ANSI escape sequences. Some older terminals or basic console windows lack the capabilities SimLab requires.

**Solution:** Use a modern terminal emulator:
- **Windows:** Windows Terminal (recommended), PowerShell, or Git Bash
- **macOS:** iTerm2 or the built-in Terminal.app
- **Linux:** GNOME Terminal, Konsole, or any modern xterm-compatible emulator

Avoid using raw `cmd.exe` on older Windows versions, as it has limited curses support.

---

### No colors visible

**Cause:** Your terminal may not support 256 colors, or the curses color initialization is not detecting color capability.

**Solution:**
- On Linux/macOS, ensure the `TERM` environment variable is set appropriately (e.g., `xterm-256color`):
  ```
  export TERM=xterm-256color
  ```
- On Windows, use Windows Terminal, which has full color support out of the box.
- If colors still do not appear, your terminal may be running in a restricted mode. Check your terminal preferences for color settings.

---

### Display corrupts after resize

**Cause:** The curses library sometimes experiences rendering glitches when the terminal is resized during active display updates.

**Solution:** Resize your terminal slowly (the application handles `KEY_RESIZE` events and attempts to rebuild the layout). If the display remains corrupted, quit with **Q** and restart the simulator. Alternatively, set your terminal to the desired size before launching SimLab.

---

## Installation Issues

### "No module named '_curses'" on Windows

**Cause:** The `windows-curses` package is not installed. Python on Windows does not include curses support by default.

**Solution:** Install the Windows curses package:
```
pip install windows-curses
```

See the [Installation Guide](01-installation.md) for complete setup instructions.

---

### "No module named 'simlab'"

**Cause:** Python cannot find the SimLab package. This usually means you are running the command from the wrong directory, or the Python path is not configured.

**Solution:** Run SimLab from the repository root directory (the directory containing `src/`):

```
python -m simlab
```

If that does not work, set the Python path explicitly:
- Linux/macOS: `export PYTHONPATH=src`
- Windows PowerShell: `$env:PYTHONPATH = "src"`
- Windows cmd: `set PYTHONPATH=src`

Then run `python -m simlab` again.

---

### Python version errors

**Cause:** SimLab requires Python 3.10 or later. Older Python versions lack language features used in the codebase (type union syntax, match statements, etc.).

**Solution:** Check your Python version:
```
python --version
```

If the version is below 3.10, upgrade Python from [python.org](https://www.python.org/downloads/) or use your system package manager.

---

## Simulation Issues

### Power drops to zero and will not recover

**Cause:** The reactor went subcritical due to excessive rod insertion or xenon buildup adding too much negative reactivity. With insufficient neutron population, the chain reaction cannot sustain itself.

**Solution:** Withdraw rods by pressing **W** (Group 1) or **E** (Group 2) to add positive reactivity. If xenon poisoning caused the drop (check XENON WORTH -- if it is very negative), you may need to wait for xenon to decay before the reactor can restart. Use time warp (**T**) to speed up the waiting period, or restart the scenario.

---

### Temperatures rising uncontrollably

**Cause:** The throttle is closed (0%) or too low while reactor power is high. Heat is being produced by fission but not removed by the steam generator.

**Solution:** Open the throttle immediately by pressing **R** (each press adds 5%). Heat production from fission must be balanced by heat removal through the steam generator. A good rule of thumb: keep the throttle at roughly the same percentage as your power level.

---

### SCRAM will not undo

**Cause:** SCRAM is a one-way emergency action by design. Once initiated, the rods drop to full insertion and the SCRAM state persists. There is no "undo SCRAM" button in a real reactor, and SimLab follows this convention.

**Solution:** After a SCRAM, the reactor is in a deeply subcritical state. To restart:
- You would need to manually withdraw rods (W/E keys) to achieve criticality again
- In practice, restarting the scenario by quitting (**Q**) and relaunching is the simplest approach

---

### Go-critical automation aborted unexpectedly

**Cause:** A manual rod key (W, S, E, or D) or the SCRAM key (SPACE) was pressed while the automation was running. Any manual rod or SCRAM input immediately aborts the active automation as an operator interlock safety feature.

**Solution:** Press **G** to restart the go-critical automation. Avoid pressing rod or SCRAM keys while automation is active unless you intentionally want to take manual control.

---

### Time warp seems stuck

**Cause:** The time warp key (**T**) cycles through three values: 1x, 10x, 100x, then back to 1x. If you are at 100x and press T, it returns to 1x (which may feel like the simulation slowed down or "stuck").

**Solution:** Check the WARP indicator in the header bar. Press **T** to cycle to your desired speed. The cycle is: 1x -> 10x -> 100x -> 1x.

---

### Rod movement seems slow

**Cause:** Rods are rate-limited to 72 steps per minute (approximately 1 step every 0.83 seconds). At 1x warp, it takes approximately 190 seconds (over 3 minutes) to fully withdraw one rod group from 0 to 228 steps.

**Solution:** Use time warp (**T**) to speed up rod movement. At 10x warp, full withdrawal takes approximately 19 seconds. Alternatively, use the go-critical automation (**G**) for the startup phase, which handles rod withdrawal automatically and benefits from time warp acceleration.

---

### Xenon worth keeps getting more negative

**Cause:** This is the expected xenon transient behavior after a power reduction. When power decreases, iodine-135 (accumulated at the previous higher power level) continues decaying into xenon-135, while reduced neutron flux burns less xenon. The net effect is xenon buildup above equilibrium, producing increasingly negative reactivity.

**Solution:** This is normal physics, not a bug. Xenon will peak and then decay back toward a new equilibrium at the lower power level. Compensate by withdrawing rods gradually to offset the increasing xenon poison. See [Scenario 2: Xenon Transient](06-xenon-transient.md) for a detailed walkthrough.

---

## Scenario Issues

### Scenario stability timer keeps resetting

**Cause:** Power drifted outside the target band (45-55% for Scenarios 1 and 2). Even a brief excursion outside the band resets the stability timer to zero. The timer only counts while power is *continuously* within the band.

**Solution:** Make smaller, more deliberate adjustments. A single rod step or throttle press is often sufficient. Avoid large corrections that cause power to oscillate through the target band. Wait for the reactor to settle after each adjustment before making another.

---

### "MISSION FAILED" in Xenon Transient scenario

**Cause:** Power exceeded 110% or dropped below 5%. The most common causes:
- **Over-compensation:** Withdrawing too many rods to fight xenon buildup, then power spikes when xenon starts decaying
- **Under-compensation:** Not withdrawing rods at all as xenon builds, causing power to drop below the minimum

**Solution:** Restart the scenario and use gentler, more frequent adjustments. Watch the XENON WORTH trend to anticipate whether xenon is still building (getting more negative) or has peaked (becoming less negative). Adjust rods in small increments (2-3 steps) rather than large moves.

---

### Nothing happens in Emergency Shutdown after SCRAM

**Cause:** The cooldown process takes time, even at normal simulation speed. After SCRAM, the reactor stops producing fission heat, but decay heat (~7% initially) keeps temperatures elevated. The steam generator must gradually remove this residual heat.

**Solution:** Press **T** to engage 100x time warp. The cooldown requires significant sim-time for T_ave to drop below the 200 C target. At 100x warp, you can watch temperatures decrease in real time over several seconds. Keep the throttle at 100% for maximum heat removal rate.

---

*Previous: [Scenario 3: Emergency Shutdown](07-emergency-shutdown.md) | Next: [Chapter 9: Automation Reference](09-automation.md)*
