"""Simulator feature configuration flags.

Controls which v2 physics features are active. Flags are checked at
initialization time only -- never at runtime. Disabled features are
eliminated through coefficient zeroing, producing zero runtime overhead
in the ODE integration hot path.

Usage:
    SimConfig()                    # All v2 features enabled (default)
    SimConfig.v1_mode()            # All v2 features disabled
    SimConfig(enable_boron=False)  # Only boron disabled
"""

from dataclasses import dataclass


@dataclass
class SimConfig:
    """Simulator feature configuration.

    Attributes:
        enable_boron: Enable boron concentration control and reactivity.
        enable_samarium: Enable Pm-149/Sm-149 fission product dynamics.
        enable_pressurizer: Enable pressurizer pressure/level tracking.
        enable_alarms: Enable alarm/annunciator monitoring system.
    """

    enable_boron: bool = True
    enable_samarium: bool = True
    enable_pressurizer: bool = True
    enable_alarms: bool = True

    @classmethod
    def v1_mode(cls) -> "SimConfig":
        """All v2 physics disabled -- identical to v1.0 behavior."""
        return cls(
            enable_boron=False,
            enable_samarium=False,
            enable_pressurizer=False,
            enable_alarms=False,
        )

    @classmethod
    def v2_mode(cls) -> "SimConfig":
        """All features enabled (default)."""
        return cls()
