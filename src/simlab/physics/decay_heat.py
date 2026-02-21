"""Multi-exponential decay heat ODE groups.

Implements a 3-group decay heat model based on ANS-5.1 derived parameters.
Each group represents a class of fission products with different half-lives:
  Group 1 (short-lived, ~20s): fast-decaying fission products
  Group 2 (medium-lived, ~30min): medium-lived fission products
  Group 3 (long-lived, ~10hr): long-lived fission products and actinides

Model:
  dD_i/dt = alpha_i * n - lambda_i * D_i

  During operation (n>0), groups accumulate proportional to power.
  After shutdown (n=0), groups decay exponentially.

  Total decay heat as fraction of rated power:
    f_decay = sum(lambda_i * D_i)

  At equilibrium (infinite prior operation at power n):
    D_i_eq = alpha_i * n / lambda_i
    f_decay_eq = sum(alpha_i * n) ~ 0.0695 * n ~ 7% of operating power

Operating history is naturally tracked by the ODE state -- longer
operation at higher power produces larger D_i values and thus more
decay heat after shutdown.
"""

from simlab.models.parameters import ReactorParams


def decay_heat_derivatives(
    n: float,
    decay_groups: list[float],
    params: ReactorParams,
) -> list[float]:
    """Compute dD_i/dt for each decay heat group.

    Args:
        n: Neutron population (normalized, 0=shutdown, 1=full power).
        decay_groups: Current decay heat group inventories [D_1, D_2, ..., D_N].
        params: Reactor parameters with dh_alpha and dh_lambda.

    Returns:
        List of [dD_1/dt, dD_2/dt, ..., dD_N/dt].
    """
    return [
        params.dh_alpha[i] * n - params.dh_lambda[i] * decay_groups[i]
        for i in range(params.n_decay_groups)
    ]


def total_decay_heat_fraction(
    decay_groups: list[float],
    params: ReactorParams,
) -> float:
    """Return total decay heat as a fraction of rated power.

    This is the value to ADD to fission power (n) in the thermal
    energy balance: Q_total = (n + f_decay) * P_rated.

    Args:
        decay_groups: Current decay heat group inventories.
        params: Reactor parameters with dh_lambda.

    Returns:
        Decay heat as fraction of rated power (dimensionless).
    """
    return sum(
        params.dh_lambda[i] * decay_groups[i]
        for i in range(params.n_decay_groups)
    )


def decay_heat_equilibrium(
    n: float,
    params: ReactorParams,
) -> list[float]:
    """Return equilibrium decay heat group inventories at steady power.

    Represents infinite prior operation at power level n.

    Args:
        n: Neutron population (normalized).
        params: Reactor parameters with dh_alpha and dh_lambda.

    Returns:
        List of [D_1_eq, D_2_eq, ..., D_N_eq].
    """
    return [
        params.dh_alpha[i] * n / params.dh_lambda[i]
        for i in range(params.n_decay_groups)
    ]


if __name__ == "__main__":
    params = ReactorParams()
    print("=== Decay Heat Physics Self-Test ===\n")

    # Test 1: Equilibrium at n=1.0 gives ~7% total decay heat
    D_eq = decay_heat_equilibrium(1.0, params)
    f_total = total_decay_heat_fraction(D_eq, params)
    print(f"Equilibrium groups at n=1.0: {[f'{d:.4f}' for d in D_eq]}")
    print(f"Total decay heat fraction: {f_total:.4f} ({f_total * 100:.1f}%)")
    assert abs(f_total - 0.0695) < 0.001, f"Expected ~0.0695, got {f_total}"
    print("  PASS: total decay heat ~ 7% at full power equilibrium")

    # Test 2: Derivatives at equilibrium should be zero
    derivs = decay_heat_derivatives(1.0, D_eq, params)
    print(f"\nDerivatives at equilibrium: {[f'{d:.2e}' for d in derivs]}")
    for i, d in enumerate(derivs):
        assert abs(d) < 1e-10, f"Group {i+1} derivative not zero: {d}"
    print("  PASS: all derivatives are zero at equilibrium")

    # Test 3: After shutdown (n=0), derivatives are negative (groups decaying)
    derivs_off = decay_heat_derivatives(0.0, D_eq, params)
    print(f"\nPost-shutdown derivatives: {[f'{d:.4e}' for d in derivs_off]}")
    for i, d in enumerate(derivs_off):
        assert d < 0, f"Group {i+1} should decay after shutdown: {d}"
    print("  PASS: all groups decay after shutdown")

    # Test 4: Short-lived group decays faster than long-lived
    # Ratio of decay rates: dD/dt is proportional to lambda * D
    rate_short = abs(derivs_off[0])
    rate_long = abs(derivs_off[2])
    # Short-lived should have higher relative decay rate
    rel_short = rate_short / D_eq[0]
    rel_long = rate_long / D_eq[2]
    print(f"\nRelative decay rates: short={rel_short:.4e}, long={rel_long:.4e}")
    assert rel_short > rel_long, "Short-lived should decay faster than long-lived"
    print("  PASS: short-lived group decays faster than long-lived")

    # Test 5: Zero power equilibrium is all zeros
    D_zero = decay_heat_equilibrium(0.0, params)
    assert all(d == 0.0 for d in D_zero), "Zero power should give zero decay heat"
    print("\n  PASS: zero power equilibrium is all zeros")

    # Test 6: Group-by-group equilibrium check
    print(f"\nGroup details:")
    for i in range(params.n_decay_groups):
        half_life = 0.693 / params.dh_lambda[i]
        print(f"  Group {i+1}: alpha={params.dh_alpha[i]}, lambda={params.dh_lambda[i]:.4e}, "
              f"t_half={half_life:.0f}s ({half_life/60:.1f}min), D_eq={D_eq[i]:.4f}")

    print("\n=== All decay heat self-tests PASSED ===")
