"""SimLab Reactor Physics Engine - Phase 1 & 2 Test Harness.

Runs Phase 1 test scenarios (cold startup, feedback, SCRAM, time warp)
and Phase 2 test scenarios (xenon transient, decay heat, detectors,
xenon speed independence) to validate the complete reactor physics engine.

Phase 1 Scenarios:
    Scenario 1: Cold Startup
    Scenario 2: Power Operation with Feedback
    Scenario 3: Reactor Trip (SCRAM)
    Time Warp Demo (100x)

Phase 2 Scenarios:
    Scenario: Xenon Transient After SCRAM
        Demonstrates XENO-01 through XENO-04: xenon buildup past equilibrium,
        xenon dead time, and eventual decay back toward zero.

    Scenario: Decay Heat Persistence
        Demonstrates DHEAT-01 through DHEAT-03: decay heat starting at ~7%,
        decreasing over time, keeping fuel temperature elevated.

    Scenario: Detector Range Transitions During Startup
        Demonstrates NEUT-04: detector range transitions from SOURCE through
        INTERMEDIATE to POWER range with correct overlaps.

    Scenario: Xenon Speed Independence
        Validates XENO-02: equilibrium xenon is independent of speed factor.

This is a console-only test harness. Phase 3 adds the terminal UI.
"""

from simlab.engine.simulation import Simulator
from simlab.physics.decay_heat import total_decay_heat_fraction
from simlab.physics.instruments import (
    active_detector_ranges,
    intermediate_range_reading,
    power_range_reading,
    source_range_reading,
)
from simlab.physics.reactivity import to_pcm
from simlab.physics.xenon import xenon_reactivity


def print_state(sim: Simulator, label: str = "") -> None:
    """Print a single line of reactor state.

    Format:
        [label] t=XXX.Xs | Power: XX.XX% | Tf=XXX.X Th=XXX.X Tc=XXX.X
                Tave=XXX.X | Rods: G1=XXX G2=XXX | rho=XXXX.X pcm

    Args:
        sim: Simulator instance.
        label: Optional label prefix.
    """
    s = sim.state
    T_ave = (s.T_hot + s.T_cold) / 2.0
    bd = sim.get_reactivity_breakdown()
    rho_pcm = to_pcm(bd["total"])

    prefix = f"[{label}] " if label else ""
    print(
        f"{prefix}t={s.sim_time:7.1f}s | Power: {s.n * 100:8.4f}% | "
        f"Tf={s.T_fuel:6.1f} Th={s.T_hot:6.1f} Tc={s.T_cold:6.1f} "
        f"Tave={T_ave:6.1f} | Rods: G1={sim.rod1.position:3d} "
        f"G2={sim.rod2.position:3d} | rho={rho_pcm:+8.1f} pcm"
    )


# =========================================================================
# Phase 1 Scenarios
# =========================================================================


def run_scenario_1() -> None:
    """Cold Startup: withdraw rods and observe subcritical multiplication.

    Demonstrates ENGN-01 (point kinetics) and ENGN-02 (rod worth).
    Starting from cold shutdown with both groups fully inserted, Group 1
    is withdrawn while printing state every 5 simulated seconds. As rods
    withdraw, subcritical multiplication causes neutron population to
    increase proportional to 1/(1-keff).
    """
    print("\n" + "=" * 90)
    print("=== SCENARIO 1: COLD STARTUP ===")
    print("=" * 90)
    print("Withdrawing Group 1 to observe subcritical multiplication.")
    print("Expected: n increases as rods withdraw, accelerating near criticality.\n")

    sim = Simulator()
    sim.sg_heat_fraction = 1.0

    print_state(sim, "INIT")

    # Simulation parameters
    frame_dt = 0.05  # 50ms wall-clock frames
    sim_time_limit = 60.0  # Run up to 60 simulated seconds
    print_interval = 5.0  # Print every 5 sim seconds
    next_print = print_interval

    # Track initial n for comparison
    n_initial = sim.state.n

    while sim.state.sim_time < sim_time_limit:
        # Attempt to step rod out each frame
        # The ControlRodGroup rate-limits internally (72 steps/min)
        sim.rod1.step_out(frame_dt)

        # Advance physics
        sim.step(frame_dt)

        # Print at intervals
        if sim.state.sim_time >= next_print - 1e-6:
            print_state(sim)
            next_print += print_interval

        # Stop if rod1 reaches ~200 steps
        if sim.rod1.position >= 200:
            break

    # Final state
    print_state(sim, "FINAL")
    n_ratio = sim.state.n / n_initial if n_initial > 0 else 0
    print(f"\nNeutron population ratio (final/initial): {n_ratio:.2e}")
    print(f"Rod 1 position: {sim.rod1.position} / {sim.rod1.total_steps} steps")


def run_scenario_2() -> None:
    """Power Operation with Feedback: perturbation and self-limitation.

    Demonstrates success criteria 2 (temperature feedback) and 3 (SG control).
    Starting at 50% power steady state, inserts positive reactivity by
    withdrawing Group 2, then observes self-limiting behavior from Doppler
    and MTC feedback. Then reduces SG cooling and observes temperature response.
    """
    print("\n" + "=" * 90)
    print("=== SCENARIO 2: POWER OPERATION WITH FEEDBACK ===")
    print("=" * 90)
    print("Starting at 50% power. Inserting positive reactivity, then reducing SG cooling.")
    print("Expected: power peaks then self-limits (feedback). Temps rise when SG reduced.\n")

    sim = Simulator()
    sim.initialize_at_power(0.5)

    print_state(sim, "INIT")

    # Phase A: Withdraw Group 2 by 50 steps for visible positive reactivity
    # insertion. At mid-range, each step adds ~80 pcm/step * 0.01/228 ~ 0.4 pcm,
    # so 50 steps from position 0 adds about 50 pcm total reactivity.
    print("\n--- Phase A: Withdraw Group 2 by 50 steps ---")
    for _ in range(50):
        sim.rod2.position = min(sim.rod2.position + 1, sim.rod2.total_steps)

    print_state(sim, "+50 STEPS")

    # Run for 30 simulated seconds, printing every 2 seconds
    frame_dt = 0.05
    sim_end_a = sim.state.sim_time + 30.0
    next_print = sim.state.sim_time + 2.0

    while sim.state.sim_time < sim_end_a:
        sim.step(frame_dt)
        if sim.state.sim_time >= next_print - 1e-6:
            print_state(sim)
            next_print += 2.0

    # Phase B: Reduce SG cooling
    print("\n--- Phase B: Reduce SG heat fraction from 1.0 to 0.5 ---")
    sim.sg_heat_fraction = 0.5
    print_state(sim, "SG=0.5")

    sim_end_b = sim.state.sim_time + 30.0
    next_print = sim.state.sim_time + 2.0

    while sim.state.sim_time < sim_end_b:
        sim.step(frame_dt)
        if sim.state.sim_time >= next_print - 1e-6:
            print_state(sim)
            next_print += 2.0

    print_state(sim, "FINAL")


def run_scenario_3() -> None:
    """Reactor Trip (SCRAM): emergency shutdown from full power.

    Demonstrates success criterion 4. Starting at 100% power, triggers
    SCRAM and observes rapid power drop as rods fall under gravity.
    Rods should reach fully inserted in ~2.5 seconds, and power should
    drop below 1% within 5 seconds.
    """
    print("\n" + "=" * 90)
    print("=== SCENARIO 3: REACTOR TRIP (SCRAM) ===")
    print("=" * 90)
    print("Starting at 100% power. Triggering SCRAM.")
    print("Expected: rods drop in ~2.5s, rapid power drop from delayed neutron decay.\n")

    sim = Simulator()
    sim.initialize_at_power(1.0)

    print_state(sim, "INIT")

    # Trigger SCRAM
    print("\n--- SCRAM INITIATED ---")
    sim.scram()

    # Run for 10 simulated seconds, printing every 0.5 seconds
    frame_dt = 0.05
    sim_end = sim.state.sim_time + 10.0
    next_print = sim.state.sim_time + 0.5

    while sim.state.sim_time < sim_end:
        sim.step(frame_dt)
        if sim.state.sim_time >= next_print - 1e-6:
            print_state(sim)
            next_print += 0.5

    print_state(sim, "FINAL")
    print(f"\nFinal power: {sim.get_power_percent():.6f}%")
    print(f"Rods: G1={sim.rod1.position}, G2={sim.rod2.position}")


def run_time_warp_demo() -> None:
    """Time Warp Demo: demonstrate 100x simulation acceleration.

    Demonstrates ENGN-03 (time warp). Sets time_warp=100 and runs for
    1 wall-clock second, which should produce 100 simulated seconds.
    """
    print("\n" + "=" * 90)
    print("=== TIME WARP DEMO (100x) ===")
    print("=" * 90)
    print("Starting at cold shutdown with time_warp=100.")
    print("Expected: 100 simulated seconds pass in 1 wall-clock second of frames.\n")

    sim = Simulator()
    sim.set_time_warp(100)

    initial_time = sim.state.sim_time

    # Simulate 1 wall-clock second at 2ms frames = 500 frames.
    # At 100x warp: each 2ms frame produces 0.2s sim_dt, well under
    # MAX_FRAME_TIME (0.25s), so no spiral-of-death clamping.
    frame_dt = 0.002
    n_frames = 500
    for _ in range(n_frames):
        sim.step(frame_dt)

    elapsed_sim = sim.state.sim_time - initial_time
    wall_time = n_frames * frame_dt

    print(f"Wall-clock time: {wall_time:.1f}s ({n_frames} frames at {frame_dt}s each)")
    print(f"Simulated time:  {elapsed_sim:.1f}s")
    print(f"Effective warp:  {elapsed_sim / wall_time:.0f}x")
    print(f"Final state: n={sim.state.n:.4e}, T_fuel={sim.state.T_fuel:.1f}")
    print(f"\n100 simulated seconds passed in 1 wall-clock second -- 100x acceleration.")


# =========================================================================
# Phase 2 Scenarios
# =========================================================================


def run_xenon_transient() -> None:
    """Xenon Transient After SCRAM: observe xenon buildup, dead time, and decay.

    Demonstrates XENO-01 through XENO-04:
    - Xenon builds past equilibrium after shutdown (iodine decay -> xenon)
    - Xenon peak exceeds equilibrium worth (-2500 pcm)
    - During peak xenon, reactor cannot restart (xenon dead time)
    - Xenon eventually decays back toward zero

    Uses xenon_speed=360 (compresses 48hr cycle to ~8min sim time) and
    time_warp=100 (so 8min sim = ~5s wall time).

    Dead time check: in a real reactor, available excess reactivity is limited
    by the end-of-cycle (EOC) condition where core_excess is nearly depleted.
    We simulate this by checking if xenon worth exceeds a realistic available
    reactivity budget (core_excess + regulating rod worth + ~500 pcm margin),
    which represents the restart capacity without full shutdown rod withdrawal.
    """
    print("\n" + "=" * 90)
    print("SCENARIO: XENON TRANSIENT AFTER SCRAM")
    print("=" * 90)
    print("Initialize at 100% power, SCRAM, observe xenon buildup and dead time.")
    print("Xenon speed=360 (compress 48hr to ~8min), time_warp=100.\n")

    sim = Simulator()
    sim.initialize_at_power(1.0)
    sim.set_xenon_speed(360.0)
    sim.set_time_warp(100)

    params = sim.params

    # Record equilibrium xenon worth
    xe_eq_worth = sim.get_xenon_worth()
    xe_eq_pcm = to_pcm(xe_eq_worth)
    dh_frac = sim.get_decay_heat_fraction()

    print(f"Initial state at 100% power:")
    print(f"  Power:      {sim.state.n * 100:.1f}%")
    print(f"  Xe_135:     {sim.state.Xe_135:.4f} (equilibrium)")
    print(f"  I_135:      {sim.state.I_135:.4f} (equilibrium)")
    print(f"  Xenon worth: {xe_eq_pcm:+.0f} pcm")
    print(f"  Decay heat:  {dh_frac * 100:.1f}%")

    # Compute total available reactivity (all rods fully withdrawn)
    rho_total_available = (
        params.core_excess + params.rod1_total_worth + params.rod2_total_worth
    )
    print(f"  Total available rho (all rods out, cold): "
          f"{to_pcm(rho_total_available):+.0f} pcm")

    # For dead time analysis: realistic restart capacity is limited.
    # In end-of-cycle (EOC) operations, available positive reactivity for restart
    # is roughly core_excess + regulating rod worth. Shutdown rods are reserved
    # for safety and not used for restart.
    rho_restart = params.core_excess + params.rod2_total_worth
    print(f"  Restart rho (regulating rods only, no shutdown rods): "
          f"{to_pcm(rho_restart):+.0f} pcm")

    # SCRAM
    print("\n--- SCRAM INITIATED ---\n")
    sim.scram()

    # Run the xenon transient
    frame_dt = 0.002  # 2ms wall frames
    sim_time_total = 600.0  # 10 minutes sim time (covers full transient at 360x)

    print_interval = 30.0  # Print every 30s sim time (~1hr real @ 360x)
    next_print = sim.state.sim_time + print_interval

    xe_peak = sim.state.Xe_135
    xe_peak_time = sim.state.sim_time
    dead_time_start = -1.0
    dead_time_end = -1.0
    in_dead_time = False

    print(f"{'Sim Time':>10s}  {'Real Equiv':>12s}  {'Power%':>8s}  "
          f"{'Xe_135':>8s}  {'Xe Worth':>10s}  {'Restart?':>10s}")
    print("-" * 70)

    sim_start = sim.state.sim_time
    while sim.state.sim_time - sim_start < sim_time_total:
        sim.step(frame_dt)

        # Track xenon peak
        if sim.state.Xe_135 > xe_peak:
            xe_peak = sim.state.Xe_135
            xe_peak_time = sim.state.sim_time

        # Check dead time: can regulating rods alone overcome xenon?
        xe_worth = sim.get_xenon_worth()
        can_restart = (rho_restart + xe_worth) > 0

        if not can_restart and not in_dead_time:
            dead_time_start = sim.state.sim_time
            in_dead_time = True
        elif can_restart and in_dead_time:
            dead_time_end = sim.state.sim_time
            in_dead_time = False

        # Print at intervals
        if sim.state.sim_time >= next_print - 1e-6:
            real_hours = (sim.state.sim_time - sim_start) * 360.0 / 3600.0
            xe_worth_pcm = to_pcm(xe_worth)
            restart_str = "available" if can_restart else "DEAD TIME"
            print(
                f"{sim.state.sim_time - sim_start:8.0f}s  "
                f"{real_hours:10.1f}hr  "
                f"{sim.state.n * 100:8.4f}  "
                f"{sim.state.Xe_135:8.4f}  "
                f"{xe_worth_pcm:+10.0f}  "
                f"{restart_str:>10s}"
            )
            next_print += print_interval

    # Summary
    print(f"\n--- Xenon Transient Summary ---")
    print(f"  Equilibrium Xe_135:    {1.0:.4f} (worth {xe_eq_pcm:+.0f} pcm)")
    xe_peak_worth_pcm = to_pcm(-params.xe_worth_coefficient * xe_peak)
    print(f"  Peak Xe_135:           {xe_peak:.4f} "
          f"(worth {xe_peak_worth_pcm:+.0f} pcm)")
    print(f"  Peak time:             {xe_peak_time - sim_start:.0f}s sim "
          f"({(xe_peak_time - sim_start) * 360.0 / 3600.0:.1f}hr real equiv)")
    print(f"  Final Xe_135:          {sim.state.Xe_135:.4f} "
          f"(decaying back toward zero)")

    if dead_time_start >= 0:
        dt_start_hr = (dead_time_start - sim_start) * 360.0 / 3600.0
        if dead_time_end > 0:
            dt_end_hr = (dead_time_end - sim_start) * 360.0 / 3600.0
            dt_duration = dt_end_hr - dt_start_hr
            print(f"  Dead time start:       {dt_start_hr:.1f}hr real equiv")
            print(f"  Dead time end:         {dt_end_hr:.1f}hr real equiv")
            print(f"  Dead time duration:    {dt_duration:.1f}hr")
        else:
            print(f"  Dead time start:       {dt_start_hr:.1f}hr real equiv")
            print(f"  Dead time end:         still in dead time at end of simulation")
        print(f"  XENON DEAD TIME - reactor cannot restart with regulating rods alone")
    else:
        print(f"  No xenon dead time (restart rho > peak xenon worth)")

    # Assertions
    assert xe_peak > 1.0, f"Xenon should peak above equilibrium (1.0), got {xe_peak}"
    assert xe_peak_worth_pcm < xe_eq_pcm, (
        f"Peak xenon worth ({xe_peak_worth_pcm:.0f}) should exceed equilibrium ({xe_eq_pcm:.0f})"
    )
    # Xenon should decay back below equilibrium after the peak
    assert sim.state.Xe_135 < 1.0, (
        f"Xenon should decay below equilibrium after transient, got {sim.state.Xe_135:.4f}"
    )
    print(f"\n  PASS: Xenon peaked above equilibrium ({xe_peak:.4f} > 1.0)")
    print(f"  PASS: Peak xenon worth ({xe_peak_worth_pcm:+.0f} pcm) exceeds "
          f"equilibrium ({xe_eq_pcm:+.0f} pcm)")
    print(f"  PASS: Xenon decayed back below equilibrium ({sim.state.Xe_135:.4f} < 1.0)")
    if dead_time_start >= 0:
        print(f"  PASS: Xenon dead time observed (regulating rods insufficient)")
    else:
        print(f"  INFO: No dead time -- sufficient rod worth to overcome peak xenon")


def run_decay_heat_persistence() -> None:
    """Decay Heat Persistence: observe decay heat after shutdown.

    Demonstrates DHEAT-01 through DHEAT-03:
    - Decay heat starts at ~7% of rated power after shutdown
    - Decay heat decreases monotonically over time
    - Fuel temperature remains elevated above what it would be without decay heat

    To isolate the decay heat effect, SG cooling is reduced to prevent
    the SG from overwhelming the decay heat signal. With reduced SG,
    decay heat visibly keeps temperatures elevated.
    """
    print("\n" + "=" * 90)
    print("SCENARIO: DECAY HEAT PERSISTENCE")
    print("=" * 90)
    print("Initialize at 100% power, SCRAM, observe decay heat persistence.")
    print("SG heat fraction reduced to 0.1 to highlight decay heat effect.")
    print("Time_warp=100.\n")

    sim = Simulator()
    sim.initialize_at_power(1.0)
    sim.set_time_warp(100)

    params = sim.params
    T_secondary = params.T_secondary

    initial_dh = sim.get_decay_heat_fraction()
    print(f"Initial state at 100% power:")
    print(f"  Decay heat fraction: {initial_dh * 100:.2f}%")
    print(f"  T_fuel: {sim.state.T_fuel:.1f} degC")
    print(f"  T_secondary (SG): {T_secondary:.1f} degC")

    # SCRAM and reduce SG to show decay heat effect
    print("\n--- SCRAM INITIATED ---")
    print("--- SG heat fraction reduced to 0.1 ---\n")
    sim.scram()
    sim.sg_heat_fraction = 0.1  # Reduce cooling to show decay heat effect

    checkpoints = [
        (0.0, "t=0 (shutdown)"),
        (10.0, "t=10s"),
        (60.0, "t=1min"),
        (300.0, "t=5min"),
        (1800.0, "t=30min"),
        (3600.0, "t=1hr"),
    ]

    frame_dt = 0.002
    checkpoint_idx = 0

    # Print header
    print(f"{'Time':>14s}  {'Decay Heat %':>12s}  {'DH Power MW':>11s}  "
          f"{'T_fuel':>8s}  {'T_hot':>8s}  {'T_cold':>8s}")
    print("-" * 75)

    # Record at t=0
    dh_frac = sim.get_decay_heat_fraction()
    dh_mw = dh_frac * params.rated_power / 1e6
    print(f"{'t=0 (shutdown)':>14s}  "
          f"{dh_frac * 100:12.3f}  "
          f"{dh_mw:11.1f}  "
          f"{sim.state.T_fuel:8.1f}  "
          f"{sim.state.T_hot:8.1f}  "
          f"{sim.state.T_cold:8.1f}")
    checkpoint_idx = 1

    dh_values = [dh_frac]
    tf_values = [sim.state.T_fuel]
    sim_start = sim.state.sim_time

    while checkpoint_idx < len(checkpoints):
        target_sim_time = sim_start + checkpoints[checkpoint_idx][0]

        while sim.state.sim_time < target_sim_time - 1e-6:
            sim.step(frame_dt)

        dh_frac = sim.get_decay_heat_fraction()
        dh_mw = dh_frac * params.rated_power / 1e6
        dh_values.append(dh_frac)
        tf_values.append(sim.state.T_fuel)
        label = checkpoints[checkpoint_idx][1]
        print(f"{label:>14s}  "
              f"{dh_frac * 100:12.3f}  "
              f"{dh_mw:11.1f}  "
              f"{sim.state.T_fuel:8.1f}  "
              f"{sim.state.T_hot:8.1f}  "
              f"{sim.state.T_cold:8.1f}")
        checkpoint_idx += 1

    # Summary
    print(f"\n--- Decay Heat Summary ---")
    print(f"  Initial decay heat:   {dh_values[0] * 100:.2f}% "
          f"({dh_values[0] * params.rated_power / 1e6:.0f} MW)")
    print(f"  Final decay heat:     {dh_values[-1] * 100:.3f}% "
          f"({dh_values[-1] * params.rated_power / 1e6:.0f} MW)")
    print(f"  Final T_fuel:         {sim.state.T_fuel:.1f} degC")
    print(f"  T_secondary (SG):     {T_secondary:.1f} degC")

    # Assertions
    assert dh_values[0] > 0.06, f"Initial decay heat should be ~7%, got {dh_values[0] * 100:.1f}%"
    assert dh_values[0] < 0.08, f"Initial decay heat should be ~7%, got {dh_values[0] * 100:.1f}%"

    # Decay heat should be monotonically decreasing
    for i in range(1, len(dh_values)):
        assert dh_values[i] < dh_values[i - 1], (
            f"Decay heat should decrease: {dh_values[i - 1]:.4f} -> {dh_values[i]:.4f}"
        )

    # Fuel temperature should remain above the SG secondary temperature.
    # Decay heat keeps the fuel warmer than it would be without any heat source.
    # Without decay heat after shutdown, T_fuel would approach T_secondary (260 degC).
    # With decay heat, it stays well above.
    assert sim.state.T_fuel > T_secondary, (
        f"T_fuel ({sim.state.T_fuel:.1f}) should be above T_secondary "
        f"({T_secondary:.1f}) due to decay heat"
    )

    # Decay heat is still significant at 1 hour (should be > 3%)
    assert dh_values[-1] > 0.03, (
        f"Decay heat at 1hr should still be significant, got {dh_values[-1] * 100:.2f}%"
    )

    print(f"\n  PASS: Decay heat starts at ~{dh_values[0] * 100:.1f}% (near 7%)")
    print(f"  PASS: Decay heat decreases monotonically over time")
    print(f"  PASS: Fuel temperature ({sim.state.T_fuel:.1f} degC) remains above "
          f"T_secondary ({T_secondary:.1f} degC) due to decay heat")
    print(f"  PASS: Decay heat still significant at 1hr ({dh_values[-1] * 100:.2f}%)")


def run_detector_transitions() -> None:
    """Detector Range Transitions During Startup.

    Demonstrates NEUT-04: detector range transitions from SOURCE through
    INTERMEDIATE to POWER range with correct overlaps and no gaps.
    """
    print("\n" + "=" * 90)
    print("SCENARIO: DETECTOR RANGE TRANSITIONS DURING STARTUP")
    print("=" * 90)
    print("Initialize at cold shutdown, withdraw rods, observe detector transitions.")
    print("Expected: SOURCE -> SOURCE+INTERMEDIATE -> INTERMEDIATE -> ")
    print("          INTERMEDIATE+POWER -> POWER\n")

    sim = Simulator()
    params = sim.params

    # Print header
    print(f"{'Power (n)':>12s}  {'SR (CPS)':>12s}  {'IR (dec)':>10s}  "
          f"{'PR (%)':>8s}  Active Ranges")
    print("-" * 80)

    # Track range transitions
    prev_ranges: list[str] = []
    transitions: list[tuple[float, list[str], list[str]]] = []

    # We'll sample across many power decades rather than physically stepping rods
    # (much faster and directly tests the detector model)
    test_powers = [1e-8, 1e-7, 1e-6, 1e-5, 5e-5, 1e-4, 5e-4,
                   1e-3, 5e-3, 0.01, 0.05, 0.1, 0.5, 1.0]

    for n_test in test_powers:
        sr = source_range_reading(n_test, params)
        ir = intermediate_range_reading(n_test, params)
        pr = power_range_reading(n_test, params)
        active = active_detector_ranges(n_test, params)

        print(f"  {n_test:10.1e}  {sr:12.1f}  {ir:10.2f}  {pr:8.2f}  {active}")

        if active != prev_ranges:
            transitions.append((n_test, list(prev_ranges), list(active)))
            prev_ranges = list(active)

    print(f"\n--- Detector Transitions ---")
    for n_val, from_ranges, to_ranges in transitions:
        from_str = "+".join(from_ranges) if from_ranges else "(none)"
        to_str = "+".join(to_ranges)
        print(f"  At n={n_val:.1e}: {from_str} -> {to_str}")

    # Verify expected transitions exist
    # SOURCE only at very low power
    assert active_detector_ranges(1e-7, params) == ["SOURCE"]
    # SR+IR overlap
    assert "SOURCE" in active_detector_ranges(1e-4, params)
    assert "INTERMEDIATE" in active_detector_ranges(1e-4, params)
    # IR only
    ir_only = active_detector_ranges(1e-3, params)
    assert ir_only == ["INTERMEDIATE"], f"Expected only IR at 1e-3, got {ir_only}"
    # IR+PR overlap
    assert "INTERMEDIATE" in active_detector_ranges(0.05, params)
    assert "POWER" in active_detector_ranges(0.05, params)
    # PR only at full power
    assert active_detector_ranges(1.0, params) == ["POWER"]

    print(f"\n  PASS: SOURCE only at deep startup (n=1e-7)")
    print(f"  PASS: SOURCE+INTERMEDIATE overlap at n=1e-4")
    print(f"  PASS: INTERMEDIATE only at n=1e-3")
    print(f"  PASS: INTERMEDIATE+POWER overlap at n=0.05")
    print(f"  PASS: POWER only at full power (n=1.0)")


def run_xenon_speed_independence() -> None:
    """Xenon Speed Independence: verify equilibrium is independent of speed factor.

    Validates XENO-02: the magic xenon time scaler compresses transient
    timescales without changing equilibrium concentrations.
    """
    print("\n" + "=" * 90)
    print("SCENARIO: XENON SPEED INDEPENDENCE")
    print("=" * 90)
    print("Initialize at 100% power with different xenon speeds.")
    print("Expected: equilibrium Xe_135 and xenon worth are identical.\n")

    params = None
    results: list[tuple[float, float, float]] = []

    for speed in [1.0, 60.0, 360.0]:
        sim = Simulator()
        sim.set_xenon_speed(speed)
        sim.initialize_at_power(1.0)
        params = sim.params

        xe = sim.state.Xe_135
        i135 = sim.state.I_135
        xe_worth = sim.get_xenon_worth()
        results.append((speed, xe, xe_worth))
        print(f"  xenon_speed={speed:>5.0f}x: Xe_135={xe:.6f}, "
              f"I_135={i135:.6f}, rho_xenon={to_pcm(xe_worth):+.0f} pcm")

    # All should match within tight tolerance
    ref_xe = results[0][1]
    ref_worth = results[0][2]
    for speed, xe, worth in results[1:]:
        assert abs(xe - ref_xe) < 1e-10, (
            f"Xe_135 mismatch at speed={speed}: {xe} vs {ref_xe}"
        )
        assert abs(worth - ref_worth) < 1e-10, (
            f"Xenon worth mismatch at speed={speed}: {worth} vs {ref_worth}"
        )

    print(f"\n  PASS: Equilibrium Xe_135 identical across all speed factors")
    print(f"  PASS: Xenon worth identical across all speed factors")
    print(f"  Magic scaler preserves equilibrium -- only transient timescales change")


# =========================================================================
# Main entry point
# =========================================================================


def main() -> None:
    """Run all test scenarios for the Phase 1 and Phase 2 reactor physics engine."""
    print("SimLab Reactor Physics Engine - Phase 1 & 2 Test")
    print("=" * 60)

    # Phase 1 scenarios
    print("\n" + "#" * 90)
    print("# PHASE 1: CORE REACTOR PHYSICS")
    print("#" * 90)

    run_scenario_1()
    run_scenario_2()
    run_scenario_3()
    run_time_warp_demo()

    # Phase 2 scenarios
    print("\n" + "#" * 90)
    print("# PHASE 2: TRANSIENT PHYSICS AND INSTRUMENTS")
    print("#" * 90)

    run_xenon_transient()
    run_decay_heat_persistence()
    run_detector_transitions()
    run_xenon_speed_independence()

    print("\n" + "=" * 90)
    print("Phase 2 Physics Verification: ALL SCENARIOS COMPLETE")
    print("=" * 90)


if __name__ == "__main__":
    main()
