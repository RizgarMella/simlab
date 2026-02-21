"""Reactor parameters dataclass with all physical constants.

Contains default values for a typical PWR training simulator based on
the research document's "Typical PWR Simulator Parameters" section.

All units follow the project convention:
  - Reactivity: dk/k (dimensionless)
  - Temperature: degC
  - Power: watts (W)
  - Time: seconds (s)
  - Mass flow: kg/s
  - Specific heat: J/(kg*degC)
  - Heat capacity: J/degC
  - Conductance: W/degC
"""

from dataclasses import dataclass, field

from simlab.constants import BETA_I, LAMBDA_I


@dataclass
class ReactorParams:
    """Complete set of reactor parameters for the PWR simulator.

    Default values represent a typical 3400 MWt pressurized water reactor
    with parameters tuned for training simulator behavior. All fields are
    mutable to allow scenario customization.
    """

    # --- Power ---
    rated_power: float = 3400e6
    """Rated thermal power (W). 3400 MW typical PWR."""

    # --- Neutronics ---
    Lambda: float = 1e-4
    """Prompt neutron generation time (s). Simulator-friendly value."""

    beta_i: list[float] = field(default_factory=lambda: list(BETA_I))
    """Delayed neutron fraction per group (dk/k). Keepin 6-group U-235."""

    lambda_i: list[float] = field(default_factory=lambda: list(LAMBDA_I))
    """Decay constant per delayed group (1/s). Keepin 6-group U-235."""

    source: float = 1e3
    """External neutron source strength (equivalent n/s, normalized).
    Drives subcritical multiplication during startup."""

    # --- Temperature feedback coefficients (dk/k per degC) ---
    alpha_fuel: float = -3.0e-5
    """Doppler / fuel temperature coefficient (dk/k per degC).
    Negative = stabilizing. ~-3 pcm/degC."""

    alpha_mod: float = -20.0e-5
    """Moderator temperature coefficient (dk/k per degC).
    Negative = stabilizing. ~-20 pcm/degC."""

    # --- Reference temperatures (degC) ---
    T_fuel_ref: float = 290.0
    """Reference fuel temperature for feedback calculation (degC).
    Zero-power, zero-feedback reference point."""

    T_cool_ref: float = 290.0
    """Reference coolant temperature for feedback calculation (degC).
    Zero-power, zero-feedback reference point."""

    # --- Thermal parameters ---
    fuel_heat_capacity: float = 5.0e6
    """Effective lumped fuel heat capacity (J/degC)."""

    coolant_heat_capacity: float = 2.0e7
    """Primary coolant loop heat capacity (J/degC)."""

    h_fc: float = 1.0e7
    """Fuel-to-coolant heat transfer conductance (W/degC)."""

    coolant_flow: float = 18000.0
    """Primary coolant mass flow rate (kg/s). Single-speed pump."""

    cp_coolant: float = 5500.0
    """Coolant specific heat capacity at PWR conditions (J/(kg*degC))."""

    # --- Steam generator ---
    UA_sg: float = 5.0e7
    """Steam generator overall heat transfer coefficient (W/degC)."""

    T_secondary: float = 260.0
    """Secondary side (steam) temperature (degC). Held constant in Phase 1."""

    sg_heat_fraction: float = 1.0
    """Fraction of SG heat removal active (0.0 to 1.0).
    Programmatic control for Phase 1; Phase 3 connects throttle UI."""

    # --- Control rods ---
    rod_steps: int = 228
    """Total steps per rod group full travel (0 = fully inserted)."""

    rod_step_rate: float = 72.0
    """Maximum rod stepping rate (steps/min)."""

    scram_time: float = 2.5
    """Time for full rod insertion on reactor trip (s)."""

    rod1_total_worth: float = 0.08
    """Group 1 (shutdown) total integral rod worth (dk/k). ~8000 pcm."""

    rod2_total_worth: float = 0.01
    """Group 2 (regulating) total integral rod worth (dk/k). ~1000 pcm."""

    # --- Core excess reactivity ---
    core_excess: float = -0.01
    """Core excess reactivity when all rods are fully inserted (dk/k).
    Represents the inherent subcriticality from core design. With all
    rods in and at reference temperature, rho = core_excess (subcritical).
    As rods withdraw, they add positive reactivity toward criticality.
    -0.01 dk/k = -1000 pcm provides a shutdown margin that produces
    visible subcritical multiplication during startup, meaningful
    SCRAM shutdown margin, and numerical stability for the RK4
    integrator."""

    @property
    def beta_total(self) -> float:
        """Total delayed neutron fraction (sum of all groups)."""
        return sum(self.beta_i)
