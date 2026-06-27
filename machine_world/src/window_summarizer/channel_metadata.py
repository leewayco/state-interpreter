"""Stable channel metadata — provided once per summary file."""

from __future__ import annotations

from typing import Any

CHANNEL_METADATA: dict[str, dict[str, Any]] = {
    "N": {
        "role": "shaft rotational speed",
        "unit": "rpm",
        "physical_type": "rotational",
        "expected_inertia": "fast",
        "related_channels": ["I", "V_x", "V_y"],
    },
    "I": {
        "role": "drive motor current",
        "unit": "A",
        "physical_type": "electrical_load",
        "expected_inertia": "fast",
        "related_channels": ["N", "IGV_act", "P_d"],
    },
    "P_s": {
        "role": "suction static pressure",
        "unit": "kPa abs",
        "physical_type": "process_pressure",
        "expected_inertia": "medium",
        "related_channels": ["T_s", "P_d", "IGV_act"],
    },
    "P_d": {
        "role": "discharge static pressure",
        "unit": "kPa abs",
        "physical_type": "process_pressure",
        "expected_inertia": "medium",
        "related_channels": ["P_s", "P_is", "IGV_act", "RV", "I"],
    },
    "P_is": {
        "role": "inter-stage pressure",
        "unit": "kPa abs",
        "physical_type": "process_pressure",
        "expected_inertia": "medium",
        "related_channels": ["P_s", "P_d"],
    },
    "T_s": {
        "role": "suction vapor temperature",
        "unit": "°C",
        "physical_type": "thermal",
        "expected_inertia": "slow",
        "related_channels": ["P_s", "RV", "T_d"],
    },
    "T_d": {
        "role": "discharge vapor temperature",
        "unit": "°C",
        "physical_type": "thermal",
        "expected_inertia": "slow",
        "related_channels": ["T_s", "T_oil", "T_brg", "I"],
    },
    "V_x": {
        "role": "radial vibration RMS (X)",
        "unit": "mm/s RMS",
        "physical_type": "vibration",
        "expected_inertia": "fast",
        "related_channels": ["V_y", "N", "T_brg", "T_oil"],
    },
    "V_y": {
        "role": "radial vibration RMS (Y)",
        "unit": "mm/s RMS",
        "physical_type": "vibration",
        "expected_inertia": "fast",
        "related_channels": ["V_x", "N", "T_brg", "T_oil"],
    },
    "Z": {
        "role": "axial rotor position",
        "unit": "µm",
        "physical_type": "displacement",
        "expected_inertia": "medium",
        "related_channels": ["P_is", "P_d"],
    },
    "P_oil": {
        "role": "lube oil supply pressure",
        "unit": "bar",
        "physical_type": "hydraulic",
        "expected_inertia": "fast",
        "related_channels": ["T_oil", "IGV_act", "IGV_cmd"],
    },
    "T_oil": {
        "role": "lube oil supply temperature",
        "unit": "°C",
        "physical_type": "thermal",
        "expected_inertia": "slow",
        "related_channels": ["T_brg", "Q_c", "T_c"],
    },
    "T_brg": {
        "role": "bearing metal temperature",
        "unit": "°C",
        "physical_type": "thermal",
        "expected_inertia": "slow",
        "related_channels": ["T_oil", "Q_c", "V_x", "V_y"],
    },
    "Q_c": {
        "role": "coolant flow rate",
        "unit": "L/min",
        "physical_type": "flow",
        "expected_inertia": "medium",
        "related_channels": ["T_c", "T_oil", "T_brg"],
    },
    "T_c": {
        "role": "coolant supply temperature",
        "unit": "°C",
        "physical_type": "thermal",
        "expected_inertia": "slow",
        "related_channels": ["Q_c", "T_oil"],
    },
    "IGV_cmd": {
        "role": "commanded inlet guide vane position",
        "unit": "%",
        "physical_type": "actuator_command",
        "expected_inertia": "fast",
        "related_channels": ["IGV_act", "I", "P_d"],
    },
    "IGV_act": {
        "role": "actual inlet guide vane position",
        "unit": "%",
        "physical_type": "actuator",
        "expected_inertia": "medium",
        "related_channels": ["IGV_cmd", "I", "P_d", "P_oil"],
    },
    "RV": {
        "role": "anti-surge recycle valve position",
        "unit": "%",
        "physical_type": "actuator",
        "expected_inertia": "medium",
        "related_channels": ["P_d", "P_s", "T_s"],
    },
    "P_seal": {
        "role": "seal-gas differential pressure",
        "unit": "kPa",
        "physical_type": "pressure",
        "expected_inertia": "slow",
        "related_channels": ["T_oil", "T_brg"],
    },
}


def get_channel_metadata() -> dict[str, dict[str, Any]]:
    return dict(CHANNEL_METADATA)
