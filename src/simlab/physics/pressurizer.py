"""Pressurizer pressure and level first-order dynamics.

Implements a simplified pressurizer model as auxiliary state outside the RK4
integration loop, following the same pattern as boron concentration tracking.

Pressure model (first-order with relaxation):
  dp/dt = K_p_T * dT_ave/dt          (temperature coupling)
        + heater_rate * heater_on     (operator heater control)
        - spray_rate * spray_on       (operator spray control)
        - (P - P_ref) / tau           (self-regulation / relaxation)

The relaxation term models the natural self-regulating effect of the pressurizer
steam space (liquid/vapor equilibrium) without requiring steam table complexity.
Without it, pressure would drift indefinitely during temperature transients.

Level model (direct thermal expansion):
  level = level_ref + K_level * (T_ave - T_ave_ref)

Level is a direct function of average coolant temperature -- thermal expansion
raises level, contraction lowers it. No time dynamics needed for the simplified
model since coolant expansion is essentially instantaneous relative to the
simulation timestep.

This module is a pure function module -- it does NOT import Simulator. It takes
scalar values and ReactorParams only (same pattern as physics/xenon.py,
physics/samarium.py).
"""

from simlab.models.parameters import ReactorParams


def pressurizer_update(
    pressure: float,
    level: float,
    T_ave: float,
    T_ave_prev: float,
    heater_on: bool,
    spray_on: bool,
    dt: float,
    params: ReactorParams,
) -> tuple[float, float]:
    """Update pressurizer pressure and level for one timestep.

    Pressure model (first-order):
      dp/dt = K_p_T * dT_ave/dt + heater_rate * heater - spray_rate * spray
              - (pressure - pressure_ref) / tau

    Level model (thermal expansion):
      level = level_ref + K_level * (T_ave - T_ave_ref)

    Args:
        pressure: Current pressurizer pressure (psi).
        level: Current pressurizer level (%).
        T_ave: Current average coolant temperature (degC).
        T_ave_prev: Previous average coolant temperature (degC).
        heater_on: True if pressurizer heaters are energized.
        spray_on: True if pressurizer spray is active.
        dt: Physics timestep (s).
        params: Reactor parameters with przr_* fields.

    Returns:
        (new_pressure, new_level) tuple.
    """
    # Temperature-driven pressure change (psi/s)
    # Guard against dt <= 0 to prevent division by zero
    dp_temp = params.przr_K_p_T * (T_ave - T_ave_prev) / dt if dt > 0 else 0.0

    # Heater contribution: positive pressure rate (psi/s)
    dp_heater = params.przr_heater_rate if heater_on else 0.0

    # Spray contribution: negative pressure rate (psi/s)
    dp_spray = -params.przr_spray_rate if spray_on else 0.0

    # First-order relaxation toward reference pressure (psi/s)
    # Models self-regulating steam space compression without steam tables
    dp_relax = -(pressure - params.przr_pressure_ref) / params.przr_tau

    # Total pressure rate and Euler integration
    dp_dt = dp_temp + dp_heater + dp_spray + dp_relax
    new_pressure = pressure + dp_dt * dt
    new_pressure = max(params.przr_pressure_min, min(new_pressure, params.przr_pressure_max))

    # Level: direct function of T_ave (thermal expansion/contraction)
    new_level = params.przr_level_ref + params.przr_K_level * (T_ave - params.przr_T_ave_ref)
    new_level = max(params.przr_level_min, min(new_level, params.przr_level_max))

    return new_pressure, new_level
