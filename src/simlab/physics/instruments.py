"""Neutron detector range model: Source, Intermediate, and Power range.

Three overlapping detector ranges map the neutron population (normalized
fractional power) to instrument readings, covering 10+ decades of neutron
flux from startup to full power:

  Source Range (SR):       ~1e-8 to ~5e-4 fractional power (6 decades)
                           Output: counts per second (CPS)
                           Type: BF3 proportional counters, pulse counting

  Intermediate Range (IR): ~1e-5 to ~0.5 fractional power (8 decades)
                           Output: decades (log10 of normalized flux)
                           Type: Compensated ion chambers, log current

  Power Range (PR):        ~0.01 to ~1.2 fractional power (linear)
                           Output: percent of rated power
                           Type: Uncompensated ion chambers, linear current

Overlap bands ensure continuous coverage:
  SR/IR overlap: 1e-5 to 5e-4 (~1.7 decades)
  IR/PR overlap: 0.01 to 0.5 (~1.7 decades)

These are stateless mapping functions -- detectors have no ODE state,
they simply measure the current neutron flux level.
"""

import math

from simlab.models.parameters import ReactorParams


def source_range_reading(n: float, params: ReactorParams) -> float:
    """Source range detector reading in counts per second (CPS).

    CPS is linearly proportional to neutron population:
      cps = n * (sr_cps_at_upper / sr_upper)

    Clamped to [0, sr_cps_at_upper].

    Args:
        n: Neutron population (normalized).
        params: Reactor parameters with SR constants.

    Returns:
        Detector reading in CPS.
    """
    # Linear proportionality: CPS proportional to neutron flux
    scale = params.sr_cps_at_upper / params.sr_upper
    cps = n * scale
    return max(0.0, min(cps, params.sr_cps_at_upper))


def intermediate_range_reading(n: float, params: ReactorParams) -> float:
    """Intermediate range detector reading in decades (log10 of normalized flux).

    decades = log10(n), clamped to [log10(ir_lower), log10(ir_upper)].

    Args:
        n: Neutron population (normalized).
        params: Reactor parameters with IR constants.

    Returns:
        Detector reading in decades of flux.
    """
    lower_decades = math.log10(params.ir_lower)
    upper_decades = math.log10(params.ir_upper)

    if n <= 0.0 or n < 1e-15:
        return lower_decades

    decades = math.log10(max(n, 1e-15))
    return max(lower_decades, min(decades, upper_decades))


def power_range_reading(n: float, params: ReactorParams) -> float:
    """Power range detector reading in percent of rated power (linear).

    pct = n * 100, clamped to [0, pr_upper * 100].

    Args:
        n: Neutron population (normalized).
        params: Reactor parameters with PR constants.

    Returns:
        Detector reading in percent of rated power.
    """
    pct = n * 100.0
    return max(0.0, min(pct, params.pr_upper * 100.0))


def active_detector_ranges(n: float, params: ReactorParams) -> list[str]:
    """Return list of active detector range names at this power level.

    Active ranges:
      "SOURCE"       if n <= sr_upper
      "INTERMEDIATE" if ir_lower <= n <= ir_upper
      "POWER"        if n >= pr_lower

    Multiple ranges can be active simultaneously in overlap bands.

    Args:
        n: Neutron population (normalized).
        params: Reactor parameters with detector range boundaries.

    Returns:
        List of active range names: ["SOURCE"], ["SOURCE", "INTERMEDIATE"],
        ["INTERMEDIATE", "POWER"], ["POWER"], etc.
    """
    ranges: list[str] = []
    if n <= params.sr_upper:
        ranges.append("SOURCE")
    if params.ir_lower <= n <= params.ir_upper:
        ranges.append("INTERMEDIATE")
    if n >= params.pr_lower:
        ranges.append("POWER")
    return ranges


if __name__ == "__main__":
    params = ReactorParams()
    print("=== Neutron Detector Instruments Self-Test ===\n")

    # Test points across the full operating range
    test_points = [
        (1e-7, "deep startup"),
        (1e-4, "SR/IR overlap"),
        (1e-3, "mid intermediate"),
        (0.05, "IR/PR overlap"),
        (0.5, "mid power"),
        (1.0, "full power"),
    ]

    print(f"{'Power':>12}  {'Label':>18}  {'SR (CPS)':>12}  {'IR (dec)':>10}  {'PR (%)':>8}  Active Ranges")
    print("-" * 90)

    for n, label in test_points:
        sr = source_range_reading(n, params)
        ir = intermediate_range_reading(n, params)
        pr = power_range_reading(n, params)
        active = active_detector_ranges(n, params)
        print(f"  {n:10.1e}  {label:>18}  {sr:12.1f}  {ir:10.2f}  {pr:8.2f}  {active}")

    # Test 1: At n=1e-7 (startup): only SOURCE active, CPS is positive
    active = active_detector_ranges(1e-7, params)
    sr_cps = source_range_reading(1e-7, params)
    assert active == ["SOURCE"], f"Expected ['SOURCE'] at 1e-7, got {active}"
    assert sr_cps > 0, f"Expected positive CPS at 1e-7, got {sr_cps}"
    print(f"\n  PASS: At n=1e-7, only SOURCE active, CPS={sr_cps:.1f}")

    # Test 2: At n=1e-4 (overlap): both SOURCE and INTERMEDIATE active
    active = active_detector_ranges(1e-4, params)
    assert "SOURCE" in active and "INTERMEDIATE" in active, f"Expected SR+IR overlap at 1e-4, got {active}"
    print(f"  PASS: At n=1e-4, SOURCE and INTERMEDIATE overlap")

    # Test 3: At n=0.05 (low power): both INTERMEDIATE and POWER active
    active = active_detector_ranges(0.05, params)
    assert "INTERMEDIATE" in active and "POWER" in active, f"Expected IR+PR overlap at 0.05, got {active}"
    print(f"  PASS: At n=0.05, INTERMEDIATE and POWER overlap")

    # Test 4: At n=1.0 (full power): only POWER active, reading is 100%
    active = active_detector_ranges(1.0, params)
    pr_pct = power_range_reading(1.0, params)
    assert active == ["POWER"], f"Expected ['POWER'] at n=1.0, got {active}"
    assert abs(pr_pct - 100.0) < 0.01, f"Expected 100% at n=1.0, got {pr_pct}"
    print(f"  PASS: At n=1.0, only POWER active, reading={pr_pct:.1f}%")

    # Test 5: No gaps in range coverage from 1e-8 to 1.2
    print(f"\n  Checking for coverage gaps from 1e-8 to 1.2...")
    # Check at many points across the range
    gap_found = False
    test_powers = [10.0 ** (exp / 10.0) for exp in range(-80, 2)]  # 1e-8 to ~1.0
    for n_test in test_powers:
        active = active_detector_ranges(n_test, params)
        if len(active) == 0:
            print(f"    GAP at n={n_test:.2e}: no detector active!")
            gap_found = True
    assert not gap_found, "Coverage gaps found!"
    print(f"  PASS: No gaps in range coverage (tested {len(test_powers)} points)")

    print("\n=== All instrument self-tests PASSED ===")
