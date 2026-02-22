"""Nuclear constants and simulation parameters.

All constants use the following internal unit conventions:
  - Reactivity: dk/k (dimensionless). 1 pcm = 1e-5 dk/k.
  - Temperature: degrees Celsius (degC).
  - Power: watts (W).
  - Time: seconds (s).
  - Mass flow: kg/s.
  - Specific heat: J/(kg*degC).

Delayed neutron data source:
  Keepin, G.R., "Physics of Nuclear Kinetics" (1965)
  Cross-referenced: OECD-NEA NEACRP-A-764, U-235 thermal fission.
"""

# ---------------------------------------------------------------------------
# Keepin 6-group delayed neutron data for U-235 thermal fission
# ---------------------------------------------------------------------------

# Decay constants for each delayed neutron precursor group (1/s)
LAMBDA_I: list[float] = [0.0124, 0.0305, 0.111, 0.301, 1.14, 3.01]

# Delayed neutron fraction for each group (dimensionless, dk/k)
BETA_I: list[float] = [0.000215, 0.001424, 0.001274, 0.002568, 0.000748, 0.000273]

# Total delayed neutron fraction (sum of BETA_I)
BETA_TOTAL: float = sum(BETA_I)  # ~0.006502 dk/k

# Number of delayed neutron precursor groups
NUM_GROUPS: int = 6

# ---------------------------------------------------------------------------
# Prompt neutron generation time
# ---------------------------------------------------------------------------

# Prompt neutron generation time (s).
# Real PWR value is ~2e-5 s, but that creates extreme stiffness requiring
# very small timesteps. Training simulators use 1e-4 to 1e-3 s.
# 1e-4 s is the simulator-friendly value that allows dt = 5ms with RK4.
LAMBDA_GEN: float = 1e-4  # seconds

# ---------------------------------------------------------------------------
# Simulation timing constants
# ---------------------------------------------------------------------------

# Default physics timestep (s). 5ms = 200 steps/second.
DEFAULT_DT: float = 0.005  # seconds

# Maximum frame time before clamping (spiral-of-death prevention).
# If a frame takes longer than this, we clamp to avoid runaway accumulation.
MAX_FRAME_TIME: float = 0.25  # seconds

# ---------------------------------------------------------------------------
# Xenon-135 / Iodine-135 nuclear data (U-235 thermal fission)
# ---------------------------------------------------------------------------
# Source: nuclear-power.com, OECD-NEA, DOE Fundamentals Handbook

# Iodine-135
IODINE_HALF_LIFE: float = 6.57 * 3600  # seconds (6.57 hours)
LAMBDA_IODINE: float = 0.693 / IODINE_HALF_LIFE  # ~2.93e-5 /s

# Xenon-135
XENON_HALF_LIFE: float = 9.14 * 3600  # seconds (9.14 hours)
LAMBDA_XENON: float = 0.693 / XENON_HALF_LIFE  # ~2.11e-5 /s

# Fission yields
GAMMA_IODINE: float = 0.0639  # I-135 cumulative fission yield
GAMMA_XENON: float = 0.0023  # Xe-135 direct fission yield

# Equilibrium xenon worth at full power
XENON_WORTH_FULL_POWER: float = 0.025  # dk/k = 2500 pcm at n=1.0 equilibrium

# ---------------------------------------------------------------------------
# Promethium-149 / Samarium-149 nuclear data
# ---------------------------------------------------------------------------
# Source: DOE Fundamentals Handbook, nuclear-power.com
# Sm-149 microscopic absorption cross-section: ~40,140 barns (thermal)

# Promethium-149
PM149_HALF_LIFE: float = 53.08 * 3600  # seconds (53.08 hours)
LAMBDA_PM149: float = 0.693 / PM149_HALF_LIFE  # ~3.63e-6 /s

# Samarium-149: STABLE isotope -- no decay constant
# Equilibrium worth at full power: ~700 pcm
SM149_WORTH_FULL_POWER: float = 0.007  # dk/k = 700 pcm at Sm_149=1.0 equilibrium

# ---------------------------------------------------------------------------
# Decay heat 3-group exponential parameters (ANS-5.1 derived)
# ---------------------------------------------------------------------------
# Source: Estimated from ANS-5.1 standard behavior profile for U-235.
# Total equilibrium decay heat ~ 7% of operating power.
#
# Model: dD_i/dt = alpha_i * n - lambda_i * D_i
# Total decay heat power = P_rated * sum(lambda_i * D_i)

NUM_DECAY_GROUPS: int = 3

DECAY_HEAT_GROUPS: list[dict] = [
    {"alpha": 0.0025, "lambda": 0.035, "name": "short-lived (~20s)"},
    {"alpha": 0.023, "lambda": 3.85e-4, "name": "medium-lived (~30min)"},
    {"alpha": 0.044, "lambda": 1.93e-5, "name": "long-lived (~10hr)"},
]

# ---------------------------------------------------------------------------
# Neutron detector range boundaries
# ---------------------------------------------------------------------------
# Source: Westinghouse Technology Systems Manual Section 9.1 (NRC ML11223A263)
# Adapted for normalized power (n) where n=1.0 is 100% rated power.

# Source range: BF3 proportional counters, pulse counting mode
SR_LOWER: float = 1e-8  # fractional power where SR starts reading
SR_UPPER: float = 5e-4  # fractional power where SR saturates / de-energized
SR_CPS_AT_SOURCE: float = 0.5  # CPS at minimum detectable level
SR_CPS_AT_UPPER: float = 5e5  # CPS at SR upper limit

# Intermediate range: compensated ion chambers, logarithmic current mode
IR_LOWER: float = 1e-5  # fractional power where IR starts reading
IR_UPPER: float = 0.5  # fractional power where IR upper range

# Power range: uncompensated ion chambers, linear current mode
PR_LOWER: float = 0.01  # fractional power (1%) where PR starts reading
PR_UPPER: float = 1.2  # fractional power (120%) upper range
