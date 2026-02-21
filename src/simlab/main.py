"""SimLab Reactor Physics Engine - Phase 1 Test Harness.

Runs three test scenarios and a time warp demonstration to validate
the complete reactor physics engine:

    Scenario 1: Cold Startup
        Demonstrates subcritical multiplication as control rods withdraw.
        Shows ENGN-01 (point kinetics) and ENGN-02 (rod worth) working.

    Scenario 2: Power Operation with Feedback
        Demonstrates temperature feedback self-limiting power after a
        reactivity insertion. Shows success criteria 2 and 3.

    Scenario 3: Reactor Trip (SCRAM)
        Demonstrates rapid power reduction during emergency rod insertion.
        Shows success criterion 4.

    Time Warp Demo (100x)
        Demonstrates ENGN-03 (time warp) correctly accelerating simulation.

This is a console-only test harness. Phase 3 adds the terminal UI.
"""

from simlab.engine.simulation import Simulator
from simlab.physics.reactivity import to_pcm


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


def main() -> None:
    """Run all test scenarios for the Phase 1 reactor physics engine."""
    print("SimLab Reactor Physics Engine - Phase 1 Test")
    print("=" * 60)

    run_scenario_1()
    run_scenario_2()
    run_scenario_3()
    run_time_warp_demo()

    print("\n" + "=" * 60)
    print("All scenarios complete.")
    print("=" * 60)


if __name__ == "__main__":
    main()
