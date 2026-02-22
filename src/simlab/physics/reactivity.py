"""Reactivity summation from all sources.

Computes total reactivity (dk/k) as the sum of:
    1. Control rod group 1 worth (position-dependent)
    2. Control rod group 2 worth (position-dependent)
    3. Doppler / fuel temperature feedback
    4. Moderator temperature feedback

This function is called at every RK4 sub-step during ODE integration,
so it must be fast and allocation-free.

All values in dk/k units. Use to_pcm() for display conversion.

Key exports:
    compute_reactivity    - total reactivity from all contributions
    reactivity_breakdown  - dict of individual contributions for diagnostics
    to_pcm                - convert dk/k to pcm (parts per cent mille)
    PCM_PER_DKK           - conversion factor (1e5)
"""

from simlab.physics.control_rods import ControlRodGroup
from simlab.physics.samarium import samarium_reactivity
from simlab.physics.xenon import xenon_reactivity
from simlab.models.parameters import ReactorParams


# ---------------------------------------------------------------------------
# Unit conversion
# ---------------------------------------------------------------------------

PCM_PER_DKK: float = 1e5
"""Conversion factor: 1 dk/k = 100,000 pcm."""


def to_pcm(dkk: float) -> float:
    """Convert reactivity from dk/k to pcm (parts per cent mille).

    Args:
        dkk: Reactivity in dk/k units.

    Returns:
        Reactivity in pcm.
    """
    return dkk * PCM_PER_DKK


# ---------------------------------------------------------------------------
# Reactivity computation
# ---------------------------------------------------------------------------

def compute_reactivity(
    rod1: ControlRodGroup,
    rod2: ControlRodGroup,
    T_fuel: float,
    T_coolant: float,
    Xe_135: float,
    params: ReactorParams,
    Sm_149: float = 0.0,
    boron_ppm: float = 0.0,
) -> float:
    """Compute total reactivity from all contributions.

    Called at every RK4 sub-step. Sums rod worth, temperature feedback,
    xenon poisoning, samarium poisoning, and boron worth.

    Args:
        rod1: Control rod group 1 (shutdown rods).
        rod2: Control rod group 2 (regulating rods).
        T_fuel: Current fuel temperature (degC).
        T_coolant: Current coolant temperature (degC).
        Xe_135: Xenon-135 normalized concentration (0=none, 1=full-power equilibrium).
        params: Reactor parameters with feedback coefficients and reference temps.
        Sm_149: Samarium-149 normalized concentration (default 0.0 for backward compat).
        boron_ppm: Boron concentration in ppm (default 0.0 for backward compat).

    Returns:
        Total reactivity (dk/k).
    """
    # Core excess reactivity (inherent, from fuel loading design)
    rho_core = params.core_excess

    # Rod worth contributions (position-dependent)
    rho_rod1 = rod1.get_worth()
    rho_rod2 = rod2.get_worth()

    # Temperature feedback contributions
    rho_fuel = params.alpha_fuel * (T_fuel - params.T_fuel_ref)
    rho_mod = params.alpha_mod * (T_coolant - params.T_cool_ref)

    # Xenon-135 poisoning
    rho_xenon = xenon_reactivity(Xe_135, params)

    # Samarium-149 poisoning
    rho_samarium = samarium_reactivity(Sm_149, params)

    # Boron reactivity (boron_worth_coeff defaults to 0.0 until Plan 02)
    rho_boron = params.boron_worth_coeff * boron_ppm

    return (
        rho_core + rho_rod1 + rho_rod2 + rho_fuel + rho_mod
        + rho_xenon + rho_samarium + rho_boron
    )


def reactivity_breakdown(
    rod1: ControlRodGroup,
    rod2: ControlRodGroup,
    T_fuel: float,
    T_coolant: float,
    Xe_135: float,
    params: ReactorParams,
    Sm_149: float = 0.0,
    boron_ppm: float = 0.0,
) -> dict[str, float]:
    """Return individual reactivity contributions for diagnostics.

    Same calculation as compute_reactivity, but returns a dict with
    each term labeled for display and debugging.

    Args:
        rod1: Control rod group 1 (shutdown rods).
        rod2: Control rod group 2 (regulating rods).
        T_fuel: Current fuel temperature (degC).
        T_coolant: Current coolant temperature (degC).
        Xe_135: Xenon-135 normalized concentration (0=none, 1=full-power equilibrium).
        params: Reactor parameters with feedback coefficients and reference temps.
        Sm_149: Samarium-149 normalized concentration (default 0.0 for backward compat).
        boron_ppm: Boron concentration in ppm (default 0.0 for backward compat).

    Returns:
        Dict with keys: core, rod1, rod2, doppler, moderator, xenon, samarium,
        boron, total. All in dk/k.
    """
    rho_core = params.core_excess
    rho_rod1 = rod1.get_worth()
    rho_rod2 = rod2.get_worth()
    rho_fuel = params.alpha_fuel * (T_fuel - params.T_fuel_ref)
    rho_mod = params.alpha_mod * (T_coolant - params.T_cool_ref)
    rho_xenon = xenon_reactivity(Xe_135, params)
    rho_samarium = samarium_reactivity(Sm_149, params)
    rho_boron = params.boron_worth_coeff * boron_ppm

    total = (
        rho_core + rho_rod1 + rho_rod2 + rho_fuel + rho_mod
        + rho_xenon + rho_samarium + rho_boron
    )

    return {
        "core": rho_core,
        "rod1": rho_rod1,
        "rod2": rho_rod2,
        "doppler": rho_fuel,
        "moderator": rho_mod,
        "xenon": rho_xenon,
        "samarium": rho_samarium,
        "boron": rho_boron,
        "total": total,
    }


# ---------------------------------------------------------------------------
# Self-test / demonstration
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Create two rod groups
    rod1 = ControlRodGroup("Group 1 (shutdown)", total_steps=228,
                           total_worth=0.08, step_rate=72.0, scram_time=2.5,
                           initial_position=228)  # Fully withdrawn
    rod2 = ControlRodGroup("Group 2 (regulating)", total_steps=228,
                           total_worth=0.01, step_rate=72.0, scram_time=2.5,
                           initial_position=114)  # Half withdrawn

    params = ReactorParams()

    print("=" * 70)
    print("Reactivity Summation Tests")
    print("=" * 70)

    # Case 1: Reference temperatures (no feedback, no xenon, rod worth only)
    print("\nCase 1: Reference temps (T_fuel=290, T_cool=290), Xe=0 - rods only")
    bd1 = reactivity_breakdown(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 0.0, params)
    for k, v in bd1.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")

    # Case 2: Hot fuel (Doppler feedback)
    T_fuel_hot = 300.0  # 10 degC above reference
    print(f"\nCase 2: Hot fuel (T_fuel={T_fuel_hot}, T_cool=290), Xe=0 - Doppler feedback")
    bd2 = reactivity_breakdown(rod1, rod2, T_fuel_hot, params.T_cool_ref, 0.0, params)
    for k, v in bd2.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")

    # Case 3: Hot coolant (MTC feedback)
    T_cool_hot = 295.0  # 5 degC above reference
    print(f"\nCase 3: Hot coolant (T_fuel=290, T_cool={T_cool_hot}), Xe=0 - MTC feedback")
    bd3 = reactivity_breakdown(rod1, rod2, params.T_fuel_ref, T_cool_hot, 0.0, params)
    for k, v in bd3.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")

    # Case 4: Both hot, no xenon
    print(f"\nCase 4: Both hot (T_fuel={T_fuel_hot}, T_cool={T_cool_hot}), Xe=0")
    bd4 = reactivity_breakdown(rod1, rod2, T_fuel_hot, T_cool_hot, 0.0, params)
    for k, v in bd4.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")

    # Case 5: Full xenon (Xe_135=1.0 at equilibrium)
    print(f"\nCase 5: Xenon at full-power equilibrium (Xe_135=1.0)")
    bd5 = reactivity_breakdown(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 1.0, params)
    for k, v in bd5.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")

    # Verification
    print("\n" + "=" * 70)
    print("Verification")
    print("=" * 70)

    # At reference temps with no xenon, total should be rod worth only
    assert bd1["doppler"] == 0.0, f"Doppler at ref temp should be 0, got {bd1['doppler']}"
    assert bd1["moderator"] == 0.0, f"MTC at ref temp should be 0, got {bd1['moderator']}"
    assert bd1["xenon"] == 0.0, f"Xenon at Xe=0 should be 0, got {bd1['xenon']}"

    # Doppler should be negative when fuel is hot
    assert bd2["doppler"] < 0, f"Doppler should be negative for hot fuel, got {bd2['doppler']}"

    # MTC should be negative when coolant is hot
    assert bd3["moderator"] < 0, f"MTC should be negative for hot coolant, got {bd3['moderator']}"

    # Total with feedback should be less than without
    assert bd4["total"] < bd1["total"], "Hot conditions should reduce total reactivity"

    # Verify compute_reactivity matches breakdown total (with Xe=0)
    total_direct = compute_reactivity(rod1, rod2, T_fuel_hot, T_cool_hot, 0.0, params)
    assert abs(total_direct - bd4["total"]) < 1e-15, "compute_reactivity must match breakdown total"

    # Xenon at Xe_135=1.0 should add -2500 pcm
    rho_xe = bd5["xenon"]
    assert abs(to_pcm(rho_xe) - (-2500.0)) < 1.0, f"Expected -2500 pcm xenon, got {to_pcm(rho_xe):.1f}"
    print(f"  Xenon at Xe=1.0: {to_pcm(rho_xe):+.1f} pcm (expected -2500)")

    # Verify compute_reactivity matches breakdown total (with xenon)
    total_with_xe = compute_reactivity(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 1.0, params)
    assert abs(total_with_xe - bd5["total"]) < 1e-15, "compute_reactivity must match breakdown total with xenon"

    # Case 6: Samarium at Sm_149=1.0 should add -700 pcm
    print(f"\nCase 6: Samarium at full-power equilibrium (Sm_149=1.0)")
    bd6 = reactivity_breakdown(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 0.0, params, Sm_149=1.0)
    for k, v in bd6.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")
    rho_sm = bd6["samarium"]
    assert abs(to_pcm(rho_sm) - (-700.0)) < 1.0, f"Expected -700 pcm samarium, got {to_pcm(rho_sm):.1f}"
    assert "samarium" in bd6, "Missing 'samarium' key in breakdown"
    assert "boron" in bd6, "Missing 'boron' key in breakdown"
    print(f"  Samarium at Sm=1.0: {to_pcm(rho_sm):+.1f} pcm (expected -700)")

    # Case 7: Boron at 800 ppm (boron_worth_coeff = -1.0e-4 dk/k per ppm)
    print(f"\nCase 7: Boron at 800 ppm (rho = -1.0e-4 * 800 = -0.08 dk/k = -8000 pcm)")
    bd7 = reactivity_breakdown(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 0.0, params, boron_ppm=800.0)
    for k, v in bd7.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")
    rho_boron = bd7["boron"]
    expected_boron_pcm = -8000.0
    assert abs(to_pcm(rho_boron) - expected_boron_pcm) < 1.0, \
        f"Expected {expected_boron_pcm} pcm boron, got {to_pcm(rho_boron):.1f}"
    print(f"  Boron at 800 ppm: {to_pcm(rho_boron):+.1f} pcm (expected -8000)")

    # Verify compute_reactivity matches breakdown total (with boron)
    total_with_boron = compute_reactivity(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 0.0, params, boron_ppm=800.0)
    assert abs(total_with_boron - bd7["total"]) < 1e-15, "compute_reactivity must match breakdown total with boron"

    # Case 8: Combined samarium + boron
    print(f"\nCase 8: Samarium at Sm=1.0 + Boron at 800 ppm")
    bd8 = reactivity_breakdown(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 0.0, params, Sm_149=1.0, boron_ppm=800.0)
    for k, v in bd8.items():
        print(f"  {k:>12s}: {v:+.6f} dk/k ({to_pcm(v):+.1f} pcm)")
    assert abs(to_pcm(bd8["samarium"]) - (-700.0)) < 1.0, "Samarium should be -700 pcm"
    assert abs(to_pcm(bd8["boron"]) - (-8000.0)) < 1.0, "Boron should be -8000 pcm"

    # Verify compute_reactivity matches breakdown total (samarium + boron)
    total_with_sm = compute_reactivity(rod1, rod2, params.T_fuel_ref, params.T_cool_ref, 0.0, params, Sm_149=1.0, boron_ppm=800.0)
    assert abs(total_with_sm - bd8["total"]) < 1e-15, "compute_reactivity must match breakdown total with samarium + boron"

    print("  All assertions passed!")
    print(f"\n  to_pcm(0.0065) = {to_pcm(0.0065):.0f} pcm (expected 650)")
