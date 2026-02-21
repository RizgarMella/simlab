"""Point kinetics neutronics derivatives.

Implements the standard point kinetics equations with 6 delayed neutron
precursor groups and an external neutron source for PWR simulation.

The point kinetics equations:
    dn/dt = (rho - beta_total) / Lambda * n + sum(lambda_i * C_i) + S
    dC_i/dt = beta_i / Lambda * n - lambda_i * C_i    (for i = 1..6)

where:
    n          = neutron population (normalized: 0=shutdown, 1=full power)
    C_i        = delayed neutron precursor concentration for group i
    rho        = total reactivity (dk/k), computed externally by reactivity module
    beta_i     = delayed neutron fraction for group i (dk/k)
    beta_total = sum of all beta_i
    Lambda     = prompt neutron generation time (s)
    lambda_i   = decay constant for group i (1/s)
    S          = external neutron source (normalized to fractional power units)

Unit conventions:
    - n is dimensionless (fraction of rated power)
    - Precursors have units of fractional-power / s (consistent with equations)
    - Reactivity in dk/k
    - Source normalized: S = params.source / params.rated_power

This module does NOT clamp n. Clamping happens after the full ODE step,
not inside the derivative computation.
"""

from simlab.models.parameters import ReactorParams


def neutronics_derivatives(
    n: float,
    precursors: list[float],
    rho: float,
    params: ReactorParams,
) -> tuple[float, list[float]]:
    """Compute point kinetics derivatives for neutron population and precursors.

    Args:
        n: Current neutron population (normalized, fraction of rated power).
        precursors: List of 6 precursor concentrations.
        rho: Current total reactivity (dk/k), computed externally.
        params: ReactorParams providing beta_i, lambda_i, Lambda, source.

    Returns:
        Tuple of (dn_dt, [dC1_dt, ..., dC6_dt]).
        dn_dt is the time derivative of neutron population.
        dCi_dt are the time derivatives of each precursor group.
    """
    beta_total = sum(params.beta_i)

    # External neutron source normalized to fractional power units.
    # Since n is expressed as a fraction of rated power, the source must
    # also be expressed in those units: S = source_watts / rated_power.
    source_normalized = params.source / params.rated_power

    # dn/dt = (rho - beta_total) / Lambda * n + sum(lambda_i * C_i) + S
    precursor_contribution = sum(
        params.lambda_i[i] * precursors[i] for i in range(6)
    )
    dn_dt = (
        (rho - beta_total) / params.Lambda * n
        + precursor_contribution
        + source_normalized
    )

    # dC_i/dt = beta_i / Lambda * n - lambda_i * C_i
    dc_dt = [
        params.beta_i[i] / params.Lambda * n - params.lambda_i[i] * precursors[i]
        for i in range(6)
    ]

    return dn_dt, dc_dt


def precursor_equilibrium(n: float, params: ReactorParams) -> list[float]:
    """Compute steady-state precursor concentrations for a given neutron level.

    At steady state, dC_i/dt = 0, which gives:
        C_i = beta_i * n / (Lambda * lambda_i)

    This is used for initialization (e.g., ReactorState.steady_state and
    ReactorState.cold_shutdown should produce values consistent with this).

    Args:
        n: Neutron population (normalized, fraction of rated power).
        params: ReactorParams providing beta_i, lambda_i, Lambda.

    Returns:
        List of 6 equilibrium precursor concentrations.
    """
    return [
        params.beta_i[i] * n / (params.Lambda * params.lambda_i[i])
        for i in range(6)
    ]


if __name__ == "__main__":
    params = ReactorParams()

    print("Point Kinetics Neutronics Verification")
    print("=" * 50)

    # --- Test 1: Steady state (rho=0, n=1.0, equilibrium precursors) ---
    n = 1.0
    C_eq = precursor_equilibrium(n, params)
    dn_dt, dc_dt = neutronics_derivatives(n, C_eq, rho=0.0, params=params)

    # At steady state with rho=0, the source term is negligible (1e3/3.4e9 ~ 3e-7)
    # but we still get near-zero derivatives because the dominant terms cancel.
    # The source adds a small residual dn/dt -- that's physically correct.
    source_residual = params.source / params.rated_power
    dn_dt_without_source = dn_dt - source_residual

    print(f"\n1. Steady state (rho=0, n=1.0):")
    print(f"   dn/dt = {dn_dt:.3e} (includes source residual {source_residual:.3e})")
    print(f"   dn/dt without source = {dn_dt_without_source:.3e}")
    for i, dc in enumerate(dc_dt):
        print(f"   dC{i+1}/dt = {dc:.3e}")

    # The kinetics terms cancel perfectly; only the source residual remains
    assert abs(dn_dt_without_source) < 1e-10, (
        f"Steady-state dn/dt (excl. source) too large: {dn_dt_without_source}"
    )
    for i, dc in enumerate(dc_dt):
        assert abs(dc) < 1e-10, f"Steady-state dC{i+1}/dt too large: {dc}"
    print("   PASS: All derivatives near zero (kinetics terms balance)")

    # --- Test 2: Positive reactivity (rho > 0) => dn/dt > 0 ---
    dn_dt_pos, _ = neutronics_derivatives(n, C_eq, rho=+0.001, params=params)
    print(f"\n2. Positive reactivity (rho=+0.001):")
    print(f"   dn/dt = {dn_dt_pos:.3e}")
    assert dn_dt_pos > 0, f"Expected dn/dt > 0 with positive rho, got {dn_dt_pos}"
    print("   PASS: dn/dt > 0 (power increasing)")

    # --- Test 3: Negative reactivity (rho < 0) => dn/dt < 0 ---
    dn_dt_neg, _ = neutronics_derivatives(n, C_eq, rho=-0.001, params=params)
    print(f"\n3. Negative reactivity (rho=-0.001):")
    print(f"   dn/dt = {dn_dt_neg:.3e}")
    assert dn_dt_neg < 0, f"Expected dn/dt < 0 with negative rho, got {dn_dt_neg}"
    print("   PASS: dn/dt < 0 (power decreasing)")

    # --- Test 4: Subcritical with source ---
    n_sub = 1e-10  # near-zero population
    C_sub = precursor_equilibrium(n_sub, params)
    dn_dt_sub, _ = neutronics_derivatives(n_sub, C_sub, rho=-0.05, params=params)
    print(f"\n4. Subcritical (rho=-0.05, n=1e-10):")
    print(f"   dn/dt = {dn_dt_sub:.3e}")
    print(f"   Source term = {source_residual:.3e}")
    assert dn_dt_sub > 0, (
        f"Expected dn/dt > 0 from source at near-zero n, got {dn_dt_sub}"
    )
    print("   PASS: Source term drives population up from near-zero")

    # --- Test 5: Verify precursor_equilibrium matches ReactorState ---
    from simlab.models.reactor_state import ReactorState

    state = ReactorState.steady_state(1.0, params)
    C_from_state = state.precursors
    C_from_func = precursor_equilibrium(1.0, params)
    print(f"\n5. Precursor equilibrium consistency:")
    for i in range(6):
        diff = abs(C_from_state[i] - C_from_func[i])
        print(f"   Group {i+1}: state={C_from_state[i]:.6e}, func={C_from_func[i]:.6e}, diff={diff:.3e}")
        assert diff < 1e-15, f"Mismatch in group {i+1}"
    print("   PASS: precursor_equilibrium matches ReactorState.steady_state")

    print("\n" + "=" * 50)
    print("All neutronics tests PASSED")
