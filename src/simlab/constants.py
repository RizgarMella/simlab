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
