"""Xenon-135 / Iodine-135 coupled ODE system for fission product poisoning.

Implements the normalized Bateman equations for the I-135 -> Xe-135 decay chain
with a "magic time scaler" that compresses the real ~24-hour xenon transient
cycle into minutes for interactive play.

Normalization: I_135 and Xe_135 are dimensionless, calibrated so that at
full-power equilibrium (n=1.0), both equal 1.0. The xenon reactivity worth
is rho_xenon = -xe_worth_coefficient * Xe_135, giving ~-2500 pcm at n=1.0.

Magic time scaler: All rate constants (production AND removal) are multiplied
by xenon_speed. This compresses transient timescales without changing
equilibrium concentrations. If only decay constants were scaled, equilibrium
would shift (Pitfall 2 from research).

Equations:
  dI/dt = gamma_I_eff * speed * n - lambda_I * speed * I
  dXe/dt = gamma_Xe_eff * speed * n + lambda_I * speed * I
           - lambda_Xe * speed * Xe - sigma_eff * speed * n * Xe

At equilibrium (dI/dt=0, dXe/dt=0), speed cancels out:
  I_eq = gamma_I_eff * n / lambda_I  (independent of speed)
  Xe_eq = (gamma_I_eff + gamma_Xe_eff) * n / (lambda_Xe + sigma_eff * n)
"""

from simlab.models.parameters import ReactorParams


def xenon_derivatives(
    n: float,
    I_135: float,
    Xe_135: float,
    params: ReactorParams,
    xenon_speed: float = 60.0,
) -> tuple[float, float]:
    """Compute dI/dt and dXe/dt with magic time scaler.

    All rate constants (production AND removal) are scaled by xenon_speed
    to preserve equilibrium concentrations while compressing transient
    timescales.

    Args:
        n: Neutron population (normalized, 0=shutdown, 1=full power).
        I_135: Iodine-135 normalized concentration.
        Xe_135: Xenon-135 normalized concentration.
        params: Reactor parameters with xenon constants.
        xenon_speed: Magic time scaler (1=real-time, 60=compress 11hr to 11min).

    Returns:
        Tuple (dI_dt, dXe_dt) in normalized concentration per second.
    """
    # Scale ALL rate constants by xenon_speed
    lambda_I = params.lambda_I * xenon_speed
    lambda_Xe = params.lambda_Xe * xenon_speed
    gamma_I = params.gamma_I_eff * xenon_speed
    gamma_Xe = params.gamma_Xe_eff * xenon_speed
    sigma_a = params.sigma_eff * xenon_speed

    # Iodine: production from fission - decay
    dI_dt = gamma_I * n - lambda_I * I_135

    # Xenon: direct production + iodine decay - xenon decay - neutron absorption
    dXe_dt = gamma_Xe * n + lambda_I * I_135 - lambda_Xe * Xe_135 - sigma_a * n * Xe_135

    return dI_dt, dXe_dt


def xenon_equilibrium(
    n: float, params: ReactorParams
) -> tuple[float, float]:
    """Compute equilibrium I-135 and Xe-135 for a given power level.

    At steady state (dI/dt=0, dXe/dt=0):
      I_eq = gamma_I_eff * n / lambda_I
      Xe_eq = (gamma_I_eff + gamma_Xe_eff) * n / (lambda_Xe + sigma_eff * n)

    These are speed-independent (equilibrium doesn't depend on xenon_speed).

    Args:
        n: Neutron population (normalized).
        params: Reactor parameters with xenon constants.

    Returns:
        Tuple (I_eq, Xe_eq) at steady state for the given power level.
    """
    if n <= 0.0:
        return 0.0, 0.0

    I_eq = params.gamma_I_eff * n / params.lambda_I
    Xe_eq = (
        (params.gamma_Xe_eff + params.gamma_I_eff)
        * n
        / (params.lambda_Xe + params.sigma_eff * n)
    )
    return I_eq, Xe_eq


def xenon_reactivity(Xe_135: float, params: ReactorParams) -> float:
    """Compute xenon reactivity contribution.

    Args:
        Xe_135: Xenon-135 normalized concentration.
        params: Reactor parameters with xe_worth_coefficient.

    Returns:
        rho_xenon in dk/k (always negative or zero).
    """
    return -params.xe_worth_coefficient * Xe_135


if __name__ == "__main__":
    params = ReactorParams()
    print("=== Xenon Physics Self-Test ===\n")

    # Test 1: Equilibrium at n=1.0
    I_eq, Xe_eq = xenon_equilibrium(1.0, params)
    print(f"Equilibrium at n=1.0: I_135={I_eq:.4f}, Xe_135={Xe_eq:.4f}")
    assert abs(Xe_eq - 1.0) < 1e-6, f"Expected Xe_eq~1.0, got {Xe_eq}"
    assert abs(I_eq - 1.0) < 1e-6, f"Expected I_eq~1.0, got {I_eq}"
    print("  PASS: Xe_135 ~ 1.0 at full power equilibrium")

    # Test 2: Xenon reactivity at equilibrium
    rho = xenon_reactivity(Xe_eq, params)
    print(f"\nXenon reactivity at n=1.0 equilibrium: {rho:.6f} dk/k ({rho * 1e5:.0f} pcm)")
    assert abs(rho - (-0.025)) < 1e-4, f"Expected rho~-0.025, got {rho}"
    print("  PASS: rho_xenon ~ -2500 pcm at full power")

    # Test 3: Derivatives at equilibrium should be zero
    dI, dXe = xenon_derivatives(1.0, I_eq, Xe_eq, params, xenon_speed=1.0)
    print(f"\nDerivatives at equilibrium (speed=1): dI/dt={dI:.2e}, dXe/dt={dXe:.2e}")
    assert abs(dI) < 1e-12, f"dI/dt not zero at equilibrium: {dI}"
    assert abs(dXe) < 1e-12, f"dXe/dt not zero at equilibrium: {dXe}"
    print("  PASS: derivatives are zero at equilibrium")

    # Test 4: Equilibrium independent of xenon_speed
    for speed in [1.0, 10.0, 60.0, 360.0]:
        dI_s, dXe_s = xenon_derivatives(1.0, I_eq, Xe_eq, params, xenon_speed=speed)
        assert abs(dI_s) < 1e-10, f"dI/dt not zero at speed={speed}: {dI_s}"
        assert abs(dXe_s) < 1e-10, f"dXe/dt not zero at speed={speed}: {dXe_s}"
    print(f"\n  PASS: equilibrium independent of xenon_speed (tested 1x, 10x, 60x, 360x)")

    # Test 5: Post-shutdown behavior (n=0)
    dI_off, dXe_off = xenon_derivatives(0.0, I_eq, Xe_eq, params, xenon_speed=1.0)
    print(f"\nPost-shutdown (n=0): dI/dt={dI_off:.2e}, dXe/dt={dXe_off:.2e}")
    assert dI_off < 0, "dI/dt should be negative (iodine decaying away)"
    assert dXe_off > 0, "dXe/dt should be positive (iodine decay producing xenon)"
    print("  PASS: iodine decays, xenon builds up after shutdown")

    # Test 6: Zero power equilibrium
    I0, Xe0 = xenon_equilibrium(0.0, params)
    assert I0 == 0.0 and Xe0 == 0.0, "Equilibrium at zero power should be zero"
    print("\n  PASS: zero power equilibrium is zero")

    print("\n=== All xenon self-tests PASSED ===")
