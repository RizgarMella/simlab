"""Thermal-hydraulic derivatives for the reactor core and coolant loop.

Implements a 3-node lumped parameter model tracking:
    - T_fuel: lumped fuel temperature (degC)
    - T_hot:  hot leg coolant temperature at core exit (degC)
    - T_cold: cold leg coolant temperature at SG exit / core inlet (degC)

Energy balance equations:

    Fuel node:
        dTf/dt = (Q_fission - Q_fc) / C_fuel
        where Q_fission = n * P_rated
              Q_fc = h_fc * (T_fuel - T_ave)
              T_ave = (T_hot + T_cold) / 2

    Hot leg node (core exit):
        dTh/dt = [W * cp * (T_cold - T_hot) + Q_fc] / (C_coolant / 2)

    Cold leg node (SG exit / core inlet):
        dTc/dt = [W * cp * (T_hot - T_cold) - Q_sg] / (C_coolant / 2)

The hot leg equation represents coolant entering the core at T_cold,
picking up heat Q_fc from the fuel, and exiting at T_hot. The flow
transport term W*cp*(T_cold - T_hot) captures the mass flow effect.

The cold leg equation represents coolant entering the SG at T_hot,
losing heat Q_sg to the secondary side, and exiting at T_cold.

Temperature feedback (Doppler and moderator temperature coefficients)
is NOT computed here. The reactivity module (Plan 02) uses temperatures
from the reactor state to compute feedback reactivity. This thermal
module only computes temperature changes given the current power level.

The coolant_heat_capacity / 2 split represents half the primary loop
volume in each node -- a standard simplification for lumped 2-node
coolant models.

Coolant flow is constant (THML-05) via params.coolant_flow -- no pump
model is needed for Phase 1.
"""

from simlab.models.parameters import ReactorParams
from simlab.physics.steam_generator import sg_heat_removal


def thermal_derivatives(
    n: float,
    T_fuel: float,
    T_hot: float,
    T_cold: float,
    sg_removal: float,
    params: ReactorParams,
) -> tuple[float, float, float]:
    """Compute thermal-hydraulic derivatives for fuel and coolant temperatures.

    The caller is responsible for computing sg_removal before calling this
    function:
        sg_removal = sg_heat_removal(T_hot, params.T_secondary,
                                      params.UA_sg, params.sg_heat_fraction)

    Args:
        n: Neutron population (normalized, fraction of rated power).
        T_fuel: Current fuel temperature (degC).
        T_hot: Current hot leg coolant temperature (degC).
        T_cold: Current cold leg coolant temperature (degC).
        sg_removal: Steam generator heat removal rate (W), pre-computed.
        params: ReactorParams with thermal constants.

    Returns:
        Tuple of (dTf_dt, dTh_dt, dTc_dt) in degC/s.
    """
    # Average coolant temperature in the core
    T_ave = (T_hot + T_cold) / 2.0

    # Fission power (W)
    Q_fission = n * params.rated_power

    # Fuel-to-coolant heat transfer (W)
    Q_fc = params.h_fc * (T_fuel - T_ave)

    # Flow transport term (W)
    flow_transport = params.coolant_flow * params.cp_coolant

    # Half the coolant loop heat capacity for each node (J/degC)
    C_half = params.coolant_heat_capacity / 2.0

    # Fuel node: heated by fission, cooled by transfer to coolant
    dTf_dt = (Q_fission - Q_fc) / params.fuel_heat_capacity

    # Hot leg: coolant enters core at T_cold, picks up heat from fuel
    dTh_dt = (flow_transport * (T_cold - T_hot) + Q_fc) / C_half

    # Cold leg: coolant enters SG at T_hot, loses heat to secondary
    dTc_dt = (flow_transport * (T_hot - T_cold) - sg_removal) / C_half

    return dTf_dt, dTh_dt, dTc_dt


if __name__ == "__main__":
    from simlab.models.reactor_state import ReactorState

    params = ReactorParams()

    print("Thermal-Hydraulic Derivatives Verification")
    print("=" * 60)

    # --- Test 1: Zero power, all temps at reference ---
    print("\n1. Zero power, all temps at reference (290 degC):")
    sg_q = sg_heat_removal(290.0, params.T_secondary, params.UA_sg, params.sg_heat_fraction)
    dTf, dTh, dTc = thermal_derivatives(0.0, 290.0, 290.0, 290.0, sg_q, params)
    print(f"   SG removal = {sg_q:.3e} W")
    print(f"   dTf/dt = {dTf:.3e} degC/s")
    print(f"   dTh/dt = {dTh:.3e} degC/s")
    print(f"   dTc/dt = {dTc:.3e} degC/s")
    # At zero power with T_hot > T_secondary, SG still removes heat so
    # cold leg will cool. But with no fission, fuel and hot leg also cool.
    # At exactly T=T_ref with no power, dTf/dt = -h_fc*(290-290)/C = 0
    # dTh/dt = (W*cp*(290-290) + h_fc*(290-290))/C_half = 0
    # dTc/dt = (W*cp*(290-290) - SG)/C_half = -SG/C_half (SG is active since 290>260)
    assert abs(dTf) < 1e-6, f"Expected dTf ~0 at zero power, uniform temp: {dTf}"
    assert abs(dTh) < 1e-6, f"Expected dTh ~0 at zero power, uniform temp: {dTh}"
    # dTc should be negative (SG cooling the cold leg)
    assert dTc < 0, f"Expected dTc < 0 from SG cooling: {dTc}"
    print("   PASS: Fuel and hot leg stable; cold leg cooling from SG")

    # --- Test 2: Full power at equilibrium temperatures ---
    print("\n2. Full power (n=1.0) at steady-state temperatures:")
    state = ReactorState.steady_state(1.0, params)
    sg_q_eq = sg_heat_removal(
        state.T_hot, params.T_secondary, params.UA_sg, params.sg_heat_fraction
    )
    dTf_eq, dTh_eq, dTc_eq = thermal_derivatives(
        state.n, state.T_fuel, state.T_hot, state.T_cold, sg_q_eq, params
    )
    print(f"   Equilibrium temps: T_fuel={state.T_fuel:.1f}, T_hot={state.T_hot:.1f}, T_cold={state.T_cold:.1f}")
    print(f"   SG removal = {sg_q_eq:.3e} W")
    print(f"   Fission power = {state.n * params.rated_power:.3e} W")
    print(f"   dTf/dt = {dTf_eq:.6e} degC/s")
    print(f"   dTh/dt = {dTh_eq:.6e} degC/s")
    print(f"   dTc/dt = {dTc_eq:.6e} degC/s")

    # At true equilibrium, all derivatives should be near zero.
    # The steady_state() method computes equilibrium analytically so the
    # derivatives should cancel within floating point precision.
    assert abs(dTf_eq) < 1e-3, f"dTf/dt at equilibrium too large: {dTf_eq}"
    assert abs(dTh_eq) < 1e-3, f"dTh/dt at equilibrium too large: {dTh_eq}"
    assert abs(dTc_eq) < 1e-3, f"dTc/dt at equilibrium too large: {dTc_eq}"
    print("   PASS: All derivatives near zero at equilibrium")

    # --- Test 3: High fuel temperature => fuel cools ---
    print("\n3. High fuel temperature (T_fuel + 100 above equilibrium):")
    T_fuel_high = state.T_fuel + 100.0
    dTf_hi, _, _ = thermal_derivatives(
        state.n, T_fuel_high, state.T_hot, state.T_cold, sg_q_eq, params
    )
    print(f"   T_fuel = {T_fuel_high:.1f} (equilibrium={state.T_fuel:.1f})")
    print(f"   dTf/dt = {dTf_hi:.3e} degC/s")
    assert dTf_hi < dTf_eq, f"Expected dTf/dt to decrease with higher T_fuel"
    assert dTf_hi < 0, f"Expected dTf/dt < 0 for above-equilibrium fuel temp: {dTf_hi}"
    print("   PASS: Fuel cools toward equilibrium")

    # --- Test 4: SG heat removal proportional to T_hot - T_secondary ---
    print("\n4. SG heat removal proportionality:")
    for delta_T in [10, 20, 40, 80]:
        T_hot_test = params.T_secondary + delta_T
        q = sg_heat_removal(T_hot_test, params.T_secondary, params.UA_sg, 1.0)
        expected = params.UA_sg * delta_T
        print(f"   dT={delta_T}: Q_sg={q:.3e} W (expected={expected:.3e})")
        assert abs(q - expected) < 1.0, f"SG heat removal mismatch at dT={delta_T}"
    print("   PASS: SG removal proportional to temperature difference")

    # --- Test 5: Zero heat_fraction => zero SG removal ---
    print("\n5. Zero heat_fraction:")
    q_zero = sg_heat_removal(300.0, params.T_secondary, params.UA_sg, 0.0)
    print(f"   Q_sg = {q_zero:.3e} W (heat_fraction=0.0)")
    assert q_zero == 0.0, f"Expected zero SG removal with heat_fraction=0: {q_zero}"
    print("   PASS: No SG cooling when heat_fraction = 0")

    # --- Test 6: No reverse heat flow ---
    print("\n6. No reverse heat flow (T_hot <= T_secondary):")
    q_rev = sg_heat_removal(250.0, params.T_secondary, params.UA_sg, 1.0)
    print(f"   Q_sg = {q_rev:.3e} W (T_hot=250 < T_secondary=260)")
    assert q_rev == 0.0, f"Expected zero SG removal when T_hot < T_secondary: {q_rev}"
    print("   PASS: No reverse heat flow")

    # --- Test 7: Hot leg hotter than cold leg ---
    print("\n7. Hot leg vs cold leg at power:")
    print(f"   T_hot = {state.T_hot:.1f} degC")
    print(f"   T_cold = {state.T_cold:.1f} degC")
    assert state.T_hot > state.T_cold, (
        f"Expected T_hot > T_cold at power: T_hot={state.T_hot}, T_cold={state.T_cold}"
    )
    print("   PASS: Hot leg warmer than cold leg during power operation")

    print("\n" + "=" * 60)
    print("All thermal-hydraulic tests PASSED")
