"""Control rod model with groups, worth curves, discrete stepping, and SCRAM.

Implements the two independent rod groups used in a PWR training simulator.
Each group has its own position, worth curve, and stepping control. The
differential rod worth follows a bell-shaped (sin^2) curve peaking at core
midplane, and the integral rod worth follows the corresponding S-curve.

SCRAM (emergency shutdown) models gravity-driven rod drop using a quadratic
position decay profile.

All reactivity values are in dk/k units.

Key exports:
    differential_worth  - dk/k per step at a given position
    integral_worth      - cumulative dk/k from fully inserted to position
    scram_rod_position  - rod position during gravity-driven SCRAM
    ControlRodGroup     - stateful rod group with stepping and SCRAM
"""

from math import sin, pi


# ---------------------------------------------------------------------------
# Pure functions for rod worth calculations
# ---------------------------------------------------------------------------

def differential_worth(position: int, total_steps: int, total_worth: float) -> float:
    """Return reactivity worth per step at given position (dk/k per step).

    Uses sin^2(pi * x) shape where x = position / total_steps, normalized
    so the integral over all steps equals total_worth.

    The bell shape peaks at the core midplane (x = 0.5) and is near-zero
    at both fully inserted (x = 0) and fully withdrawn (x = 1).

    Args:
        position: Current rod position in steps (0 = fully inserted).
        total_steps: Full travel in steps (e.g. 228).
        total_worth: Total integral rod worth (dk/k).

    Returns:
        Differential worth at this position (dk/k per step).
    """
    if total_steps <= 0:
        return 0.0
    x = position / total_steps
    sin_val = sin(pi * x)
    return total_worth * 2.0 * sin_val * sin_val / total_steps


def integral_worth(position: int, total_steps: int, total_worth: float) -> float:
    """Return cumulative reactivity from position 0 to current position (dk/k).

    Analytical integral of the sin^2 differential worth curve:
        W(x) = total_worth * (x - sin(2*pi*x) / (2*pi))
    where x = position / total_steps.

    This produces the characteristic S-curve:
        - At position 0: returns exactly 0.0
        - At total_steps: returns exactly total_worth
        - Steepest near midplane where differential worth peaks

    Args:
        position: Current rod position in steps (0 = fully inserted).
        total_steps: Full travel in steps (e.g. 228).
        total_worth: Total integral rod worth (dk/k).

    Returns:
        Integral worth at this position (dk/k).
    """
    if total_steps <= 0:
        return 0.0
    x = position / total_steps
    return total_worth * (x - sin(2.0 * pi * x) / (2.0 * pi))


def scram_rod_position(t_since_trip: float, initial_position: int,
                       scram_time: float) -> int:
    """Model gravity-driven rod drop during SCRAM.

    Uses quadratic decay: fraction_remaining = (1 - t/scram_time)^2.
    This models the accelerating free-fall of rods under gravity with
    some drag, giving a fast initial drop that slows near the bottom.

    Args:
        t_since_trip: Time since SCRAM initiated (s).
        initial_position: Rod position when SCRAM was triggered (steps).
        scram_time: Total time for full insertion (s).

    Returns:
        Current rod position (steps), clamped to >= 0.
    """
    if t_since_trip >= scram_time:
        return 0
    fraction_remaining = (1.0 - t_since_trip / scram_time) ** 2
    pos = int(initial_position * fraction_remaining)
    return max(0, pos)


# ---------------------------------------------------------------------------
# ControlRodGroup class
# ---------------------------------------------------------------------------

class ControlRodGroup:
    """A single control rod group with position tracking, stepping, and SCRAM.

    Attributes:
        name: Group identifier (e.g. "Group 1", "Group 2").
        position: Current position in steps (0 = fully inserted, total_steps = fully withdrawn).
        total_steps: Full travel in steps.
        total_worth: Total integral reactivity worth (dk/k).
        step_rate: Maximum stepping rate (steps/min).
        scram_time: Time for full SCRAM insertion (s).
        is_scrammed: Whether SCRAM is active.
        scram_start_position: Position when SCRAM was initiated.
        scram_elapsed: Time elapsed since SCRAM started (s).
    """

    def __init__(self, name: str, total_steps: int, total_worth: float,
                 step_rate: float, scram_time: float,
                 initial_position: int = 0) -> None:
        self.name = name
        self.position = initial_position
        self.total_steps = total_steps
        self.total_worth = total_worth
        self.step_rate = step_rate
        self.scram_time = scram_time

        # SCRAM state
        self.is_scrammed: bool = False
        self.scram_start_position: int = 0
        self.scram_elapsed: float = 0.0

        # Step rate enforcement: accumulate time and step when enough
        # has elapsed. Seconds per step = 60 / step_rate.
        self._step_accumulator: float = 0.0
        self._seconds_per_step: float = 60.0 / step_rate

    def step_out(self, dt: float) -> bool:
        """Move one step outward (withdraw) if rate limit allows.

        Args:
            dt: Time elapsed since last call (s).

        Returns:
            True if a step occurred, False otherwise.
        """
        if self.is_scrammed or self.position >= self.total_steps:
            return False

        self._step_accumulator += dt
        if self._step_accumulator >= self._seconds_per_step:
            self._step_accumulator -= self._seconds_per_step
            self.position += 1
            return True
        return False

    def step_in(self, dt: float) -> bool:
        """Move one step inward (insert) if rate limit allows.

        Args:
            dt: Time elapsed since last call (s).

        Returns:
            True if a step occurred, False otherwise.
        """
        if self.is_scrammed or self.position <= 0:
            return False

        self._step_accumulator += dt
        if self._step_accumulator >= self._seconds_per_step:
            self._step_accumulator -= self._seconds_per_step
            self.position -= 1
            return True
        return False

    def scram(self) -> None:
        """Initiate emergency SCRAM (reactor trip).

        Records current position, sets SCRAM flag, and resets elapsed timer.
        Subsequent calls to update_scram() will drive rods to fully inserted.
        """
        self.is_scrammed = True
        self.scram_start_position = self.position
        self.scram_elapsed = 0.0

    def update_scram(self, dt: float) -> None:
        """Advance SCRAM rod drop by dt seconds.

        Call this every physics timestep. Updates position using the
        gravity-driven quadratic drop model.

        Args:
            dt: Physics timestep (s).
        """
        if not self.is_scrammed:
            return
        self.scram_elapsed += dt
        self.position = scram_rod_position(
            self.scram_elapsed, self.scram_start_position, self.scram_time
        )

    def reset_scram(self) -> None:
        """Clear SCRAM state, keeping current position.

        Used after SCRAM recovery to allow normal rod stepping again.
        """
        self.is_scrammed = False
        self.scram_start_position = 0
        self.scram_elapsed = 0.0
        self._step_accumulator = 0.0

    def get_worth(self) -> float:
        """Return integral rod worth at current position (dk/k)."""
        return integral_worth(self.position, self.total_steps, self.total_worth)

    def get_differential_worth(self) -> float:
        """Return differential rod worth at current position (dk/k per step)."""
        return differential_worth(self.position, self.total_steps, self.total_worth)


# ---------------------------------------------------------------------------
# Self-test / demonstration
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Create two rod groups with default parameters matching research doc
    rod1 = ControlRodGroup("Group 1 (shutdown)", total_steps=228,
                           total_worth=0.08, step_rate=72.0, scram_time=2.5)
    rod2 = ControlRodGroup("Group 2 (regulating)", total_steps=228,
                           total_worth=0.01, step_rate=72.0, scram_time=2.5)

    # Print integral worth at 0%, 25%, 50%, 75%, 100% withdrawal
    print("=" * 60)
    print("Integral Rod Worth (S-curve)")
    print("=" * 60)
    for group in [rod1, rod2]:
        print(f"\n{group.name} (total_worth = {group.total_worth} dk/k):")
        for pct in [0, 25, 50, 75, 100]:
            pos = int(228 * pct / 100)
            w = integral_worth(pos, 228, group.total_worth)
            dw = differential_worth(pos, 228, group.total_worth)
            print(f"  {pct:3d}% (step {pos:3d}): integral = {w:.6f} dk/k, "
                  f"differential = {dw:.6f} dk/k per step")

    # Simulate SCRAM from fully withdrawn
    print("\n" + "=" * 60)
    print("SCRAM Simulation (from fully withdrawn)")
    print("=" * 60)
    scram_rod = ControlRodGroup("SCRAM test", total_steps=228,
                                total_worth=0.08, step_rate=72.0,
                                scram_time=2.5, initial_position=228)
    scram_rod.scram()
    t = 0.0
    dt = 0.005
    next_print = 0.0
    while t <= 3.0:
        if t >= next_print - 1e-9:
            print(f"  t = {t:.1f}s: position = {scram_rod.position:3d} steps, "
                  f"worth = {scram_rod.get_worth():.6f} dk/k")
            next_print += 0.5
        scram_rod.update_scram(dt)
        t += dt

    # Endpoint verification
    print("\n" + "=" * 60)
    print("Endpoint Verification")
    print("=" * 60)
    w0 = integral_worth(0, 228, 0.08)
    w228 = integral_worth(228, 228, 0.08)
    print(f"  worth at step 0   = {w0:.6f} (expected 0.000000)")
    print(f"  worth at step 228 = {w228:.6f} (expected 0.080000)")
    assert w0 == 0.0, f"Worth at step 0 should be 0, got {w0}"
    assert abs(w228 - 0.08) < 1e-12, f"Worth at step 228 should be 0.08, got {w228}"
    assert scram_rod.position == 0, f"SCRAM should reach 0, got {scram_rod.position}"
    print("  All assertions passed!")
