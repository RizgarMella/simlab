"""Reactor state dataclass representing the complete dynamic state.

The state vector contains all variables integrated by the ODE solver:
  y[0]   = n           neutron population (normalized, 0=shutdown, 1=full power)
  y[1:7] = C[1..6]     delayed neutron precursor concentrations
  y[7]   = T_fuel      lumped fuel temperature (degC)
  y[8]   = T_hot       hot leg coolant temperature (degC)
  y[9]   = T_cold      cold leg coolant temperature (degC)

sim_time is tracked separately (not part of the ODE state vector).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from simlab.models.parameters import ReactorParams


@dataclass
class ReactorState:
    """Complete dynamic state of the reactor at a single point in time.

    Attributes:
        n: Neutron population normalized to rated power.
            0.0 = shutdown, 1.0 = full rated power.
        precursors: Delayed neutron precursor concentrations for 6 groups.
        T_fuel: Lumped fuel temperature (degC).
        T_hot: Hot leg coolant temperature (degC).
        T_cold: Cold leg coolant temperature (degC).
        sim_time: Simulation clock time (s). Not part of ODE state vector.
    """

    n: float = 0.0
    precursors: list[float] = field(default_factory=lambda: [0.0] * 6)
    T_fuel: float = 290.0
    T_hot: float = 290.0
    T_cold: float = 290.0
    sim_time: float = 0.0

    def to_vector(self) -> list[float]:
        """Pack state into a flat list for the ODE solver.

        Returns:
            10-element list: [n, C1, C2, C3, C4, C5, C6, T_fuel, T_hot, T_cold]
            sim_time is excluded (not an ODE variable).
        """
        return [self.n] + list(self.precursors) + [self.T_fuel, self.T_hot, self.T_cold]

    @classmethod
    def from_vector(cls, vec: list[float], sim_time: float = 0.0) -> ReactorState:
        """Unpack a flat 10-element vector back into a ReactorState.

        Args:
            vec: 10-element list [n, C1..C6, T_fuel, T_hot, T_cold].
            sim_time: Current simulation time (s).

        Returns:
            ReactorState with values from the vector.
        """
        return cls(
            n=vec[0],
            precursors=list(vec[1:7]),
            T_fuel=vec[7],
            T_hot=vec[8],
            T_cold=vec[9],
            sim_time=sim_time,
        )

    @classmethod
    def cold_shutdown(cls, params: ReactorParams) -> ReactorState:
        """Create a cold zero-power shutdown state.

        The reactor is subcritical with only the neutron source active.
        All temperatures are at the cold reference temperature.
        Precursors are at equilibrium for the source-driven neutron level.

        Args:
            params: Reactor parameters (used for source strength and reference temps).

        Returns:
            ReactorState at cold shutdown conditions.
        """
        # Neutron population from source alone (very small fraction of rated)
        n = params.source / params.rated_power

        # Precursors at equilibrium for this neutron level:
        # At steady state: dC_i/dt = 0 => C_i = beta_i * n / (Lambda * lambda_i)
        precursors = [
            params.beta_i[i] * n / (params.Lambda * params.lambda_i[i])
            for i in range(6)
        ]

        return cls(
            n=n,
            precursors=precursors,
            T_fuel=params.T_cool_ref,
            T_hot=params.T_cool_ref,
            T_cold=params.T_cool_ref,
            sim_time=0.0,
        )

    @classmethod
    def steady_state(cls, power_fraction: float, params: ReactorParams) -> ReactorState:
        """Create a steady-state initialization at the given power level.

        At steady state all time derivatives are zero:
          - dn/dt = 0  =>  rho = 0 (criticality)
          - dC_i/dt = 0  =>  C_i = beta_i * n / (Lambda * lambda_i)
          - dT/dt = 0  =>  heat generation = heat removal

        Temperature profile follows from thermal equilibrium:
          T_fuel = T_coolant + P / h_fc
          delta_T_coolant = P / (W * cp)
          T_hot = T_coolant_avg + delta_T / 2
          T_cold = T_coolant_avg - delta_T / 2

        The coolant average temperature is taken as T_cool_ref for the
        reference case. For non-zero power, temperatures shift upward.

        Args:
            power_fraction: Fraction of rated power (0.0 to 1.0).
            params: Reactor parameters.

        Returns:
            ReactorState at thermal and neutronic equilibrium.
        """
        n = power_fraction

        # Precursors at equilibrium
        precursors = [
            params.beta_i[i] * n / (params.Lambda * params.lambda_i[i])
            for i in range(6)
        ]

        # Thermal equilibrium
        power = n * params.rated_power  # watts

        # Coolant temperature rise across the core
        delta_T_coolant = power / (params.coolant_flow * params.cp_coolant)

        # Average coolant temperature (use reference as baseline)
        T_cool_avg = params.T_cool_ref

        # Hot and cold leg temperatures
        T_hot = T_cool_avg + delta_T_coolant / 2.0
        T_cold = T_cool_avg - delta_T_coolant / 2.0

        # Fuel temperature: coolant average + fuel-to-coolant delta
        T_fuel = T_cool_avg + power / params.h_fc

        return cls(
            n=n,
            precursors=precursors,
            T_fuel=T_fuel,
            T_hot=T_hot,
            T_cold=T_cold,
            sim_time=0.0,
        )

    @property
    def T_ave(self) -> float:
        """Average coolant temperature (degC).

        Simple average of hot and cold leg temperatures.
        """
        return (self.T_hot + self.T_cold) / 2.0
