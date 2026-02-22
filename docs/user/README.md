# SimLab User Manual

**Installation, Controls, Display Reference, and Scenario Walkthroughs for the SimLab PWR Simulator**

This manual covers everything you need to install, operate, and master the SimLab command-line Pressurized Water Reactor simulator. From first launch through advanced scenario missions, each chapter builds on the previous one so you can learn at your own pace.

## Audience

This manual is for:

- **New users** who want to install the simulator and start exploring reactor behavior immediately
- **Students** studying nuclear engineering who want hands-on experience with reactor dynamics
- **Self-learners** curious about how nuclear reactors work and how operators control them

No nuclear engineering background is required. The simulator teaches reactor behavior through direct interaction -- you learn by doing.

## Chapters

1. **[Installation and Quick Start](01-installation.md)** -- Get SimLab running on your system and see reactor gauges moving within two minutes

2. **[Keyboard Controls Reference](02-controls.md)** -- Every key binding explained: rod control, throttle, SCRAM, time warp, and go-critical automation

3. **[Display Elements Reference](03-display.md)** -- What every gauge, indicator, and number on the terminal screen means

4. **[Operating Modes](04-modes.md)** -- Sandbox mode for free exploration, scenario mode for guided missions, and time warp for accelerated simulation

5. **[Scenario 1: Startup to Power](05-startup-to-power.md)** -- Step-by-step walkthrough of bringing a cold reactor to 50% power

6. **[Scenario 2: Xenon Transient](06-xenon-transient.md)** -- Managing the xenon poison transient during a power reduction

7. **[Scenario 3: Emergency Shutdown](07-emergency-shutdown.md)** -- SCRAM the reactor and cool down to safe temperatures

8. **[Troubleshooting](08-troubleshooting.md)** -- Common issues, error messages, and platform-specific fixes

## Quick Start

```
git clone <repository-url>
cd simlab
pip install windows-curses    # Windows only -- skip on macOS/Linux
python -m simlab              # Launches sandbox mode at cold shutdown
```

Press **W** to raise control rods and watch the neutron count climb. Press **G** to let the automation take over and bring the reactor to criticality. Once critical, use **R** to open the steam throttle and raise power. Press **T** to speed up time (1x / 10x / 100x). Press **Q** to quit.

For the full walkthrough, see [Chapter 1: Installation and Quick Start](01-installation.md).

## Related Manuals

- **[Theory Manual](../theory/)** -- Mathematical derivations of every physics model in the simulator
- **[Developer Manual](../developer/)** -- Architecture, module reference, and extension guides for contributors

---

*SimLab User Manual -- generated for SimLab v1.0*
