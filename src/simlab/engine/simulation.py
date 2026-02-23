"""Coupled ODE system and real-time simulation loop.

Wires all physics modules (neutronics, thermal, control rods, reactivity,
steam generator, xenon/iodine, samarium/promethium, and decay heat) into a
single 17-element state vector integrated by RK4. The simulation loop
implements the "Fix Your Timestep" accumulator pattern for frame-rate-
independent physics.

The state vector layout:
    y[0]     = n           neutron population (normalized)
    y[1:7]   = C[1..6]     delayed neutron precursor concentrations
    y[7]     = T_fuel      lumped fuel temperature (degC)
    y[8]     = T_hot       hot leg coolant temperature (degC)
    y[9]     = T_cold      cold leg coolant temperature (degC)
    y[10]    = I_135       iodine-135 normalized concentration
    y[11]    = Xe_135      xenon-135 normalized concentration
    y[12:15] = D[1..3]     decay heat group inventories (normalized)
    y[15]    = Pm_149      promethium-149 normalized concentration
    y[16]    = Sm_149      samarium-149 normalized concentration

Key concepts:
    - coupled_derivatives: single function computing dy/dt for the full system
    - Accumulator pattern: sim_dt accumulates, drains in fixed dt chunks
    - Time warp: multiplies wall-clock input to accelerate simulation
    - Spiral-of-death clamp: MAX_FRAME_TIME prevents runaway accumulation
    - Neutron clamping: n >= 1e-15 after each step (prevents negative values)
    - Rod SCRAM updates happen BEFORE each RK4 step
    - Xenon speed: magic time scaler compresses xenon transient timescales
    - Samarium speed: magic time scaler compresses samarium transient timescales

Coupling paths:
    - Xe_135 -> compute_reactivity: xenon poisoning affects reactivity
    - Sm_149 -> compute_reactivity: samarium poisoning affects reactivity
    - decay_heat -> thermal_derivatives: Q_decay adds to fission heat in fuel node
    - n -> xenon_derivatives: fission rate drives iodine/xenon production
    - n -> samarium_derivatives: fission rate drives promethium/samarium production
    - n -> decay_heat_derivatives: fission rate drives decay heat accumulation

Exports:
    SimContext          - context object passed to coupled_derivatives
    coupled_derivatives - the coupled ODE right-hand side function
    Simulator           - main simulation engine class
"""

from __future__ import annotations

from dataclasses import dataclass

from simlab.config import SimConfig
from simlab.constants import DEFAULT_DT, MAX_FRAME_TIME
from simlab.engine.integrator import rk4_step
from simlab.models.parameters import ReactorParams
from simlab.models.reactor_state import ReactorState
from simlab.physics.control_rods import ControlRodGroup, integral_worth
from simlab.physics.decay_heat import decay_heat_derivatives, total_decay_heat_fraction
from simlab.physics.neutronics import neutronics_derivatives, precursor_equilibrium
from simlab.physics.reactivity import compute_reactivity, reactivity_breakdown
from simlab.physics.samarium import samarium_derivatives, samarium_reactivity
from simlab.physics.steam_generator import sg_heat_removal
from simlab.physics.thermal import thermal_derivatives
from simlab.physics.pressurizer import pressurizer_update
from simlab.physics.xenon import xenon_derivatives, xenon_reactivity


@dataclass
class SimContext:
    """Context object passed to the coupled ODE derivatives function.

    Holds references to reactor parameters and control rod groups that
    are needed by the derivative computation but are not part of the
    ODE state vector.

    Attributes:
        params: Reactor physical constants and parameters.
        rod1: Control rod group 1 (shutdown rods).
        rod2: Control rod group 2 (regulating rods).
        sg_heat_fraction: Fraction of SG heat removal active (0.0 to 1.0).
        xenon_speed: Magic xenon time scaler (1=real-time, 60=compress to minutes).
        samarium_speed: Magic samarium time scaler (1=real-time, 360=compress).
        boron_ppm: Current boron concentration (ppm). Auxiliary state, not ODE-coupled.
    """

    params: ReactorParams
    rod1: ControlRodGroup
    rod2: ControlRodGroup
    sg_heat_fraction: float = 1.0
    xenon_speed: float = 60.0
    samarium_speed: float = 360.0
    boron_ppm: float = 0.0


def coupled_derivatives(
    t: float,
    y: list[float],
    sim_context: SimContext,
) -> list[float]:
    """Compute derivatives for the full coupled reactor ODE system.

    This is the right-hand side function f(t, y, ctx) for the RK4 integrator.
    It wires together neutronics, thermal, steam generator, xenon/iodine,
    samarium/promethium, and decay heat physics into a single 17-element
    derivative vector.

    The coupling path:
        1. Unpack 17-element state vector into physical variables
        2. Compute reactivity from rod positions, temperature feedback, xenon, samarium, boron
        3. Compute neutronics derivatives (dn/dt, dC/dt) using reactivity
        4. Compute xenon/iodine derivatives (dI/dt, dXe/dt) driven by power
        5. Compute samarium/promethium derivatives (dPm/dt, dSm/dt) driven by power
        6. Compute decay heat derivatives (dD/dt) driven by power
        7. Compute total decay heat power from decay heat groups
        8. Compute SG heat removal from hot leg temperature
        9. Compute thermal derivatives (dTf/dt, dTh/dt, dTc/dt) with fission + decay heat
       10. Pack derivatives back into 17-element vector

    Args:
        t: Current simulation time (s). Not used directly but required by RK4.
        y: 17-element state vector
           [n, C1..C6, T_fuel, T_hot, T_cold, I_135, Xe_135, D1..D3, Pm_149, Sm_149].
        sim_context: SimContext with params, rod groups, SG fraction, xenon/samarium speed.

    Returns:
        17-element derivative vector
        [dn/dt, dC1..dC6, dTf/dt, dTh/dt, dTc/dt, dI/dt, dXe/dt, dD1..dD3, dPm/dt, dSm/dt].
    """
    params = sim_context.params

    # Unpack state vector -- ALL 17 elements
    n = y[0]
    precursors = y[1:7]
    T_fuel = y[7]
    T_hot = y[8]
    T_cold = y[9]
    I_135 = y[10]
    Xe_135 = y[11]
    decay_groups = y[12 : 12 + params.n_decay_groups]
    Pm_149 = y[15]
    Sm_149 = y[16]
    T_ave = (T_hot + T_cold) / 2.0

    # Compute total reactivity (includes samarium + boron)
    rho = compute_reactivity(
        sim_context.rod1, sim_context.rod2, T_fuel, T_ave, Xe_135, params,
        Sm_149=Sm_149, boron_ppm=sim_context.boron_ppm,
    )

    # Neutronics: point kinetics with 6 delayed groups
    dn_dt, dC_dt = neutronics_derivatives(n, precursors, rho, params)

    # Xenon/Iodine: coupled Bateman equations with magic time scaler
    dI_dt, dXe_dt = xenon_derivatives(
        n, I_135, Xe_135, params, sim_context.xenon_speed
    )

    # Samarium/Promethium: coupled Bateman equations with magic time scaler
    dPm_dt, dSm_dt = samarium_derivatives(
        n, Pm_149, Sm_149, params, sim_context.samarium_speed
    )

    # Decay heat: 3-group exponential model
    dD_dt = decay_heat_derivatives(n, decay_groups, params)

    # Total decay heat power (W) for thermal energy balance
    Q_decay = total_decay_heat_fraction(decay_groups, params) * params.rated_power

    # Steam generator heat removal
    Q_sg = sg_heat_removal(
        T_hot, params.T_secondary, params.UA_sg, sim_context.sg_heat_fraction
    )

    # Thermal-hydraulics: 3-node energy balance with fission + decay heat
    dTf_dt, dTh_dt, dTc_dt = thermal_derivatives(
        n, T_fuel, T_hot, T_cold, Q_sg, Q_decay, params
    )

    # Pack into 17-element derivative vector
    return (
        [dn_dt] + dC_dt + [dTf_dt, dTh_dt, dTc_dt]
        + [dI_dt, dXe_dt] + dD_dt + [dPm_dt, dSm_dt]
    )


class Simulator:
    """Main reactor simulation engine.

    Owns all physics state and runs the simulation loop using the
    Fix Your Timestep accumulator pattern with RK4 integration.

    The accumulator pattern:
        1. Multiply wall_dt by time_warp to get sim_dt
        2. Clamp sim_dt to MAX_FRAME_TIME (spiral-of-death prevention)
        3. Add sim_dt to accumulator
        4. While accumulator >= dt: take one RK4 step, drain dt from accumulator

    This ensures physics runs at a fixed dt regardless of frame rate,
    and time warp accelerates simulation by feeding more time per frame.

    Attributes:
        state: Current ReactorState (neutron pop, precursors, temperatures,
               xenon/iodine, samarium/promethium, decay heat groups).
        rod1: Control rod group 1 (shutdown, 8000 pcm total worth).
        rod2: Control rod group 2 (regulating, 1000 pcm total worth).
        params: ReactorParams with all physical constants.
        time_warp: Simulation speed multiplier (1, 10, or 100).
        xenon_speed: Magic xenon time scaler (1=real-time, 60=compress).
        samarium_speed: Magic samarium time scaler (1=real-time, 360=compress).
        sg_heat_fraction: Fraction of SG cooling active (0.0 to 1.0).
        running: Whether simulation is active.
        dt: Fixed physics timestep (s).
        accumulator: Accumulated simulation time awaiting integration (s).
    """

    def __init__(self, params: ReactorParams | None = None, config: SimConfig | None = None) -> None:
        """Initialize the simulator at cold shutdown.

        Args:
            params: Reactor parameters. Uses defaults if None.
            config: Feature toggle configuration. Uses all-v2 defaults if None.
        """
        self.params = params or ReactorParams()

        # Feature toggle: apply coefficient zeroing at initialization
        self.config = config or SimConfig()
        if not self.config.enable_samarium:
            self.params.gamma_Pm_eff = 0.0
            self.params.sigma_Sm_eff = 0.0
            self.params.sm_worth_coefficient = 0.0
            # Pm_149 and Sm_149 stay in 17-element vector but remain 0.0 forever:
            # dPm/dt = 0*n - lambda*0 = 0, dSm/dt = lambda*0 - 0*n*0 = 0

        if not self.config.enable_boron:
            self.params.boron_worth_coeff = 0.0
            # rho_boron = 0 * boron_ppm = 0 -- term vanishes from reactivity

        # Control rod groups, both fully inserted at cold shutdown
        self.rod1 = ControlRodGroup(
            name="Group 1 (shutdown)",
            total_steps=self.params.rod_steps,
            total_worth=self.params.rod1_total_worth,
            step_rate=self.params.rod_step_rate,
            scram_time=self.params.scram_time,
            initial_position=0,
        )
        self.rod2 = ControlRodGroup(
            name="Group 2 (regulating)",
            total_steps=self.params.rod_steps,
            total_worth=self.params.rod2_total_worth,
            step_rate=self.params.rod_step_rate,
            scram_time=self.params.scram_time,
            initial_position=0,
        )

        # Initial reactor state: cold shutdown
        self.state = ReactorState.cold_shutdown(self.params)

        # Simulation parameters
        self.sg_heat_fraction: float = 1.0
        self.time_warp: int = 1
        self.xenon_speed: float = 60.0
        self.samarium_speed: float = 360.0
        self.dt: float = DEFAULT_DT
        self.accumulator: float = 0.0
        self.running: bool = True

        # Boron auxiliary state (not ODE-coupled)
        self.boron_ppm: float = self.params.boron_initial_ppm
        self.boron_rate: float = 0.0  # ppm/s, positive=borate, negative=dilute

        if not self.config.enable_boron:
            self.boron_ppm = 0.0

        # Pressurizer auxiliary state (not ODE-coupled)
        self.przr_pressure: float = self.params.przr_pressure_ref
        self.przr_level: float = self.params.przr_level_ref
        self.heater_on: bool = False
        self.spray_on: bool = False
        self._T_ave_prev: float = (self.state.T_hot + self.state.T_cold) / 2.0

        # Feature toggle: zero pressurizer coefficients if disabled
        if not self.config.enable_pressurizer:
            self.params.przr_K_p_T = 0.0
            self.params.przr_heater_rate = 0.0
            self.params.przr_spray_rate = 0.0

        # SimContext for the ODE system
        self.sim_context = SimContext(
            params=self.params,
            rod1=self.rod1,
            rod2=self.rod2,
            sg_heat_fraction=self.sg_heat_fraction,
            xenon_speed=self.xenon_speed,
            samarium_speed=self.samarium_speed,
            boron_ppm=self.boron_ppm,
        )

    def _compute_substeps(self) -> int:
        """Determine number of sub-steps needed for numerical stability.

        For large negative reactivity (deep shutdown), the point kinetics
        equations become stiff. The fast eigenvalue is approximately
        (rho - beta_total) / Lambda, and RK4 requires dt * |eigenvalue| < 2.785.

        When reactivity is deeply negative (SCRAM), this method returns
        a sub-step count > 1 to keep each sub-step within the stability limit.

        Returns:
            Number of sub-steps to divide each dt into (>= 1).
        """
        T_ave = (self.state.T_hot + self.state.T_cold) / 2.0
        rho = compute_reactivity(
            self.rod1, self.rod2, self.state.T_fuel, T_ave,
            self.state.Xe_135, self.params,
            Sm_149=self.state.Sm_149, boron_ppm=self.boron_ppm,
        )
        eigenvalue = abs(rho - self.params.beta_total) / self.params.Lambda
        # RK4 stability limit on real axis: dt * eigenvalue < 2.785
        # Use 2.0 as safety margin
        required = self.dt * eigenvalue / 2.0
        if required <= 1.0:
            return 1
        return int(required) + 1

    def step(self, wall_dt: float) -> None:
        """Advance simulation by wall_dt seconds of wall-clock time.

        Implements the Fix Your Timestep accumulator pattern:
        - Multiply wall_dt by time_warp
        - Clamp to MAX_FRAME_TIME (spiral-of-death prevention)
        - Accumulate and drain in fixed dt chunks

        Each physics tick:
        1. Update SCRAM rod positions (if active)
        2. Compute sub-step count for numerical stability
        3. Run RK4 sub-steps on the coupled ODE system
        4. Clamp neutron population to positive floor
        5. Update reactor state from new vector

        When reactivity is deeply negative (e.g., during SCRAM), the
        integrator automatically sub-divides each dt into smaller steps
        to maintain RK4 stability.

        Args:
            wall_dt: Wall-clock time elapsed since last step (s).
        """
        sim_dt = wall_dt * self.time_warp
        sim_dt = min(sim_dt, MAX_FRAME_TIME)
        self.accumulator += sim_dt

        while self.accumulator >= self.dt:
            # Update boron concentration (auxiliary state, pre-RK4)
            if self.boron_rate != 0.0:
                self.boron_ppm += self.boron_rate * self.dt
                self.boron_ppm = max(0.0, min(self.boron_ppm, self.params.boron_max_ppm))

            # Update pressurizer (auxiliary state, pre-RK4)
            T_ave_current = (self.state.T_hot + self.state.T_cold) / 2.0
            self.przr_pressure, self.przr_level = pressurizer_update(
                self.przr_pressure, self.przr_level,
                T_ave_current, self._T_ave_prev,
                self.heater_on, self.spray_on,
                self.dt, self.params,
            )
            self._T_ave_prev = T_ave_current

            # Update SCRAM rod positions if active (before physics step)
            self.rod1.update_scram(self.dt)
            self.rod2.update_scram(self.dt)

            # Update sim_context with current sg_heat_fraction and speed scalers
            self.sim_context.sg_heat_fraction = self.sg_heat_fraction
            self.sim_context.xenon_speed = self.xenon_speed
            self.sim_context.samarium_speed = self.samarium_speed
            self.sim_context.boron_ppm = self.boron_ppm

            # Determine sub-step count for stability
            n_sub = self._compute_substeps()
            sub_dt = self.dt / n_sub

            y = self.state.to_vector()
            t = self.state.sim_time

            for _ in range(n_sub):
                y = rk4_step(
                    coupled_derivatives, t, y, sub_dt, self.sim_context
                )
                # Clamp neutron population to positive floor (Pitfall 2)
                y[0] = max(y[0], 1e-15)
                t += sub_dt

            # Update state from final vector
            self.state = ReactorState.from_vector(y, self.state.sim_time + self.dt)
            self.accumulator -= self.dt

    def scram(self) -> None:
        """Trigger emergency SCRAM on both rod groups.

        Initiates gravity-driven rod insertion on both groups.
        Rod positions will update each physics tick via update_scram().
        """
        self.rod1.scram()
        self.rod2.scram()

    def set_time_warp(self, factor: int) -> None:
        """Set simulation speed multiplier.

        Args:
            factor: Time warp factor. Valid values: 1, 10, 100.
        """
        self.time_warp = factor

    def get_power_percent(self) -> float:
        """Return current power as percentage of rated.

        Returns:
            Power percentage (n * 100.0).
        """
        return self.state.n * 100.0

    def get_reactivity_breakdown(self) -> dict[str, float]:
        """Return breakdown of individual reactivity contributions.

        Returns:
            Dict with keys: core, rod1, rod2, doppler, moderator, xenon,
            samarium, boron, total. All values in dk/k.
        """
        T_ave = (self.state.T_hot + self.state.T_cold) / 2.0
        return reactivity_breakdown(
            self.rod1, self.rod2, self.state.T_fuel, T_ave,
            self.state.Xe_135, self.params,
            Sm_149=self.state.Sm_149, boron_ppm=self.boron_ppm,
        )

    def initialize_at_power(self, power_fraction: float) -> None:
        """Reset the simulator to steady-state at the given power level.

        Sets reactor state to thermal and neutronic equilibrium, including
        xenon/iodine, samarium/promethium, and decay heat at equilibrium.
        Adjusts rod positions so that total reactivity is approximately zero
        (rod worth balances core_excess + temperature feedback + xenon + samarium).

        At steady state, rho = 0 requires:
            core_excess + rod_worth + feedback + rho_xenon + rho_samarium = 0
            rod_worth_needed = -(core_excess + feedback + rho_xenon + rho_samarium)

        Strategy: Withdraw rod1 fully (228 steps) providing its full worth
        (8000 pcm). Then set rod2 at the position where total rho ~ 0.
        If rod1 alone over-compensates, pull rod1 back to find optimal position.

        Args:
            power_fraction: Target power level (0.0 to 1.0).
        """
        # Reset state to steady-state thermal equilibrium
        # (steady_state already sets xenon/iodine, samarium, and decay heat at equilibrium)
        self.state = ReactorState.steady_state(power_fraction, self.params)

        # Compute temperature feedback at this power level
        T_ave = (self.state.T_hot + self.state.T_cold) / 2.0
        feedback_fuel = self.params.alpha_fuel * (self.state.T_fuel - self.params.T_fuel_ref)
        feedback_mod = self.params.alpha_mod * (T_ave - self.params.T_cool_ref)
        total_feedback = feedback_fuel + feedback_mod  # negative at power

        # Xenon reactivity at equilibrium
        rho_xenon = xenon_reactivity(self.state.Xe_135, self.params)

        # Samarium reactivity at equilibrium
        rho_samarium = samarium_reactivity(self.state.Sm_149, self.params)

        # Compute equilibrium boron concentration.
        # At equilibrium: core_excess + feedback + rho_xenon + rho_samarium + rho_boron + rod_worth = 0
        # Available rod worth is limited to rod1_total_worth + rod2_total_worth.
        # Strategy: Set boron so that required rod worth is achievable.
        #
        # non_boron_rho = core_excess + total_feedback + rho_xenon + rho_samarium
        # required_worth = -(non_boron_rho + rho_boron)
        # rho_boron = boron_worth_coeff * boron_ppm
        #
        # For rods to achieve equilibrium, we need:
        #   required_worth <= max_rod_worth  (rod1 + rod2)
        #
        # Target: place rods at ~70% of max worth (leaves headroom for operator maneuvering)
        # target_rod_worth = 0.7 * max_rod_worth
        # -(non_boron_rho + boron_worth_coeff * boron_ppm) = target_rod_worth
        # boron_ppm = -(non_boron_rho + target_rod_worth) / boron_worth_coeff
        #
        # Clamp to [0, boron_max_ppm]. If boron_worth_coeff == 0, skip (boron disabled).

        non_boron_rho = self.params.core_excess + total_feedback + rho_xenon + rho_samarium

        if self.params.boron_worth_coeff != 0.0:
            max_rod_worth = self.params.rod1_total_worth + self.params.rod2_total_worth
            # Target 70% rod insertion to leave maneuvering margin
            target_rod_worth = 0.7 * max_rod_worth
            equilibrium_boron_ppm = -(non_boron_rho + target_rod_worth) / self.params.boron_worth_coeff
            self.boron_ppm = max(0.0, min(equilibrium_boron_ppm, self.params.boron_max_ppm))

        # Boron reactivity with computed equilibrium concentration
        rho_boron = self.params.boron_worth_coeff * self.boron_ppm

        # Required total rod worth to achieve rho=0:
        # core_excess + rod_worth + feedback + rho_xenon + rho_samarium + rho_boron = 0
        # rod_worth = -(core_excess + feedback + rho_xenon + rho_samarium + rho_boron)
        required_worth = -(self.params.core_excess + total_feedback + rho_xenon + rho_samarium + rho_boron)

        # Strategy: Use rod1 for coarse positioning, rod2 for fine-tuning.
        # Rod1 (shutdown, 8000 pcm) has ~55 pcm per step at mid-range.
        # Rod2 (regulating, 1000 pcm) provides finer adjustment.
        # First find best rod1 position, then adjust rod2 to minimize residual.
        steps = self.params.rod_steps

        # Find best rod1 position (closest to required_worth from below)
        best_r1 = 0
        best_err = abs(required_worth)
        for pos in range(steps + 1):
            w = integral_worth(pos, steps, self.params.rod1_total_worth)
            err = abs(w - required_worth)
            if err < best_err:
                best_err = err
                best_r1 = pos

        # Now fine-tune with rod2: find combined position minimizing total error
        rod1_worth_at_best = integral_worth(best_r1, steps, self.params.rod1_total_worth)
        remaining = required_worth - rod1_worth_at_best

        best_r2 = 0
        best_combined_err = abs(remaining)
        for pos in range(steps + 1):
            w2 = integral_worth(pos, steps, self.params.rod2_total_worth)
            err = abs(w2 - remaining)
            if err < best_combined_err:
                best_combined_err = err
                best_r2 = pos

        rod1_pos = best_r1
        rod2_pos = best_r2

        self.rod1 = ControlRodGroup(
            name="Group 1 (shutdown)",
            total_steps=self.params.rod_steps,
            total_worth=self.params.rod1_total_worth,
            step_rate=self.params.rod_step_rate,
            scram_time=self.params.scram_time,
            initial_position=rod1_pos,
        )
        self.rod2 = ControlRodGroup(
            name="Group 2 (regulating)",
            total_steps=self.params.rod_steps,
            total_worth=self.params.rod2_total_worth,
            step_rate=self.params.rod_step_rate,
            scram_time=self.params.scram_time,
            initial_position=rod2_pos,
        )

        # Verify equilibrium was achieved
        actual_rod_worth = integral_worth(rod1_pos, steps, self.params.rod1_total_worth) + \
                           integral_worth(rod2_pos, steps, self.params.rod2_total_worth)
        residual_rho = self.params.core_excess + total_feedback + rho_xenon + rho_samarium + rho_boron + actual_rod_worth
        if abs(residual_rho) > 0.005:  # > 500 pcm residual -- something is wrong
            import warnings
            warnings.warn(
                f"initialize_at_power({power_fraction}): could not achieve equilibrium. "
                f"Residual rho = {residual_rho * 1e5:.0f} pcm. "
                f"Boron = {self.boron_ppm:.0f} ppm, rod1 = {rod1_pos}/{steps}, rod2 = {rod2_pos}/{steps}."
            )

        # Reset simulation state
        self.sg_heat_fraction = 1.0
        self.accumulator = 0.0
        self.boron_rate = 0.0

        # Initialize pressurizer at equilibrium for this power level
        T_ave_init = (self.state.T_hot + self.state.T_cold) / 2.0
        self.przr_pressure = self.params.przr_pressure_ref
        self.przr_level = self.params.przr_level_ref + self.params.przr_K_level * (T_ave_init - self.params.przr_T_ave_ref)
        self._T_ave_prev = T_ave_init
        self.heater_on = False
        self.spray_on = False

        # Update sim_context references
        self.sim_context = SimContext(
            params=self.params,
            rod1=self.rod1,
            rod2=self.rod2,
            sg_heat_fraction=self.sg_heat_fraction,
            xenon_speed=self.xenon_speed,
            samarium_speed=self.samarium_speed,
            boron_ppm=self.boron_ppm,
        )

    def restore_state(self, data: dict) -> None:
        """Restore simulator state from a save dict.

        Reinitializes with saved config flags (triggering coefficient zeroing),
        then overwrites all mutable state from the save data. SimContext is
        rebuilt to reference the new rod groups and auxiliary state.

        Args:
            data: Save dict as returned by save_state() or load_from_file().
        """
        # 1. Reconstruct SimConfig from saved flags
        config = SimConfig(
            enable_boron=data.get("enable_boron", True),
            enable_samarium=data.get("enable_samarium", True),
            enable_pressurizer=data.get("enable_pressurizer", True),
            enable_alarms=data.get("enable_alarms", True),
        )

        # 2. Re-initialize with saved config (triggers coefficient zeroing)
        self.__init__(config=config)

        # 3. Restore ReactorState
        self.state = ReactorState(
            n=data["n"],
            precursors=list(data["precursors"]),
            T_fuel=data["T_fuel"],
            T_hot=data["T_hot"],
            T_cold=data["T_cold"],
            I_135=data["I_135"],
            Xe_135=data["Xe_135"],
            decay_groups=list(data["decay_groups"]),
            Pm_149=data.get("Pm_149", 0.0),
            Sm_149=data.get("Sm_149", 0.0),
            sim_time=data.get("sim_time", 0.0),
        )

        # 4. Restore rod group 1 (shutdown)
        self.rod1 = ControlRodGroup(
            name="Group 1 (shutdown)",
            total_steps=self.params.rod_steps,
            total_worth=self.params.rod1_total_worth,
            step_rate=self.params.rod_step_rate,
            scram_time=self.params.scram_time,
            initial_position=data["rod1_position"],
        )
        if data.get("rod1_is_scrammed", False):
            self.rod1.is_scrammed = True
            self.rod1.scram_start_position = data["rod1_scram_start_position"]
            self.rod1.scram_elapsed = data["rod1_scram_elapsed"]

        # Restore rod group 2 (regulating)
        self.rod2 = ControlRodGroup(
            name="Group 2 (regulating)",
            total_steps=self.params.rod_steps,
            total_worth=self.params.rod2_total_worth,
            step_rate=self.params.rod_step_rate,
            scram_time=self.params.scram_time,
            initial_position=data["rod2_position"],
        )
        if data.get("rod2_is_scrammed", False):
            self.rod2.is_scrammed = True
            self.rod2.scram_start_position = data["rod2_scram_start_position"]
            self.rod2.scram_elapsed = data["rod2_scram_elapsed"]

        # 5. Restore auxiliary state
        self.sg_heat_fraction = data["sg_heat_fraction"]
        self.time_warp = data.get("time_warp", 1)
        self.xenon_speed = data.get("xenon_speed", 60.0)
        self.samarium_speed = data.get("samarium_speed", 360.0)
        self.boron_ppm = data.get("boron_ppm", 0.0)
        self.boron_rate = data.get("boron_rate", 0.0)

        # 6. Restore pressurizer state
        self.przr_pressure = data.get("przr_pressure", self.params.przr_pressure_ref)
        self.przr_level = data.get("przr_level", self.params.przr_level_ref)
        self.heater_on = data.get("heater_on", False)
        self.spray_on = data.get("spray_on", False)

        # 7. Recompute derived state
        self._T_ave_prev = (self.state.T_hot + self.state.T_cold) / 2.0
        self.accumulator = 0.0  # Clean start

        # 8. Rebuild SimContext (Pitfall 2 prevention)
        self.sim_context = SimContext(
            params=self.params,
            rod1=self.rod1,
            rod2=self.rod2,
            sg_heat_fraction=self.sg_heat_fraction,
            xenon_speed=self.xenon_speed,
            samarium_speed=self.samarium_speed,
            boron_ppm=self.boron_ppm,
        )

    def set_xenon_speed(self, factor: float) -> None:
        """Set the magic xenon time scaler.

        Compresses xenon/iodine transient timescales without changing
        equilibrium concentrations.

        Args:
            factor: Speed factor (1=real-time, 60=compress ~11hr to ~11min,
                    360=compress ~11hr to ~2min).
        """
        self.xenon_speed = factor

    def get_xenon_worth(self) -> float:
        """Return current xenon reactivity in dk/k.

        Returns:
            rho_xenon in dk/k (always negative or zero).
        """
        return xenon_reactivity(self.state.Xe_135, self.params)

    def get_samarium_worth(self) -> float:
        """Return current samarium reactivity in dk/k.

        Returns:
            rho_samarium in dk/k (always negative or zero).
        """
        return samarium_reactivity(self.state.Sm_149, self.params)

    def set_samarium_speed(self, factor: float) -> None:
        """Set the magic samarium time scaler.

        Compresses samarium/promethium transient timescales without changing
        equilibrium concentrations.

        Args:
            factor: Speed factor (1=real-time, 360=compress ~500hr to ~1.4hr).
        """
        self.samarium_speed = factor

    def borate(self) -> None:
        """Start adding boron (insert negative reactivity)."""
        if self.params.boron_worth_coeff == 0.0:
            return  # Boron disabled via coefficient zeroing
        self.boron_rate = self.params.borate_rate  # positive ppm/s

    def dilute(self) -> None:
        """Start removing boron (insert positive reactivity)."""
        if self.params.boron_worth_coeff == 0.0:
            return  # Boron disabled via coefficient zeroing
        self.boron_rate = -self.params.dilute_rate  # negative ppm/s

    def stop_boron(self) -> None:
        """Stop boron concentration change."""
        self.boron_rate = 0.0

    def toggle_heaters(self) -> bool:
        """Toggle pressurizer heaters on/off.

        Returns:
            New heater state (True = on).
        """
        self.heater_on = not self.heater_on
        return self.heater_on

    def toggle_spray(self) -> bool:
        """Toggle pressurizer spray on/off.

        Returns:
            New spray state (True = on).
        """
        self.spray_on = not self.spray_on
        return self.spray_on

    def get_boron_worth(self) -> float:
        """Return current boron reactivity in dk/k.

        Returns:
            rho_boron in dk/k (typically negative).
        """
        return self.params.boron_worth_coeff * self.boron_ppm

    def get_decay_heat_fraction(self) -> float:
        """Return current decay heat as fraction of rated power.

        Returns:
            Decay heat fraction (dimensionless, ~0.07 at full power equilibrium).
        """
        return total_decay_heat_fraction(self.state.decay_groups, self.params)
