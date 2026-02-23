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

from simlab.constants import (
    BETA_I,
    DECAY_HEAT_GROUPS,
    IR_LOWER,
    IR_UPPER,
    LAMBDA_I,
    LAMBDA_IODINE,
    LAMBDA_PM149,
    LAMBDA_XENON,
    NUM_DECAY_GROUPS,
    PR_LOWER,
    PR_UPPER,
    SM149_WORTH_FULL_POWER,
    SR_CPS_AT_SOURCE,
    SR_CPS_AT_UPPER,
    SR_LOWER,
    SR_UPPER,
)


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

    # --- Xenon ---
    lambda_I: float = LAMBDA_IODINE
    """Iodine-135 decay constant (1/s)."""

    lambda_Xe: float = LAMBDA_XENON
    """Xenon-135 decay constant (1/s)."""

    gamma_I_eff: float = LAMBDA_IODINE
    """Effective normalized iodine production rate (1/s).

    Calibrated so that at n=1.0 equilibrium, I_normalized=1.0.
    From dI/dt=0: gamma_I_eff * n = lambda_I * I_eq.
    With I_eq=1.0 at n=1.0: gamma_I_eff = lambda_I.
    """

    gamma_Xe_eff: float = (0.0023 / 0.0639) * LAMBDA_IODINE
    """Effective normalized direct xenon production rate (1/s).

    Ratio of direct xenon yield to iodine yield times gamma_I_eff:
    gamma_Xe_eff = (GAMMA_XENON / GAMMA_IODINE) * gamma_I_eff.
    """

    sigma_eff: float = LAMBDA_IODINE + (0.0023 / 0.0639) * LAMBDA_IODINE - LAMBDA_XENON
    """Effective xenon absorption rate coefficient (1/s).

    Calibrated so Xe_eq=1.0 at n=1.0.
    From dXe/dt=0 at equilibrium: Xe_eq = (gamma_I_eff + gamma_Xe_eff) * n / (lambda_Xe + sigma_eff * n).
    Setting Xe_eq=1.0 at n=1.0: sigma_eff = gamma_I_eff + gamma_Xe_eff - lambda_Xe.
    """

    xe_worth_coefficient: float = 0.025
    """Maps normalized Xe to dk/k. rho_xenon = -xe_worth_coefficient * Xe_135.

    At full-power equilibrium (Xe_135=1.0), rho_xenon = -0.025 dk/k = -2500 pcm.
    """

    xenon_speed: float = 60.0
    """Magic xenon time scaler (default 60x).

    Compresses xenon/iodine timescales without changing equilibrium values.
    60x compresses ~11hr xenon peak to ~11 minutes.
    """

    # --- Samarium ---
    lambda_Pm: float = LAMBDA_PM149
    """Promethium-149 decay constant (1/s)."""

    gamma_Pm_eff: float = LAMBDA_PM149
    """Effective normalized Pm-149 production rate (1/s).
    Calibrated so Pm_eq=1.0 at n=1.0: gamma_Pm_eff = lambda_Pm."""

    sigma_Sm_eff: float = LAMBDA_PM149
    """Effective Sm-149 neutron absorption rate (1/s).
    Calibrated so Sm_eq=1.0 at n=1.0: sigma_Sm_eff = lambda_Pm.
    (From dSm/dt=0: lambda_Pm * Pm_eq = sigma_Sm_eff * n * Sm_eq)"""

    sm_worth_coefficient: float = SM149_WORTH_FULL_POWER
    """Maps normalized Sm to dk/k. rho_samarium = -sm_worth_coefficient * Sm_149.
    At equilibrium (Sm_149=1.0), rho_samarium = -0.007 dk/k = -700 pcm."""

    samarium_speed: float = 360.0
    """Magic samarium time scaler (default 360x).
    Compresses Pm/Sm timescales without changing equilibrium values.
    360x compresses ~500hr Sm equilibrium to ~1.4hr."""

    # --- Boron ---
    boron_worth_coeff: float = -1.0e-4
    """Boron reactivity coefficient (dk/k per ppm).
    -1.0e-4 dk/k/ppm = -10 pcm/ppm. At 800 ppm: rho_boron = -8000 pcm."""

    borate_rate: float = 10.0 / 60.0
    """Boration rate (ppm/s). 10 ppm/min = ~0.167 ppm/s."""

    dilute_rate: float = 5.0 / 60.0
    """Dilution rate (ppm/s). 5 ppm/min = ~0.083 ppm/s.
    Dilution is slower than boration (safety asymmetry)."""

    boron_max_ppm: float = 2000.0
    """Maximum boron concentration (ppm)."""

    boron_initial_ppm: float = 0.0
    """Default boron concentration for cold shutdown initialization (ppm).
    Set to 0 at cold startup. initialize_at_power() computes the equilibrium
    boron concentration based on power level and available rod worth.
    Operator can then adjust via borate/dilute commands."""

    # --- Pressurizer ---
    przr_pressure_ref: float = 2235.0
    """Reference pressurizer pressure (psi). Typical PWR operating pressure."""

    przr_pressure_min: float = 1800.0
    """Minimum pressurizer pressure (psi). Low-pressure alarm region."""

    przr_pressure_max: float = 2500.0
    """Maximum pressurizer pressure (psi). High-pressure alarm region."""

    przr_K_p_T: float = 50.0
    """Pressure-temperature coupling coefficient (psi/degC).
    Pressure change per degree of average coolant temperature change."""

    przr_heater_rate: float = 50.0 / 60.0
    """Pressurizer heater pressure increase rate (psi/s). ~50 psi/min."""

    przr_spray_rate: float = 100.0 / 60.0
    """Pressurizer spray pressure decrease rate (psi/s). ~100 psi/min.
    Spray is faster than heaters (safety asymmetry)."""

    przr_tau: float = 30.0
    """Pressurizer pressure relaxation time constant (s).
    Models self-regulating steam space compression without steam tables."""

    przr_level_ref: float = 60.0
    """Reference pressurizer level at nominal T_ave (%)."""

    przr_level_min: float = 10.0
    """Minimum pressurizer level (%)."""

    przr_level_max: float = 95.0
    """Maximum pressurizer level (%)."""

    przr_K_level: float = 1.5
    """Level-temperature coupling coefficient (%/degC).
    Level change per degree of T_ave change (thermal expansion)."""

    przr_T_ave_ref: float = 305.0
    """Reference T_ave for pressurizer level calculation (degC).
    Approximate T_ave at nominal full-power operation."""

    # --- Decay Heat ---
    n_decay_groups: int = NUM_DECAY_GROUPS
    """Number of decay heat exponential groups."""

    dh_alpha: list[float] = field(
        default_factory=lambda: [g["alpha"] for g in DECAY_HEAT_GROUPS]
    )
    """Amplitude per decay heat group (fraction of rated power)."""

    dh_lambda: list[float] = field(
        default_factory=lambda: [g["lambda"] for g in DECAY_HEAT_GROUPS]
    )
    """Decay constant per decay heat group (1/s)."""

    # --- Detector ---
    sr_lower: float = SR_LOWER
    """Source range lower boundary (fractional power)."""

    sr_upper: float = SR_UPPER
    """Source range upper boundary (fractional power)."""

    sr_cps_at_source: float = SR_CPS_AT_SOURCE
    """Source range CPS at minimum detectable level."""

    sr_cps_at_upper: float = SR_CPS_AT_UPPER
    """Source range CPS at upper limit."""

    ir_lower: float = IR_LOWER
    """Intermediate range lower boundary (fractional power)."""

    ir_upper: float = IR_UPPER
    """Intermediate range upper boundary (fractional power)."""

    pr_lower: float = PR_LOWER
    """Power range lower boundary (fractional power)."""

    pr_upper: float = PR_UPPER
    """Power range upper boundary (fractional power)."""

    @property
    def beta_total(self) -> float:
        """Total delayed neutron fraction (sum of all groups)."""
        return sum(self.beta_i)
