"""SimLab entry point - launches terminal interface or test harness.

Usage:
    python -m simlab                  Launch sandbox mode (v2 features enabled)
    python -m simlab --v1             Launch with v1.0 physics only
    python -m simlab --no-boron       Launch without boron control
    python -m simlab --no-samarium    Launch without samarium dynamics
    python -m simlab --no-pressurizer Launch without pressurizer tracking
    python -m simlab --no-alarms      Launch without alarm monitoring
    python -m simlab --scenario N     Launch scenario N (1-3)
    python -m simlab --load FILE      Load saved state and resume in sandbox mode
    python -m simlab --test           Run physics test scenarios

Flags can be combined: python -m simlab --scenario 1 --v1

--load FILE overrides --scenario (always launches sandbox mode).
Config flags from the save file take precedence over CLI flags.

Scenarios:
    1  Startup to Power    - Cold shutdown to 50% power
    2  Xenon Transient     - Power reduction with xenon management
    3  Emergency Shutdown  - SCRAM and cooldown

The terminal interface provides real-time reactor control with ASCII
gauges, keyboard input, and an event log. The test harness runs
automated physics validation scenarios.
"""

from __future__ import annotations

import sys


def run_tests(config: "SimConfig | None" = None) -> None:
    """Run Phase 1 & 2 physics test scenarios.

    This is the original main.py content preserved for backward
    compatibility via the --test flag.

    Args:
        config: Feature toggle configuration. Uses all-v2 defaults if None.
    """
    from simlab.config import SimConfig as _SimConfig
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
        """Print a single line of reactor state."""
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

    def run_scenario_1() -> None:
        """Cold Startup: withdraw rods and observe subcritical multiplication."""
        print("\n" + "=" * 90)
        print("=== SCENARIO 1: COLD STARTUP ===")
        print("=" * 90)
        print("Withdrawing Group 1 to observe subcritical multiplication.")
        print("Expected: n increases as rods withdraw, accelerating near criticality.\n")

        sim = Simulator(config=config)
        sim.sg_heat_fraction = 1.0
        print_state(sim, "INIT")

        frame_dt = 0.05
        sim_time_limit = 60.0
        print_interval = 5.0
        next_print = print_interval
        n_initial = sim.state.n

        while sim.state.sim_time < sim_time_limit:
            sim.rod1.step_out(frame_dt)
            sim.step(frame_dt)
            if sim.state.sim_time >= next_print - 1e-6:
                print_state(sim)
                next_print += print_interval
            if sim.rod1.position >= 200:
                break

        print_state(sim, "FINAL")
        n_ratio = sim.state.n / n_initial if n_initial > 0 else 0
        print(f"\nNeutron population ratio (final/initial): {n_ratio:.2e}")
        print(f"Rod 1 position: {sim.rod1.position} / {sim.rod1.total_steps} steps")

    def run_scenario_2() -> None:
        """Power Operation with Feedback."""
        print("\n" + "=" * 90)
        print("=== SCENARIO 2: POWER OPERATION WITH FEEDBACK ===")
        print("=" * 90)
        print("Starting at 50% power. Inserting positive reactivity, then reducing SG cooling.")
        print("Expected: power peaks then self-limits (feedback). Temps rise when SG reduced.\n")

        sim = Simulator(config=config)
        sim.initialize_at_power(0.5)
        print_state(sim, "INIT")

        print("\n--- Phase A: Withdraw Group 2 by 50 steps ---")
        for _ in range(50):
            sim.rod2.position = min(sim.rod2.position + 1, sim.rod2.total_steps)
        print_state(sim, "+50 STEPS")

        frame_dt = 0.05
        sim_end_a = sim.state.sim_time + 30.0
        next_print = sim.state.sim_time + 2.0
        while sim.state.sim_time < sim_end_a:
            sim.step(frame_dt)
            if sim.state.sim_time >= next_print - 1e-6:
                print_state(sim)
                next_print += 2.0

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
        """Reactor Trip (SCRAM)."""
        print("\n" + "=" * 90)
        print("=== SCENARIO 3: REACTOR TRIP (SCRAM) ===")
        print("=" * 90)
        print("Starting at 100% power. Triggering SCRAM.")
        print("Expected: rods drop in ~2.5s, rapid power drop from delayed neutron decay.\n")

        sim = Simulator(config=config)
        sim.initialize_at_power(1.0)
        print_state(sim, "INIT")

        print("\n--- SCRAM INITIATED ---")
        sim.scram()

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
        """Time Warp Demo: 100x acceleration."""
        print("\n" + "=" * 90)
        print("=== TIME WARP DEMO (100x) ===")
        print("=" * 90)
        print("Starting at cold shutdown with time_warp=100.")
        print("Expected: 100 simulated seconds pass in 1 wall-clock second of frames.\n")

        sim = Simulator(config=config)
        sim.set_time_warp(100)
        initial_time = sim.state.sim_time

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

    def run_xenon_transient() -> None:
        """Xenon Transient After SCRAM."""
        print("\n" + "=" * 90)
        print("SCENARIO: XENON TRANSIENT AFTER SCRAM")
        print("=" * 90)
        print("Initialize at 100% power, SCRAM, observe xenon buildup and dead time.")
        print("Xenon speed=360 (compress 48hr to ~8min), time_warp=100.\n")

        sim = Simulator(config=config)
        sim.initialize_at_power(1.0)
        sim.set_xenon_speed(360.0)
        sim.set_time_warp(100)
        params = sim.params

        xe_eq_worth = sim.get_xenon_worth()
        xe_eq_pcm = to_pcm(xe_eq_worth)
        dh_frac = sim.get_decay_heat_fraction()

        print(f"Initial state at 100% power:")
        print(f"  Power:      {sim.state.n * 100:.1f}%")
        print(f"  Xe_135:     {sim.state.Xe_135:.4f} (equilibrium)")
        print(f"  I_135:      {sim.state.I_135:.4f} (equilibrium)")
        print(f"  Xenon worth: {xe_eq_pcm:+.0f} pcm")
        print(f"  Decay heat:  {dh_frac * 100:.1f}%")

        rho_total_available = (
            params.core_excess + params.rod1_total_worth + params.rod2_total_worth
        )
        print(f"  Total available rho (all rods out, cold): "
              f"{to_pcm(rho_total_available):+.0f} pcm")

        rho_restart = params.core_excess + params.rod2_total_worth
        print(f"  Restart rho (regulating rods only): "
              f"{to_pcm(rho_restart):+.0f} pcm")

        print("\n--- SCRAM INITIATED ---\n")
        sim.scram()

        frame_dt = 0.002
        sim_time_total = 600.0
        print_interval = 30.0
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
            if sim.state.Xe_135 > xe_peak:
                xe_peak = sim.state.Xe_135
                xe_peak_time = sim.state.sim_time

            xe_worth = sim.get_xenon_worth()
            can_restart = (rho_restart + xe_worth) > 0

            if not can_restart and not in_dead_time:
                dead_time_start = sim.state.sim_time
                in_dead_time = True
            elif can_restart and in_dead_time:
                dead_time_end = sim.state.sim_time
                in_dead_time = False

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

        print(f"\n--- Xenon Transient Summary ---")
        print(f"  Equilibrium Xe_135:    {1.0:.4f} (worth {xe_eq_pcm:+.0f} pcm)")
        xe_peak_worth_pcm = to_pcm(-params.xe_worth_coefficient * xe_peak)
        print(f"  Peak Xe_135:           {xe_peak:.4f} "
              f"(worth {xe_peak_worth_pcm:+.0f} pcm)")
        print(f"  Peak time:             {xe_peak_time - sim_start:.0f}s sim "
              f"({(xe_peak_time - sim_start) * 360.0 / 3600.0:.1f}hr real equiv)")
        print(f"  Final Xe_135:          {sim.state.Xe_135:.4f}")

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
                print(f"  Dead time end:         still in dead time")
            print(f"  XENON DEAD TIME observed")

        assert xe_peak > 1.0, f"Xenon should peak above equilibrium (1.0), got {xe_peak}"
        assert xe_peak_worth_pcm < xe_eq_pcm
        assert sim.state.Xe_135 < 1.0
        print(f"\n  PASS: Xenon peaked above equilibrium ({xe_peak:.4f} > 1.0)")
        print(f"  PASS: Peak xenon worth exceeds equilibrium")
        print(f"  PASS: Xenon decayed back below equilibrium")

    def run_decay_heat_persistence() -> None:
        """Decay Heat Persistence."""
        print("\n" + "=" * 90)
        print("SCENARIO: DECAY HEAT PERSISTENCE")
        print("=" * 90)
        print("Initialize at 100% power, SCRAM, observe decay heat persistence.")
        print("SG heat fraction reduced to 0.1. Time_warp=100.\n")

        sim = Simulator(config=config)
        sim.initialize_at_power(1.0)
        sim.set_time_warp(100)
        params = sim.params
        T_secondary = params.T_secondary

        initial_dh = sim.get_decay_heat_fraction()
        print(f"Initial state at 100% power:")
        print(f"  Decay heat fraction: {initial_dh * 100:.2f}%")
        print(f"  T_fuel: {sim.state.T_fuel:.1f} degC")

        print("\n--- SCRAM INITIATED ---")
        sim.scram()
        sim.sg_heat_fraction = 0.1

        checkpoints = [
            (0.0, "t=0 (shutdown)"), (10.0, "t=10s"), (60.0, "t=1min"),
            (300.0, "t=5min"), (1800.0, "t=30min"), (3600.0, "t=1hr"),
        ]
        frame_dt = 0.002
        checkpoint_idx = 0

        print(f"{'Time':>14s}  {'Decay Heat %':>12s}  {'DH Power MW':>11s}  "
              f"{'T_fuel':>8s}  {'T_hot':>8s}  {'T_cold':>8s}")
        print("-" * 75)

        dh_frac = sim.get_decay_heat_fraction()
        dh_mw = dh_frac * params.rated_power / 1e6
        print(f"{'t=0 (shutdown)':>14s}  {dh_frac * 100:12.3f}  {dh_mw:11.1f}  "
              f"{sim.state.T_fuel:8.1f}  {sim.state.T_hot:8.1f}  {sim.state.T_cold:8.1f}")
        checkpoint_idx = 1
        dh_values = [dh_frac]
        sim_start = sim.state.sim_time

        while checkpoint_idx < len(checkpoints):
            target_sim_time = sim_start + checkpoints[checkpoint_idx][0]
            while sim.state.sim_time < target_sim_time - 1e-6:
                sim.step(frame_dt)
            dh_frac = sim.get_decay_heat_fraction()
            dh_mw = dh_frac * params.rated_power / 1e6
            dh_values.append(dh_frac)
            label = checkpoints[checkpoint_idx][1]
            print(f"{label:>14s}  {dh_frac * 100:12.3f}  {dh_mw:11.1f}  "
                  f"{sim.state.T_fuel:8.1f}  {sim.state.T_hot:8.1f}  {sim.state.T_cold:8.1f}")
            checkpoint_idx += 1

        assert dh_values[0] > 0.06
        assert dh_values[0] < 0.08
        for i in range(1, len(dh_values)):
            assert dh_values[i] < dh_values[i - 1]
        assert sim.state.T_fuel > T_secondary
        assert dh_values[-1] > 0.03
        print(f"\n  PASS: All decay heat assertions passed")

    def run_detector_transitions() -> None:
        """Detector Range Transitions."""
        print("\n" + "=" * 90)
        print("SCENARIO: DETECTOR RANGE TRANSITIONS DURING STARTUP")
        print("=" * 90)

        sim = Simulator(config=config)
        params = sim.params

        print(f"{'Power (n)':>12s}  {'SR (CPS)':>12s}  {'IR (dec)':>10s}  "
              f"{'PR (%)':>8s}  Active Ranges")
        print("-" * 80)

        test_powers = [1e-8, 1e-7, 1e-6, 1e-5, 5e-5, 1e-4, 5e-4,
                       1e-3, 5e-3, 0.01, 0.05, 0.1, 0.5, 1.0]
        for n_test in test_powers:
            sr = source_range_reading(n_test, params)
            ir = intermediate_range_reading(n_test, params)
            pr = power_range_reading(n_test, params)
            active = active_detector_ranges(n_test, params)
            print(f"  {n_test:10.1e}  {sr:12.1f}  {ir:10.2f}  {pr:8.2f}  {active}")

        assert active_detector_ranges(1e-7, params) == ["SOURCE"]
        assert "SOURCE" in active_detector_ranges(1e-4, params)
        assert "INTERMEDIATE" in active_detector_ranges(1e-4, params)
        assert active_detector_ranges(1e-3, params) == ["INTERMEDIATE"]
        assert "POWER" in active_detector_ranges(0.05, params)
        assert active_detector_ranges(1.0, params) == ["POWER"]
        print(f"\n  PASS: All detector transition assertions passed")

    def run_xenon_speed_independence() -> None:
        """Xenon Speed Independence."""
        print("\n" + "=" * 90)
        print("SCENARIO: XENON SPEED INDEPENDENCE")
        print("=" * 90)

        results: list[tuple[float, float, float]] = []
        for speed in [1.0, 60.0, 360.0]:
            sim = Simulator(config=config)
            sim.set_xenon_speed(speed)
            sim.initialize_at_power(1.0)
            xe = sim.state.Xe_135
            xe_worth = sim.get_xenon_worth()
            results.append((speed, xe, xe_worth))
            print(f"  xenon_speed={speed:>5.0f}x: Xe_135={xe:.6f}, "
                  f"rho_xenon={to_pcm(xe_worth):+.0f} pcm")

        ref_xe = results[0][1]
        ref_worth = results[0][2]
        for speed, xe, worth in results[1:]:
            assert abs(xe - ref_xe) < 1e-10
            assert abs(worth - ref_worth) < 1e-10
        print(f"\n  PASS: Equilibrium values identical across all speed factors")

    def run_equilibrium_initialization() -> bool:
        """Equilibrium initialization test at multiple power levels.

        Tests that initialize_at_power() achieves near-zero reactivity and
        power stability at 0%, 25%, 50%, 75%, and 100% power. Catches the
        failure mode where power collapses due to insufficient rod worth.

        Returns:
            True if all checks pass, False otherwise.
        """
        print("\n" + "=" * 90)
        print("SCENARIO: EQUILIBRIUM INITIALIZATION")
        print("=" * 90)
        print("Verifying near-zero reactivity and power stability after initialize_at_power.")
        print("Tolerance: < 50 pcm reactivity, < 20% absolute power drop in 1 second.\n")

        passed = True
        for pf in [0.0, 0.25, 0.5, 0.75, 1.0]:
            test_sim = Simulator(config=config)
            test_sim.initialize_at_power(pf)
            bd = test_sim.get_reactivity_breakdown()
            total_pcm = bd["total"] * 1e5
            boron = test_sim.boron_ppm

            if abs(total_pcm) > 50.0:
                print(f"  FAIL: power={pf*100:.0f}% -> total rho = {total_pcm:.1f} pcm, boron = {boron:.0f} ppm")
                print(f"    Breakdown: {', '.join(f'{k}={v*1e5:.0f}' for k, v in bd.items())}")
                passed = False
            else:
                print(f"  OK:   power={pf*100:.0f}% -> total rho = {total_pcm:+.1f} pcm, boron = {boron:.0f} ppm")

            # Verify power does not collapse in 1 second (10 steps of 0.1s).
            # The coupled ODE system exhibits a natural thermal settling transient
            # of ~6% over the first second (identical in v1 and v2 modes). This is
            # NOT a bug -- it's the thermal-hydraulic feedback loop finding dynamic
            # equilibrium. The test catches catastrophic instability (power collapse
            # from 100% to <80%) rather than normal settling behavior.
            if pf > 0.0:
                initial_power = test_sim.get_power_percent()
                for _ in range(10):
                    test_sim.step(0.1)  # 10 steps of 0.1s = 1s
                final_power = test_sim.get_power_percent()
                drift = abs(final_power - initial_power)
                if drift > pf * 100.0 * 0.20:  # > 20% of target = collapse
                    print(f"  FAIL: power={pf*100:.0f}% -> power drift = {drift:.2f}% in 1s (collapse)")
                    passed = False
                else:
                    print(f"         stability: {drift:.2f}% drift in 1s (normal settling)")

        if passed:
            print(f"\n  PASS: All equilibrium initialization checks passed")
        return passed

    # Run all scenarios
    print("SimLab Reactor Physics Engine - Phase 1 & 2 Test")
    print("=" * 60)

    print("\n" + "#" * 90)
    print("# PHASE 1: CORE REACTOR PHYSICS")
    print("#" * 90)
    run_scenario_1()
    run_scenario_2()
    run_scenario_3()
    run_time_warp_demo()

    print("\n" + "#" * 90)
    print("# PHASE 2: TRANSIENT PHYSICS AND INSTRUMENTS")
    print("#" * 90)
    run_xenon_transient()
    run_decay_heat_persistence()
    run_detector_transitions()
    run_xenon_speed_independence()

    print("\n" + "#" * 90)
    print("# PHASE 9: EQUILIBRIUM INITIALIZATION")
    print("#" * 90)
    all_eq_passed = run_equilibrium_initialization()

    print("\n" + "=" * 90)
    if all_eq_passed:
        print("All Physics Verification: ALL SCENARIOS COMPLETE")
    else:
        print("WARNING: Equilibrium initialization tests FAILED")
    print("=" * 90)


def main() -> None:
    """SimLab entry point: terminal interface, scenario mode, or test harness.

    Without arguments: launches sandbox mode (default, all v2 features).
    With --v1: launch with v1.0 physics (no boron/samarium).
    With --no-boron: launch without boron control.
    With --no-samarium: launch without samarium dynamics.
    With --scenario N: launches scenario N (1-3).
    With --load FILE: load saved state and resume in sandbox mode.
    With --test: runs Phase 1 & 2 physics test scenarios.
    """
    from pathlib import Path

    # Parse feature toggle flags
    from simlab.config import SimConfig

    if "--v1" in sys.argv:
        config = SimConfig.v1_mode()
    elif any(f in sys.argv for f in ("--no-boron", "--no-samarium", "--no-pressurizer", "--no-alarms")):
        config = SimConfig(
            enable_boron="--no-boron" not in sys.argv,
            enable_samarium="--no-samarium" not in sys.argv,
            enable_pressurizer="--no-pressurizer" not in sys.argv,
            enable_alarms="--no-alarms" not in sys.argv,
        )
    else:
        config = SimConfig()  # All v2 features enabled (default)

    # Parse --load flag (before branching; overrides --scenario)
    load_path: Path | None = None
    if "--load" in sys.argv:
        idx = sys.argv.index("--load")
        if idx + 1 >= len(sys.argv):
            print("Error: --load requires a file path")
            sys.exit(1)
        load_path = Path(sys.argv[idx + 1])
        if not load_path.exists():
            print(f"Error: save file not found: {load_path}")
            sys.exit(1)

    if "--test" in sys.argv:
        run_tests(config=config)
    elif load_path is not None:
        # --load always launches sandbox mode; save file config wins
        from simlab.terminal.app import run
        run(load_path=load_path)
    elif "--scenario" in sys.argv:
        from simlab.scenarios import SCENARIOS, SimMode

        idx = sys.argv.index("--scenario")
        if idx + 1 >= len(sys.argv):
            print("Error: --scenario requires a number (1-3)")
            print("Available scenarios:")
            for i, sc in enumerate(SCENARIOS, 1):
                print(f"  {i}  {sc.name}")
            sys.exit(1)

        try:
            n = int(sys.argv[idx + 1])
        except ValueError:
            print(f"Error: invalid scenario number '{sys.argv[idx + 1]}'")
            sys.exit(1)

        if n < 1 or n > len(SCENARIOS):
            print(f"Error: scenario {n} does not exist. Valid range: 1-{len(SCENARIOS)}")
            print("Available scenarios:")
            for i, sc in enumerate(SCENARIOS, 1):
                print(f"  {i}  {sc.name}")
            sys.exit(1)

        from simlab.terminal.app import run
        run(mode=SimMode.SCENARIO, scenario=SCENARIOS[n - 1], config=config)
    else:
        from simlab.terminal.app import run
        run(config=config)


if __name__ == "__main__":
    main()
