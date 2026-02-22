"""Samarium-149 / Promethium-149 coupled ODE system for fission product poisoning.

Implements the normalized Bateman equations for the Pm-149 -> Sm-149 decay chain
with a "magic time scaler" that compresses the real ~500-hour samarium equilibrium
timescale into minutes for interactive play.

CRITICAL DIFFERENCE from xenon: Samarium-149 is a STABLE isotope. It has NO
radioactive decay term. Removal is ONLY by neutron absorption. After shutdown
(n=0), samarium builds monotonically from Pm-149 decay and never decreases.

Normalization: Pm_149 and Sm_149 are dimensionless, calibrated so that at
full-power equilibrium (n=1.0), both equal 1.0. The samarium reactivity worth
is rho_samarium = -sm_worth_coefficient * Sm_149, giving ~-700 pcm at n=1.0.

Magic time scaler: All rate constants (production AND removal) are multiplied
by samarium_speed. This compresses transient timescales without changing
equilibrium concentrations.

Equations:
  dPm/dt = gamma_Pm_eff * speed * n - lambda_Pm * speed * Pm
  dSm/dt = lambda_Pm * speed * Pm - sigma_Sm_eff * speed * n * Sm

At equilibrium (dPm/dt=0, dSm/dt=0), speed cancels out:
  Pm_eq = gamma_Pm_eff * n / lambda_Pm  (= n with our calibration)
  Sm_eq = gamma_Pm_eff / sigma_Sm_eff   (= 1.0, power-independent)
"""

from simlab.models.parameters import ReactorParams


def samarium_derivatives(
    n: float,
    Pm_149: float,
    Sm_149: float,
    params: ReactorParams,
    samarium_speed: float = 360.0,
) -> tuple[float, float]:
    """Compute dPm/dt and dSm/dt with magic time scaler.

    All rate constants (production AND removal) are scaled by samarium_speed
    to preserve equilibrium concentrations while compressing transient
    timescales.

    CRITICAL: Sm-149 is STABLE -- NO radioactive decay term.
    Unlike xenon (dXe/dt has -lambda_Xe*Xe decay term), samarium removal
    is ONLY by neutron absorption: -sigma_Sm * n * Sm.

    Args:
        n: Neutron population (normalized, 0=shutdown, 1=full power).
        Pm_149: Promethium-149 normalized concentration.
        Sm_149: Samarium-149 normalized concentration.
        params: Reactor parameters with samarium constants.
        samarium_speed: Magic time scaler (1=real-time, 360=compress 500hr to ~1.4hr).

    Returns:
        Tuple (dPm_dt, dSm_dt) in normalized concentration per second.
    """
    # Scale ALL rate constants by samarium_speed
    lambda_Pm = params.lambda_Pm * samarium_speed
    gamma_Pm = params.gamma_Pm_eff * samarium_speed
    sigma_Sm = params.sigma_Sm_eff * samarium_speed

    # Promethium-149: production from fission - radioactive decay
    dPm_dt = gamma_Pm * n - lambda_Pm * Pm_149

    # Samarium-149: production from Pm decay - neutron absorption ONLY (no decay!)
    dSm_dt = lambda_Pm * Pm_149 - sigma_Sm * n * Sm_149

    return dPm_dt, dSm_dt


def samarium_equilibrium(
    n: float, params: ReactorParams
) -> tuple[float, float]:
    """Compute equilibrium Pm-149 and Sm-149 for a given power level.

    At steady state (dPm/dt=0, dSm/dt=0):
      Pm_eq = gamma_Pm_eff * n / lambda_Pm  (proportional to power)
      Sm_eq = gamma_Pm_eff / sigma_Sm_eff   (power-INDEPENDENT)

    The power-independence of Sm_eq is a key physical property of Sm-149
    that distinguishes it from Xe-135 (whose equilibrium depends on power).

    These are speed-independent (equilibrium doesn't depend on samarium_speed).

    Args:
        n: Neutron population (normalized).
        params: Reactor parameters with samarium constants.

    Returns:
        Tuple (Pm_eq, Sm_eq) at steady state for the given power level.
    """
    if n <= 0.0:
        return 0.0, 0.0

    # When samarium is disabled via coefficient zeroing, return zero equilibrium
    if params.gamma_Pm_eff == 0.0 or params.sigma_Sm_eff == 0.0:
        return 0.0, 0.0

    Pm_eq = params.gamma_Pm_eff * n / params.lambda_Pm
    Sm_eq = params.gamma_Pm_eff / params.sigma_Sm_eff
    return Pm_eq, Sm_eq


def samarium_reactivity(Sm_149: float, params: ReactorParams) -> float:
    """Compute samarium reactivity contribution.

    Args:
        Sm_149: Samarium-149 normalized concentration.
        params: Reactor parameters with sm_worth_coefficient.

    Returns:
        rho_samarium in dk/k (always negative or zero).
    """
    return -params.sm_worth_coefficient * Sm_149


if __name__ == "__main__":
    params = ReactorParams()
    print("=== Samarium Physics Self-Test ===\n")

    # Test 1: Equilibrium at n=1.0
    Pm_eq, Sm_eq = samarium_equilibrium(1.0, params)
    print(f"Equilibrium at n=1.0: Pm_149={Pm_eq:.4f}, Sm_149={Sm_eq:.4f}")
    assert abs(Pm_eq - 1.0) < 1e-6, f"Expected Pm_eq~1.0, got {Pm_eq}"
    assert abs(Sm_eq - 1.0) < 1e-6, f"Expected Sm_eq~1.0, got {Sm_eq}"
    print("  PASS: Pm_149 ~ 1.0, Sm_149 ~ 1.0 at full power equilibrium")

    # Test 2: Samarium reactivity at equilibrium
    rho = samarium_reactivity(Sm_eq, params)
    print(f"\nSamarium reactivity at n=1.0 equilibrium: {rho:.6f} dk/k ({rho * 1e5:.0f} pcm)")
    assert abs(rho - (-0.007)) < 1e-4, f"Expected rho~-0.007, got {rho}"
    print("  PASS: rho_samarium ~ -700 pcm at full power")

    # Test 3: Derivatives at equilibrium should be zero
    dPm, dSm = samarium_derivatives(1.0, Pm_eq, Sm_eq, params, samarium_speed=1.0)
    print(f"\nDerivatives at equilibrium (speed=1): dPm/dt={dPm:.2e}, dSm/dt={dSm:.2e}")
    assert abs(dPm) < 1e-12, f"dPm/dt not zero at equilibrium: {dPm}"
    assert abs(dSm) < 1e-12, f"dSm/dt not zero at equilibrium: {dSm}"
    print("  PASS: derivatives are zero at equilibrium")

    # Test 4: Equilibrium independent of samarium_speed
    for speed in [1.0, 60.0, 360.0]:
        dPm_s, dSm_s = samarium_derivatives(1.0, Pm_eq, Sm_eq, params, samarium_speed=speed)
        assert abs(dPm_s) < 1e-10, f"dPm/dt not zero at speed={speed}: {dPm_s}"
        assert abs(dSm_s) < 1e-10, f"dSm/dt not zero at speed={speed}: {dSm_s}"
    print(f"\n  PASS: equilibrium independent of samarium_speed (tested 1x, 60x, 360x)")

    # Test 5: Sm_eq is power-independent (PHYS-05)
    _, Sm_eq_half = samarium_equilibrium(0.5, params)
    _, Sm_eq_full = samarium_equilibrium(1.0, params)
    print(f"\nSm_eq at 50% power: {Sm_eq_half:.6f}, Sm_eq at 100% power: {Sm_eq_full:.6f}")
    assert abs(Sm_eq_half - Sm_eq_full) < 1e-12, (
        f"Sm_eq should be power-independent: 50%={Sm_eq_half}, 100%={Sm_eq_full}"
    )
    print("  PASS: Sm_eq is power-independent (PHYS-05)")

    # Test 6: Post-shutdown behavior (PHYS-06)
    dPm_off, dSm_off = samarium_derivatives(0.0, Pm_eq, Sm_eq, params, samarium_speed=1.0)
    print(f"\nPost-shutdown (n=0): dPm/dt={dPm_off:.2e}, dSm/dt={dSm_off:.2e}")
    assert dPm_off < 0, "dPm/dt should be negative (promethium decaying away)"
    assert dSm_off > 0, "dSm/dt should be positive (samarium builds from Pm decay)"
    print("  PASS: Pm decays, Sm builds up after shutdown (PHYS-06)")

    # Test 7: Sm never decreases after shutdown (PHYS-06)
    # At n=0 with any Pm >= 0: dSm/dt = lambda_Pm * Pm >= 0
    for Pm_test in [0.0, 0.5, 1.0, 2.0]:
        _, dSm_test = samarium_derivatives(0.0, Pm_test, Sm_eq, params, samarium_speed=1.0)
        assert dSm_test >= 0, f"dSm/dt should be >= 0 at n=0 with Pm={Pm_test}, got {dSm_test}"
    print("\n  PASS: Sm never decreases after shutdown for any Pm >= 0 (PHYS-06)")

    print("\n=== All samarium self-tests PASSED ===")
