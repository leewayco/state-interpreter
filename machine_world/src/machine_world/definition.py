"""Load Layer 1 machine definition from YAML."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


DEFAULT_DEFINITION_PATH = (
    Path(__file__).resolve().parents[2] / "definitions" / "korvex_hr7.yaml"
)


@dataclass(frozen=True)
class MachineDefinition:
    """Parsed machine definition — constants and nominals."""

    raw: dict[str, Any]

    @property
    def nominals(self) -> dict[str, Any]:
        return self.raw["nominals"]

    @property
    def limits(self) -> dict[str, Any]:
        return self.raw["limits"]

    @property
    def simulation(self) -> dict[str, Any]:
        return self.raw["simulation"]

    @property
    def thermal(self) -> dict[str, Any]:
        return self.raw["thermal"]

    @property
    def actuators(self) -> dict[str, Any]:
        return self.raw["actuators"]

    @property
    def degradation(self) -> dict[str, Any]:
        return self.raw["degradation"]

    @property
    def cascades(self) -> dict[str, Any]:
        return self.raw["cascades"]

    @property
    def controller(self) -> dict[str, Any]:
        return self.raw["controller"]

    @property
    def sensors(self) -> dict[str, Any]:
        return self.raw["sensors"]

    @property
    def aerodynamics(self) -> dict[str, Any]:
        return self.raw["aerodynamics"]

    @property
    def mechanics(self) -> dict[str, Any]:
        return self.raw["mechanics"]

    @property
    def lubrication(self) -> dict[str, Any]:
        return self.raw["lubrication"]

    @property
    def cooling(self) -> dict[str, Any]:
        return self.raw["cooling"]

    def get(self, *keys: str, default: Any = None) -> Any:
        node: Any = self.raw
        for key in keys:
            if not isinstance(node, dict) or key not in node:
                return default
            node = node[key]
        return node


def load_definition(path: Path | None = None) -> MachineDefinition:
    definition_path = path or DEFAULT_DEFINITION_PATH
    with definition_path.open(encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return MachineDefinition(raw=raw)
