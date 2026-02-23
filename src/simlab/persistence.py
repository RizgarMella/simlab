"""Save and load simulation state to/from JSON files.

Provides four public functions for persistence:
    save_state      - Extract all mutable Simulator fields into a flat dict
    save_to_file    - Write save dict to a timestamped JSON file
    load_from_file  - Read JSON file and apply version migration
    migrate_save    - Fill missing v2 fields with sensible defaults

The save format is a flat JSON dict with a save_version field for forward
compatibility. Version migration handles v1 saves (missing boron, samarium,
pressurizer, alarm config fields) by inserting defaults.

Only mutable simulation state is captured (~35 fields). Constants
(ReactorParams), derived references (SimContext), ephemeral state
(accumulator, _step_accumulator), and transient UI state (AutomationManager,
AlarmSystem, EventLog, Scorer) are intentionally excluded.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


def save_state(sim: Simulator) -> dict:
    """Extract complete simulation state as a serializable dict.

    Captures all ~35 mutable fields from the Simulator, ReactorState,
    two ControlRodGroups, auxiliary state, and SimConfig flags.

    Args:
        sim: Simulator instance to extract state from.

    Returns:
        Flat dict with all mutable state, ready for json.dump().
    """
    state = sim.state
    return {
        # Metadata
        "save_version": 2,
        "save_timestamp": datetime.now().isoformat(),

        # ReactorState (ODE vector + sim_time)
        "n": state.n,
        "precursors": list(state.precursors),
        "T_fuel": state.T_fuel,
        "T_hot": state.T_hot,
        "T_cold": state.T_cold,
        "I_135": state.I_135,
        "Xe_135": state.Xe_135,
        "decay_groups": list(state.decay_groups),
        "Pm_149": state.Pm_149,
        "Sm_149": state.Sm_149,
        "sim_time": state.sim_time,

        # Control rod group 1 (shutdown)
        "rod1_position": sim.rod1.position,
        "rod1_is_scrammed": sim.rod1.is_scrammed,
        "rod1_scram_start_position": sim.rod1.scram_start_position,
        "rod1_scram_elapsed": sim.rod1.scram_elapsed,

        # Control rod group 2 (regulating)
        "rod2_position": sim.rod2.position,
        "rod2_is_scrammed": sim.rod2.is_scrammed,
        "rod2_scram_start_position": sim.rod2.scram_start_position,
        "rod2_scram_elapsed": sim.rod2.scram_elapsed,

        # Auxiliary state
        "sg_heat_fraction": sim.sg_heat_fraction,
        "time_warp": sim.time_warp,
        "xenon_speed": sim.xenon_speed,
        "samarium_speed": sim.samarium_speed,
        "boron_ppm": sim.boron_ppm,
        "boron_rate": sim.boron_rate,

        # Pressurizer auxiliary state
        "przr_pressure": sim.przr_pressure,
        "przr_level": sim.przr_level,
        "heater_on": sim.heater_on,
        "spray_on": sim.spray_on,

        # Config flags (needed to restore coefficient zeroing)
        "enable_boron": sim.config.enable_boron,
        "enable_samarium": sim.config.enable_samarium,
        "enable_pressurizer": sim.config.enable_pressurizer,
        "enable_alarms": sim.config.enable_alarms,
    }


def save_to_file(sim: Simulator, directory: Path | None = None) -> Path:
    """Save simulation state to a timestamped JSON file.

    Generates a filename of the form ``simlab_YYYYMMDD_HHMMSS.json``
    and writes the save dict with ``json.dump(data, f, indent=2)``.

    Args:
        sim: Simulator instance to save.
        directory: Directory to write the file in. Defaults to cwd.

    Returns:
        Path to the created save file.
    """
    data = save_state(sim)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"simlab_{timestamp}.json"
    filepath = (directory or Path.cwd()) / filename
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
    return filepath


def load_from_file(filepath: Path) -> dict:
    """Load save data from a JSON file with version migration.

    Reads the JSON file, applies ``migrate_save()`` to fill any missing
    v2 fields, and returns the migrated dict. Callers handle
    ``FileNotFoundError`` and ``json.JSONDecodeError``.

    Args:
        filepath: Path to the save file.

    Returns:
        Migrated save dict with all current fields present.

    Raises:
        FileNotFoundError: If the file does not exist.
        json.JSONDecodeError: If the file is not valid JSON.
    """
    with open(filepath) as f:
        data = json.load(f)
    return migrate_save(data)


def migrate_save(data: dict) -> dict:
    """Apply version migration to a save dict.

    Checks ``data["save_version"]`` (defaulting to 1 if absent) and
    applies sequential migrations to bring the data up to the current
    version. Uses ``dict.setdefault()`` so existing values are preserved.

    v1 -> v2 migration adds: samarium fields (Pm_149, Sm_149),
    boron fields (boron_ppm, boron_rate), pressurizer fields
    (przr_pressure, przr_level, heater_on, spray_on), config flags
    (enable_boron, enable_samarium, enable_pressurizer, enable_alarms),
    and speed scalers (xenon_speed, samarium_speed).

    Args:
        data: Raw save dict from JSON.

    Returns:
        Migrated save dict with all current fields present.
    """
    version = data.get("save_version", 1)

    if version < 2:
        # v1 -> v2: add samarium, boron, pressurizer, alarm config
        data.setdefault("Pm_149", 0.0)
        data.setdefault("Sm_149", 0.0)
        data.setdefault("boron_ppm", 0.0)
        data.setdefault("boron_rate", 0.0)
        data.setdefault("przr_pressure", 2235.0)
        data.setdefault("przr_level", 60.0)
        data.setdefault("heater_on", False)
        data.setdefault("spray_on", False)
        data.setdefault("enable_boron", True)
        data.setdefault("enable_samarium", True)
        data.setdefault("enable_pressurizer", True)
        data.setdefault("enable_alarms", True)
        data.setdefault("xenon_speed", 60.0)
        data.setdefault("samarium_speed", 360.0)
        data["save_version"] = 2

    return data
