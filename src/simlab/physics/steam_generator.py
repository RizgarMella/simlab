"""Steam generator heat removal model.

Provides a simple lumped-parameter model for primary-to-secondary heat
transfer across the steam generator (SG) tubes. The SG is the primary
heat sink in a PWR, removing thermal energy from the primary coolant
loop to the secondary (steam) side.

Model:
    Q_sg = UA_sg * heat_fraction * (T_hot - T_secondary)

where:
    Q_sg           = heat removal rate (W)
    UA_sg          = overall heat transfer coefficient (W/degC)
    heat_fraction  = fraction of SG active (0.0 to 1.0)
    T_hot          = primary hot leg temperature (degC)
    T_secondary    = secondary side steam temperature (degC), held constant

The SG can only remove heat -- no reverse heat flow is modeled.
If T_hot <= T_secondary, heat removal is zero.

Phase 1: heat_fraction is set programmatically via ReactorParams.
Phase 3: heat_fraction will be connected to the throttle UI control.
"""


def sg_heat_removal(
    T_hot: float,
    T_secondary: float,
    UA_sg: float,
    heat_fraction: float,
) -> float:
    """Compute steam generator heat removal rate.

    This is the primary-to-secondary heat transfer across the SG tubes.
    Heat flows from the primary coolant (hot leg) to the secondary side
    (steam) proportional to the temperature difference.

    Args:
        T_hot: Primary hot leg temperature entering the SG (degC).
        T_secondary: Secondary side steam temperature (degC).
        UA_sg: Overall heat transfer coefficient (W/degC).
        heat_fraction: Fraction of SG heat removal active (0.0 to 1.0).
            0.0 = no removal, 1.0 = full removal.

    Returns:
        Heat removal rate in watts (W). Always >= 0.
    """
    # No reverse heat flow: SG can only remove heat from primary
    if T_hot <= T_secondary:
        return 0.0

    return UA_sg * heat_fraction * (T_hot - T_secondary)
