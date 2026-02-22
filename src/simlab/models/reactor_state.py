"""Reactor state dataclass representing the complete dynamic state.

The state vector contains all variables integrated by the ODE solver:
  y[0]    = n           neutron population (normalized, 0=shutdown, 1=full power)
  y[1:7]  = C[1..6]     delayed neutron precursor concentrations
  y[7]    = T_fuel      lumped fuel temperature (degC)
  y[8]    = T_hot       hot leg coolant temperature (degC)
  y[9]    = T_cold      cold leg coolant temperature (degC)
  y[10]   = I_135       iodine-135 normalized concentration
  y[11]   = Xe_135      xenon-135 normalized concentration
  y[12:15] = D[1..3]    decay heat group inventories (normalized)
  y[15]   = Pm_149      promethium-149 normalized concentration
  y[16]   = Sm_149      samarium-149 normalized concentration

sim_time is tracked separately (not part of the ODE state vector).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from simlab.models.parameters import ReactorParams
from simlab.physics.samarium import samarium_equilibrium


@dataclass
class ReactorState:
    """Complete dynamic state of the reactor at a single point in time.

    The ODE state vector is 17 elements:
      y[0]=n, y[1:7]=C[1..6], y[7]=T_fuel, y[8]=T_hot, y[9]=T_cold,
      y[10]=I_135, y[11]=Xe_135, y[12:15]=D[1..3], y[15]=Pm_149, y[16]=Sm_149

    Attributes:
        n: Neutron population normalized to rated power.
            0.0 = shutdown, 1.0 = full rated power.
        precursors: Delayed neutron precursor concentrations for 6 groups.
        T_fuel: Lumped fuel temperature (degC).
        T_hot: Hot leg coolant temperature (degC).
        T_cold: Cold leg coolant temperature (degC).
        I_135: Iodine-135 normalized concentration. 1.0 at full-power equilibrium.
        Xe_135: Xenon-135 normalized concentration. 1.0 at full-power equilibrium.
        decay_groups: Decay heat group inventories (normalized). One per group.
        Pm_149: Promethium-149 normalized concentration. 1.0 at full-power equilibrium.
        Sm_149: Samarium-149 normalized concentration. 1.0 at any-power equilibrium.
        sim_time: Simulation clock time (s). Not part of ODE state vector.
    """

    n: float = 0.0
    precursors: list[float] = field(default_factory=lambda: [0.0] * 6)
    T_fuel: float = 290.0
    T_hot: float = 290.0
    T_cold: float = 290.0
    I_135: float = 0.0
    Xe_135: float = 0.0
    decay_groups: list[float] = field(default_factory=lambda: [0.0] * 3)
    Pm_149: float = 0.0
    Sm_149: float = 0.0
    sim_time: float = 0.0

    def to_vector(self) -> list[float]:
        """Pack state into a flat list for the ODE solver.

        Returns:
            17-element list:
              [n, C1..C6, T_fuel, T_hot, T_cold, I_135, Xe_135, D1..D3, Pm_149, Sm_149]
            sim_time is excluded (not an ODE variable).
        """
        return (
            [self.n]
            + list(self.precursors)
            + [self.T_fuel, self.T_hot, self.T_cold]
            + [self.I_135, self.Xe_135]
            + list(self.decay_groups)
            + [self.Pm_149, self.Sm_149]
        )

    @classmethod
    def from_vector(
        cls,
        vec: list[float],
        sim_time: float = 0.0,
        n_decay_groups: int = 3,
    ) -> ReactorState:
        """Unpack a flat 17-element vector back into a ReactorState.

        Args:
            vec: 17-element list
              [n, C1..C6, T_fuel, T_hot, T_cold, I_135, Xe_135, D1..D3, Pm_149, Sm_149].
            sim_time: Current simulation time (s).
            n_decay_groups: Number of decay heat groups (default 3).

        Returns:
            ReactorState with values from the vector.
        """
        return cls(
            n=vec[0],
            precursors=list(vec[1:7]),
            T_fuel=vec[7],
            T_hot=vec[8],
            T_cold=vec[9],
            I_135=vec[10],
            Xe_135=vec[11],
            decay_groups=list(vec[12 : 12 + n_decay_groups]),
            Pm_149=vec[15],
            Sm_149=vec[16],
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
        # Neutron population at subcritical equilibrium with source.
        # At steady state with rho = core_excess (all rods in, reference temps):
        #   0 = rho/Lambda * n + S
        #   n = -S * Lambda / rho = S * Lambda / |rho|
        # If core_excess is 0, fall back to source / rated_power.
        source_normalized = params.source / params.rated_power
        if params.core_excess < 0:
            n = source_normalized * params.Lambda / abs(params.core_excess)
        else:
            n = source_normalized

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
            I_135=0.0,
            Xe_135=0.0,
            decay_groups=[0.0] * params.n_decay_groups,
            Pm_149=0.0,
            Sm_149=0.0,
            sim_time=0.0,
        )

    @classmethod
    def steady_state(cls, power_fraction: float, params: ReactorParams) -> ReactorState:
        """Create a steady-state initialization at the given power level.

        At steady state all time derivatives are zero:
          - dn/dt = 0  =>  rho = 0 (criticality)
          - dC_i/dt = 0  =>  C_i = beta_i * n / (Lambda * lambda_i)
          - dTf/dt = 0  =>  Q_fission = h_fc * (T_fuel - T_ave)
          - dTh/dt = 0  =>  Q_fc = W * cp * (T_hot - T_cold)
          - dTc/dt = 0  =>  Q_sg = W * cp * (T_hot - T_cold) = P

        The equilibrium temperatures are uniquely determined by three
        simultaneous constraints:
          1. P = UA_sg * sg_frac * (T_hot - T_secondary)  => T_hot
          2. P = W * cp * (T_hot - T_cold)                 => T_cold
          3. P = h_fc * (T_fuel - T_ave)                   => T_fuel

        At zero power, all temperatures equal T_cool_ref. If the SG is
        inactive (sg_heat_fraction=0 or power=0), T_cool_ref is used.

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

        if power == 0.0 or params.sg_heat_fraction == 0.0:
            # Zero power or no SG: all temperatures at reference
            return cls(
                n=n,
                precursors=precursors,
                T_fuel=params.T_cool_ref,
                T_hot=params.T_cool_ref,
                T_cold=params.T_cool_ref,
                I_135=0.0,
                Xe_135=0.0,
                decay_groups=[0.0] * params.n_decay_groups,
                Pm_149=0.0,
                Sm_149=0.0,
                sim_time=0.0,
            )

        # At steady state the SG must remove all fission power:
        #   P = UA_sg * sg_frac * (T_hot - T_secondary)
        UA_eff = params.UA_sg * params.sg_heat_fraction
        T_hot = params.T_secondary + power / UA_eff

        # Coolant temperature rise across the core:
        #   P = W * cp * (T_hot - T_cold)
        delta_T_coolant = power / (params.coolant_flow * params.cp_coolant)
        T_cold = T_hot - delta_T_coolant

        # Average coolant temperature
        T_cool_avg = (T_hot + T_cold) / 2.0

        # Fuel temperature from fuel-to-coolant balance:
        #   P = h_fc * (T_fuel - T_ave)
        T_fuel = T_cool_avg + power / params.h_fc

        # Xenon/Iodine equilibrium (infinite prior operation at this power)
        I_eq = params.gamma_I_eff * n / params.lambda_I
        Xe_eq = (
            (params.gamma_Xe_eff + params.gamma_I_eff)
            * n
            / (params.lambda_Xe + params.sigma_eff * n)
        )

        # Decay heat group equilibrium (infinite prior operation at this power)
        decay_eq = [
            params.dh_alpha[i] * n / params.dh_lambda[i]
            for i in range(params.n_decay_groups)
        ]

        # Samarium/Promethium equilibrium (infinite prior operation at this power)
        Pm_eq, Sm_eq = samarium_equilibrium(n, params)

        return cls(
            n=n,
            precursors=precursors,
            T_fuel=T_fuel,
            T_hot=T_hot,
            T_cold=T_cold,
            I_135=I_eq,
            Xe_135=Xe_eq,
            decay_groups=decay_eq,
            Pm_149=Pm_eq,
            Sm_149=Sm_eq,
            sim_time=0.0,
        )

    @property
    def T_ave(self) -> float:
        """Average coolant temperature (degC).

        Simple average of hot and cold leg temperatures.
        """
        return (self.T_hot + self.T_cold) / 2.0
