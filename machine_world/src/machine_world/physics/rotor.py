"""Rotor mechanics — vibration components and axial position."""

from __future__ import annotations

import math

from machine_world.definition import MachineDefinition
from machine_world.state import MachineState
from machine_world.types import OperatingMode


def update_rotor(state: MachineState, definition: MachineDefinition, dt: float) -> None:
    """Compute vibration components and axial position from mechanical state."""
    mech = definition.mechanics
    nom = definition.nominals
    mode = state.operating_mode

    if mode in (OperatingMode.PRE_LUBE, OperatingMode.SHUTDOWN) or state.shaft_speed_rpm < 100:
        state.vib_sync = mech["base_vib_sync"] * 0.3
        state.vib_subsync = mech["base_vib_subsync"] * 0.3
        state.vib_broadband = mech["base_vib_broadband"] * 0.3
        return

    speed_norm = state.shaft_speed_rpm / nom["shaft_speed_rpm"]

    # Rotor imbalance from fouling asymmetry + coupling
    state.rotor_imbalance = min(
        1.0,
        state.fouling_imbalance * 0.8 + state.coupling_misalignment * 0.6,
    )

    sync = (
        mech["base_vib_sync"]
        + mech["imbalance_vib_gain"] * state.rotor_imbalance * speed_norm
        + state.fouling_uniform * 0.8
    )

    # Bearing wear → sub-synchronous (manual 7.2)
    bearing_wear_max = max(state.bearing_wear_de, state.bearing_wear_nde)
    oil_film = state.oil_quality * (1.0 - bearing_wear_max * 0.5)
    lube = definition.lubrication
    subsync = (
        mech["base_vib_subsync"]
        + mech["bearing_subsync_gain"] * bearing_wear_max
        + (1.0 - oil_film) * lube["oil_film_quality_factor"] * 2.0
    )

    broadband = (
        mech["base_vib_broadband"]
        + state.coupling_misalignment * mech["misalignment_vib_gain"]
        + (1.0 - state.oil_quality) * 0.5
    )

    if state.surge_amplitude > 0.01:
        sync += state.surge_amplitude * mech["surge_vib_gain"] * (
            1.0 + math.sin(state.surge_oscillation_phase)
        )

    # Startup resonance peak
    if mode == OperatingMode.STARTUP:
        sync *= 1.0 + 2.0 * math.exp(-state.sim_time_s / 30.0)

    state.vib_sync = sync
    state.vib_subsync = subsync
    state.vib_broadband = broadband

    # Axial position from stage balance and thrust bearing wear
    stage_offset = (state.stage_split - 0.5) * mech["axial_stage_gain"]
    thrust_offset = state.thrust_bearing_wear * mech["axial_thrust_wear_gain"]
    target_z = nom["axial_position_um"] + stage_offset + thrust_offset

    if state.surge_amplitude > 0.01:
        target_z += state.surge_amplitude * 10.0 * math.sin(state.surge_oscillation_phase * 1.3)

    alpha = min(1.0, dt / 30.0)
    state.axial_position_um = state.axial_position_um + alpha * (target_z - state.axial_position_um)
