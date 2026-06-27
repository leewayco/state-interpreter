"""Internal machine state — Layer 2 (RFC-002). Hidden from the LLM."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from machine_world.types import OperatingMode


@dataclass
class MachineState:
    """Ground-truth physical state of the KORVEX HR-7."""

    sim_time_s: float = 0.0
    operating_mode: OperatingMode = OperatingMode.PRE_LUBE
    recycle_active: bool = False

    # Process / operation
    loop_demand: float = 0.7
    suction_pressure_kpa: float = 146.0
    suction_temperature_c: float = 38.0
    shaft_speed_rpm: float = 0.0
    speed_cmd_rpm: float = 0.0
    discharge_pressure_setpoint_kpa: float = 620.0

    # Aerodynamics
    aero_efficiency: float = 0.88
    fouling_uniform: float = 0.0
    fouling_imbalance: float = 0.0
    stage_split: float = 0.5
    surge_margin: float = 0.75
    surge_oscillation_phase: float = 0.0
    surge_amplitude: float = 0.0
    mass_flow: float = 1.0
    pressure_ratio: float = 4.3
    compression_work: float = 0.5
    discharge_pressure_kpa: float = 620.0
    interstage_pressure_kpa: float = 310.0
    discharge_temperature_c: float = 38.0

    # Rotor / mechanics
    rotor_imbalance: float = 0.0
    coupling_misalignment: float = 0.0
    bearing_wear_de: float = 0.0
    bearing_wear_nde: float = 0.0
    thrust_bearing_wear: float = 0.0
    axial_position_um: float = 0.0
    vib_sync: float = 1.2
    vib_subsync: float = 0.3
    vib_broadband: float = 0.4

    # Lubrication
    oil_quality: float = 1.0
    oil_contamination: float = 0.0
    filter_loading: float = 0.0
    pump_wear: float = 0.0
    oil_temperature_c: float = 25.0
    bearing_temp_de_c: float = 25.0
    bearing_temp_nde_c: float = 25.0
    lube_pressure_bar: float = 0.0
    reservoir_level: float = 1.0

    # Cooling
    cooling_efficiency: float = 1.0
    coolant_flow_lmin: float = 120.0
    coolant_supply_temp_c: float = 22.0
    coolant_return_temp_c: float = 24.0
    interstage_thermal_mass: float = 38.0
    discharge_thermal_mass: float = 38.0

    # Hydraulics / seals
    igv_cmd_pct: float = 0.0
    igv_actual_pct: float = 0.0
    igv_actuator_health: float = 1.0
    igv_lag_s: float = 2.0
    rv_position_pct: float = 0.0
    rv_cmd_pct: float = 0.0
    seal_differential_kpa: float = 34.0

    # Drive
    drive_current_a: float = 0.0

    # Maintenance
    hours_since_last_service: float = 500.0
    maintenance_cooldown_h: float = 0.0

    # Controller integrator
    discharge_pressure_error_integral: float = 0.0

    def copy(self) -> MachineState:
        return MachineState(**asdict(self))

    def ground_truth_dict(self) -> dict[str, Any]:
        """Physical state for evaluation — no diagnostic labels."""
        return {
            "sim_time_s": self.sim_time_s,
            "operating_mode": self.operating_mode.value,
            "recycle_active": self.recycle_active,
            "loop_demand": self.loop_demand,
            "fouling_uniform": self.fouling_uniform,
            "fouling_imbalance": self.fouling_imbalance,
            "bearing_wear_de": self.bearing_wear_de,
            "bearing_wear_nde": self.bearing_wear_nde,
            "thrust_bearing_wear": self.thrust_bearing_wear,
            "oil_quality": self.oil_quality,
            "oil_contamination": self.oil_contamination,
            "cooling_efficiency": self.cooling_efficiency,
            "seal_differential_kpa": self.seal_differential_kpa,
            "igv_actuator_health": self.igv_actuator_health,
            "surge_margin": self.surge_margin,
            "coupling_misalignment": self.coupling_misalignment,
            "rotor_imbalance": self.rotor_imbalance,
            "stage_split": self.stage_split,
            "aero_efficiency": self.aero_efficiency,
            "vib_sync": self.vib_sync,
            "vib_subsync": self.vib_subsync,
            "vib_broadband": self.vib_broadband,
            "bearing_temp_de_c": self.bearing_temp_de_c,
            "bearing_temp_nde_c": self.bearing_temp_nde_c,
            "reservoir_level": self.reservoir_level,
            "coolant_return_temp_c": self.coolant_return_temp_c,
            "speed_cmd_rpm": self.speed_cmd_rpm,
            "speed_cmd_gap_rpm": self.speed_cmd_rpm - self.shaft_speed_rpm,
            "igv_cmd_pct": self.igv_cmd_pct,
            "igv_actual_pct": self.igv_actual_pct,
            "igv_cmd_act_gap_pct": self.igv_cmd_pct - self.igv_actual_pct,
            "hours_since_last_service": self.hours_since_last_service,
        }
