# Pitfalls — SimLab PWR Simulator

Common mistakes, failure modes, and traps specific to building a command-line point kinetics PWR simulator. Each pitfall includes warning signs, prevention strategy, and the phase where it should be addressed.

---

## P1: Numerical Instability in Point Kinetics (Stiff ODE Problem)

**The mistake**: Using a naive explicit Euler or RK4 integrator for the point kinetics equations without recognizing that they are a classic stiff ODE system. The prompt neutron lifetime (~10^-5 seconds) is 6+ orders of magnitude shorter than the delayed neutron precursor half-lives (~0.2-55 seconds). Explicit methods require absurdly small time steps to stay stable, or blow up entirely when reactivity approaches prompt critical.

**Warning signs**:
- Neutron population oscillates wildly or goes negative during rod movements
- Simulation "explodes" (NaN or Inf values) when reactivity insertion rate is even moderately fast
- Requiring dt < 10^-5 s to get stable results (making real-time simulation impossible)
- Results differ dramatically when time step is halved

**Prevention strategy**:
- Use an implicit or semi-implicit solver. Python's `scipy.integrate.solve_ivp` with the `'Radau'` or `'BDF'` method handles stiff systems well
- Alternatively, implement the **prompt jump approximation** (PJA): assume prompt neutrons equilibrate instantly, solve only for precursor concentrations and compute power from them. This eliminates the stiff fast timescale entirely and is standard for training simulators
- If using PJA, validate against a full stiff solver for step insertions of 0.1-0.5 beta to ensure agreement
- Set a maximum reactivity insertion rate per time step — never allow rho to jump by more than ~0.1 beta in a single step

**Phase**: Core architecture / neutronics engine (Phase 1). This is foundational — getting the integrator wrong poisons everything downstream.

---

## P2: Getting the Xe-135 / I-135 Coupling Wrong

**The mistake**: Implementing xenon dynamics with incorrect coupling between iodine-135 and xenon-135, or getting the production/destruction terms wrong. The Xe-135 concentration depends on: (1) production from I-135 decay, (2) direct fission yield, (3) radioactive decay of Xe-135, and (4) neutron absorption by Xe-135. Omitting any term, or getting the signs/coefficients wrong, produces qualitatively wrong behavior.

**Warning signs**:
- Xenon peaks immediately after shutdown instead of after ~8-11 hours (real time)
- Xenon never overshoots equilibrium after a power reduction
- Xenon equilibrium concentration doesn't scale approximately linearly with power
- Reactor can easily restart 2-3 hours after shutdown (the "xenon dead time" should prevent this — see P3)
- I-135 and Xe-135 reach the same steady-state concentration (they shouldn't — Xe equilibrium is much lower because of neutron absorption)

**Prevention strategy**:
- Implement the standard two-equation system explicitly:
  - dI/dt = gamma_I * Sigma_f * phi - lambda_I * I
  - dX/dt = gamma_X * Sigma_f * phi + lambda_I * I - lambda_X * X - sigma_a_X * phi * X
- Validate equilibrium values analytically: at steady state, set derivatives to zero and verify the code matches the closed-form solution
- Test the canonical "trip from full power" scenario: xenon should peak at roughly 2-3x equilibrium value at ~8-11 hours post-trip, then decay back over ~72 hours
- The "magic xenon" time scaler must scale lambda_I, lambda_X, and the fission rate coupling consistently — do not scale only one term

**Phase**: Neutronics engine (Phase 1-2). Must be validated before xenon scenarios can work.

---

## P3: The Xenon Dead Time Trap

**The mistake**: Not implementing or testing the "xenon dead time" — the period after a reactor trip/shutdown where xenon-135 builds up (from I-135 decay) to a level where available rod worth cannot overcome the negative reactivity. The reactor literally cannot restart for ~24-36 hours (real time) until xenon decays. Simulators that skip this rob operators of one of the most important operational constraints in PWR operation.

**Warning signs**:
- Reactor can restart at any time after shutdown with no difficulty
- No scenario exists where the operator is "stuck" waiting for xenon to decay
- Total control rod worth exceeds xenon peak reactivity (rod worth is unrealistically large)
- Xenon reactivity magnitude never exceeds ~2-3% delta-k (it should for a typical PWR at full power)

**Prevention strategy**:
- Ensure total rod worth is realistically bounded: typical PWR total rod worth is ~8-10% delta-k, and xenon peak after full-power trip can reach ~3-4% delta-k negative reactivity. With temperature defect and other effects, the restart margin can go negative
- After implementing rods + xenon, explicitly test: trip from 100% power, wait for xenon peak, attempt restart. If it succeeds easily, something is wrong
- With the "magic xenon" time scaler, the dead time compresses proportionally — document this so operators understand why they can/can't restart

**Phase**: Integration testing (Phase 2-3). Requires both rod worth and xenon to be implemented and tuned.

---

## P4: Wrong Sign or Magnitude of Temperature Feedback

**The mistake**: Implementing temperature reactivity feedback with the wrong sign, wrong magnitude, or applying it at the wrong point. In a PWR, the moderator temperature coefficient (MTC) is negative (hotter water = less moderation = less reactivity). The fuel temperature coefficient (Doppler) is also negative. Getting the sign wrong makes the reactor inherently unstable instead of self-regulating. Getting the magnitude wrong makes it either too sluggish (operator inputs feel dead) or too twitchy (impossible to control).

**Warning signs**:
- Reactor power increases cause temperature to rise, which causes power to rise further (positive feedback runaway) — sign is wrong
- Small rod movements cause enormous power swings — magnitude too large
- Temperature changes of 50+ degrees have negligible effect on reactivity — magnitude too small
- Reactor self-regulates so aggressively that the operator cannot change power level — overdamped
- Power oscillates around the setpoint with growing amplitude — sign or coupling error

**Prevention strategy**:
- Use realistic coefficient ranges: MTC typically -5 to -50 pcm/degF (-10 to -90 pcm/degC) depending on boron concentration and burnup. Since this sim has no boron, use a mid-range value around -20 to -40 pcm/degC
- Doppler coefficient: typically -1 to -3 pcm/degC (fuel temperature)
- Apply MTC to the average moderator temperature (average of hot leg and cold leg), not the peak
- Apply Doppler to fuel temperature, not coolant temperature
- Test: insert a small positive reactivity step, verify power rises then self-limits as temperature increases. The new equilibrium power should be higher than before, at a slightly higher temperature

**Phase**: Thermal-hydraulic coupling (Phase 2). Must be correct before any meaningful operation scenarios work.

---

## P5: Time Step Issues — Too Large or Too Small

**The mistake**: Choosing a fixed time step that is either too large (causes numerical instability or misses fast transients) or too small (simulation cannot run in real-time, or at higher time warp speeds the physics can't keep up). This project requires real-time simulation at 1x, 10x, and 100x warp, which means the physics loop must complete in wall-clock time while maintaining accuracy.

**Warning signs**:
- At 100x warp, the simulation lags behind real time (physics can't keep up)
- At 1x, the display updates feel jerky or choppy
- Rod movements at high warp produce different results than the same movement at 1x
- Energy is not conserved — total heat generated doesn't match integral of power over time
- Prompt jump / scram transients are "missed" because the step straddles the event

**Prevention strategy**:
- Use an adaptive time step or sub-stepping: the physics engine runs with a fixed internal dt (e.g., 10-50 ms of sim-time), and the outer loop calls it multiple times per frame at high warp. At 100x warp with 50ms internal steps, that's 2000 physics steps per wall-second — feasible in Python for this equation count
- If using `scipy.integrate.solve_ivp`, let the solver choose its own internal steps and just query the solution at display intervals
- Never tie the physics time step to the display refresh rate — decouple them
- Test conservation: run at 1x and 100x, compare integrated energy for the same scenario — they should match within 0.1%

**Phase**: Core architecture (Phase 1). The simulation loop structure must be designed with this in mind from the start.

---

## P6: Terminal UI Blocking the Simulation Loop

**The mistake**: Using blocking input calls (like Python's `input()` or blocking `getch()`) that freeze the simulation while waiting for operator input. The reactor must keep running even when the operator does nothing — temperatures evolve, xenon builds up, precursors decay. A blocking input call means the reactor "pauses" whenever no key is pressed, destroying the real-time feel.

**Warning signs**:
- Reactor state only updates when a key is pressed
- Xenon and temperature stop evolving during operator inaction
- No visible change on screen between keystrokes
- The "time warp" feature effectively doesn't work because sim is paused between inputs

**Prevention strategy**:
- Use non-blocking keyboard input: `msvcrt.kbhit()` on Windows, `select.select()` on Unix, or a library like `blessed`/`curses` that provides non-blocking `inkey()`
- Architecture: main loop should be `poll_input() -> update_physics(dt) -> render_display()` — never block
- Consider a separate thread for input if the library makes non-blocking awkward, but be careful with Python's GIL — the physics loop is CPU-bound
- `blessed` library's `Terminal.inkey(timeout=0)` is a good cross-platform approach that matches the project's likely dependency

**Phase**: Core architecture / UI layer (Phase 1). Must be designed non-blocking from the start — retrofitting is painful.

---

## P7: Control Rod Worth That Makes the Reactor Uncontrollable

**The mistake**: Using flat (uniform) rod worth curves instead of realistic differential worth curves. Real control rods have low worth at the top and bottom of the core (less flux at the edges) and high worth in the middle. A flat worth curve means every inch of rod movement has equal effect, which is unrealistic and removes the operational nuance of rod positioning. Conversely, if total worth is too high, single rod steps make the reactor jump wildly. If too low, the operator can never achieve criticality.

**Warning signs**:
- Rod withdrawal from fully inserted to halfway has the same reactivity effect as halfway to fully withdrawn — flat worth
- Single rod step changes produce reactivity swings larger than beta (~650 pcm) — way too much per step
- Rods must be withdrawn 90%+ before the reactor even approaches criticality — worth too low or source term too small
- Group 2 rods (fine control) have the same per-step worth as Group 1 — defeats the purpose of two groups

**Prevention strategy**:
- Implement a differential rod worth curve: typically a bell/cosine shape. The integral worth curve should be an S-shape (sigmoid-like)
- Typical values: total Group 1 worth ~5-7% delta-k, total Group 2 worth ~1-2% delta-k
- Divide each group into ~200-250 discrete steps. At peak differential worth (mid-core), each step might be ~30-40 pcm for Group 1, ~10 pcm for Group 2
- Test: withdraw Group 1 from fully inserted. Reactivity should increase slowly at first, accelerate through the middle, then slow again near full withdrawal. Criticality should be achieved somewhere in the upper half of Group 1 travel (depending on temperature state)

**Phase**: Neutronics / reactivity model (Phase 1-2). Must be tuned before control scenarios work.

---

## P8: Decay Heat That Doesn't Match Shutdown Behavior

**The mistake**: Either omitting decay heat entirely, or implementing it as a simple exponential that doesn't capture the multi-group nature of fission product decay. Without decay heat, the reactor cools instantly on shutdown — completely unrealistic. With a single-exponential model, the initial high decay heat (6-7% of full power at t=0) drops too fast or too slow.

**Warning signs**:
- Fuel and coolant temperatures drop to cold-leg inlet temperature within seconds of a scram — no decay heat
- Decay heat at 1 hour post-shutdown is less than 1% of full power (should be ~1.5-2%)
- Decay heat at 1 second post-shutdown is the same as at 1 hour — single constant, not time-dependent
- Decay heat fraction doesn't increase with operating history duration

**Prevention strategy**:
- Use the ANS 5.1-2014 standard decay heat approximation or a simplified multi-group version. A practical approach: sum of ~11 exponential terms (the Todreas/Kazimi or El-Wakil approximation) that covers timescales from 1 second to 10^6 seconds
- Simpler acceptable alternative for a training sim: 3-5 exponential groups that capture the fast (seconds), medium (minutes-hours), and slow (days) components
- At minimum, decay heat at t=0 should be ~6.5% of operating power, dropping to ~1.5% at 1 hour, ~0.4% at 1 day
- Track operating history — decay heat after 10 minutes of operation should be lower than after 1 year of operation (though for simplicity, assuming infinite operation is acceptable as a conservative bound)
- With the time warp feature, ensure decay heat calculation uses sim-time, not wall-clock time

**Phase**: Thermal model (Phase 2). Must be implemented before shutdown/scram scenarios are meaningful.

---

## P9: Negative Period Scram Logic Errors

**The mistake**: Implementing reactor period calculation incorrectly, leading to either false scrams (tripping when the reactor is actually stable) or missed scrams (not tripping during genuine prompt-critical excursions). Period = n / (dn/dt); when dn/dt is negative the period is negative, and a scram should trigger if the positive period drops below ~5-10 seconds (depending on the simulator's configured limits).

**Warning signs**:
- Reactor scrams during normal steady-state operation (noise in dn/dt causes spurious short periods)
- Reactor does not scram when reactivity exceeds prompt critical — missing the most dangerous condition
- Period reads as infinity or NaN at steady state (division by zero in dn/dt when it's truly zero)
- Period fluctuates wildly between +/- large values during slow transients

**Prevention strategy**:
- Smooth the period calculation: use a rolling average of dn/dt over several time steps, or compute period from log-power: period = 1 / (d(ln n)/dt)
- Define scram setpoints clearly: positive period < 5s (too fast a power increase), power > 110% rated, fuel temperature > limit
- At steady state, period should read as infinity (or display "INFINITE" / "STABLE"), not oscillate
- Implement a brief time delay or confirmation logic — require the short period condition to persist for 2-3 consecutive evaluations before triggering scram, to avoid noise-induced trips
- Test: insert $0.50 reactivity step from full power. Period should drop, stabilize, and not scram. Insert $0.90 reactivity — should scram on short period before reaching prompt critical

**Phase**: Protection system / scram logic (Phase 2-3). Requires working neutronics and period calculation.

---

## P10: Subcritical Multiplication and Source Term Errors

**The mistake**: Omitting the fixed neutron source or implementing subcritical multiplication incorrectly, making reactor startup unrealistic. Without a source, the neutron population in a subcritical reactor is zero, and there's nothing to multiply as rods are withdrawn. The operator would see zero counts until suddenly going critical — no gradual count rate increase, no 1/M plot, no approach-to-critical monitoring. This removes the most educational part of startup.

**Warning signs**:
- Neutron count rate is zero or constant regardless of rod position when subcritical
- Withdrawing rods from k=0.95 to k=0.99 doesn't noticeably change count rate (should increase 5x due to subcritical multiplication: n = S / (1-k))
- Count rate jumps discontinuously from near-zero to very high at criticality — no gradual approach
- 1/M plot (inverse multiplication) is not linear or doesn't extrapolate to zero at critical rod height

**Prevention strategy**:
- Include a constant neutron source term S in the point kinetics equations: dn/dt = ... + S
- Typical source strength: choose S so that the source-range detector reads ~1-10 counts/sec when all rods are fully inserted (k_eff ~ 0.90-0.95)
- Subcritical multiplication: at steady state in subcritical, n = S / (1 - k_eff). Verify this relationship holds in the simulation
- As k approaches 1.0, the count rate should diverge (go to infinity) — but in practice it transitions smoothly to the power range as delayed neutrons take over the dynamics
- Test: withdraw rods in steps, log count rate at each step. Plot 1/M vs rod position — it should be approximately linear and extrapolate to zero at the critical position

**Phase**: Neutronics engine (Phase 1). Must be in from the start for realistic startup.

---

## P11: Heat Transfer Model That Violates Energy Conservation

**The mistake**: Implementing the fuel-to-coolant and primary-to-secondary heat transfer as instantaneous or with mismatched capacitances, leading to energy creation or destruction. Common errors: setting coolant outlet temperature directly from power without accounting for thermal capacitance (mass * specific heat), or having the steam generator remove more/less heat than the fuel generates at steady state.

**Warning signs**:
- Coolant temperature responds instantly to power changes — no thermal lag
- At steady state, T_hot - T_cold doesn't match Q / (m_dot * c_p) — energy not balanced
- Steam generator removes heat at a different rate than the core generates it, causing temperatures to drift endlessly
- Fuel temperature and coolant temperature are always identical (no fuel-to-clad-to-coolant resistance)
- After reaching steady state at constant power, temperatures continue to creep up or down slowly

**Prevention strategy**:
- Use lumped-parameter thermal models with explicit capacitances:
  - dT_fuel/dt = (P_fission - Q_fuel_to_coolant) / C_fuel
  - dT_coolant/dt = (Q_fuel_to_coolant - Q_SG_removal) / C_coolant + (T_cold - T_hot) * m_dot * c_p effects
- At steady state, all Q terms must balance: P_fission = Q_fuel_to_coolant = Q_SG_removal. Verify this analytically and in testing
- Include thermal lag: fuel temperature should respond to power changes in ~1-5 seconds (fuel time constant), coolant in ~5-20 seconds (transport delay)
- Test energy conservation: integrate power and heat removal over a transient — they should agree over any complete cycle

**Phase**: Thermal-hydraulic model (Phase 2). Must be verified before coupling to reactivity feedback.

---

## P12: Time Warp Inconsistencies

**The mistake**: Implementing time warp by changing the physics dt rather than by running more physics steps per wall-clock second. If you just multiply dt by the warp factor, you lose accuracy and may cross stability boundaries. Also, forgetting to warp all coupled systems consistently — e.g., warping xenon decay but not heat transfer, leading to physically inconsistent states.

**Warning signs**:
- Results at 100x warp differ from results at 1x for the same scenario
- Simulation becomes unstable at high warp factors
- Xenon evolves at warp speed but temperatures don't (or vice versa)
- The "magic xenon" scaler and the time warp interact in confusing ways (double-scaling xenon time constants)

**Prevention strategy**:
- Time warp = number of physics steps per render frame, NOT a multiplier on dt. Physics dt stays constant (e.g., 50ms sim-time), but at 100x you run 100 steps between each display update
- The "magic xenon" time scaler is SEPARATE from time warp — it modifies the xenon/iodine decay constants within the physics equations themselves, while time warp just runs the physics faster
- Document clearly: "Time warp speeds up everything equally. Xenon scaler speeds up only xenon/iodine dynamics relative to everything else."
- Test: run a 1-hour scenario at 1x (waiting 1 hour) and at 100x (waiting 36 seconds). Final state should be identical within numerical precision

**Phase**: Core architecture (Phase 1) for warp; integration testing (Phase 3) for consistency validation.

---

## P13: Display Update Rate vs Physics Rate Confusion

**The mistake**: Tying the display refresh rate to the physics update rate, so that either (a) the display updates thousands of times per second (unreadable, wastes CPU on rendering) or (b) the physics only updates at display framerate (too coarse for accuracy). The ASCII bar gauges need to update ~4-10 times per second for smooth visual feedback, but the physics may need 20-1000+ updates per second at high warp.

**Warning signs**:
- Terminal flickers badly (updating too fast)
- Display shows every intermediate physics state, making values unreadable
- Physics accuracy depends on the terminal's rendering speed
- CPU usage is dominated by rendering, not physics

**Prevention strategy**:
- Separate physics clock from display clock. Physics runs in an inner loop; display renders at a fixed wall-clock interval (e.g., every 100-250ms)
- Display reads the latest physics state and renders it — it doesn't drive the physics
- At high warp, the display just shows the latest state of potentially hundreds of physics steps
- Use `time.monotonic()` or `time.perf_counter()` for precise wall-clock timing of both loops

**Phase**: Core architecture (Phase 1). The loop structure must be designed this way from the start.

---

## P14: Unrealistic Detector Range Transitions

**The mistake**: Having source range, intermediate range, and power range detectors all active simultaneously, or having discontinuous jumps between ranges. Real PWR instrumentation has overlapping ranges with specific transition points. More importantly, detectors saturate — the source range detector is useless above a certain neutron flux level.

**Warning signs**:
- Source range detector shows meaningful readings at 50% power (should be saturated/off)
- Power range detector shows readings during initial approach to critical (flux is too low)
- Switching between ranges produces a visible discontinuity in displayed values
- All three ranges are just the same number displayed on different scales

**Prevention strategy**:
- Define flux ranges: Source range (~1 to ~10^5 cps), Intermediate range (~10^3 to ~10^10 — often displayed as amps or decades), Power range (1-120% rated power)
- Overlap ranges by 1-2 decades for smooth transition
- Source range should saturate and display "SATURATED" or "OFF" above ~10% of intermediate range
- Log scale for source and intermediate range, linear for power range
- During startup, the operator should see source range count rate climbing, then switch attention to intermediate range, then to power range — this progression is a key part of the educational experience

**Phase**: UI / Display (Phase 2-3). Can be implemented after neutronics are working.

---

## Summary Table

| # | Pitfall | Severity | Phase |
|---|---------|----------|-------|
| P1 | Stiff ODE instability | Critical | Phase 1 |
| P2 | Xe-135/I-135 coupling errors | Critical | Phase 1-2 |
| P3 | Xenon dead time not modeled | High | Phase 2-3 |
| P4 | Wrong temperature feedback | Critical | Phase 2 |
| P5 | Time step sizing | High | Phase 1 |
| P6 | Blocking UI input | Critical | Phase 1 |
| P7 | Unrealistic rod worth | High | Phase 1-2 |
| P8 | Bad decay heat model | Medium | Phase 2 |
| P9 | Period scram logic errors | Medium | Phase 2-3 |
| P10 | Missing subcritical source | High | Phase 1 |
| P11 | Heat transfer energy imbalance | High | Phase 2 |
| P12 | Time warp inconsistencies | High | Phase 1/3 |
| P13 | Display/physics rate coupling | Medium | Phase 1 |
| P14 | Unrealistic detector ranges | Low | Phase 2-3 |

---
*Generated: 2026-02-21 | Source: Domain expertise in reactor physics and numerical simulation*
