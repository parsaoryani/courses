from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class MiningConfig:
    initial_difficulty: float = 1.0
    target_block_interval: float = 1.0
    retarget_window: int = 3
    max_difficulty: float = 1e6
    min_difficulty: float = 1e-6


@dataclass(frozen=True)
class PartAConfig:
    target_height: int = 30


@dataclass(frozen=True)
class PartBConfig:
    target_height: int = 30
    miner_add_interval: float = 5.0
    miner_remove_interval: float = 5.0


@dataclass(frozen=True)
class PartCConfig:
    target_height: int = 40
    fast_power: float = 3.0
    slow_power: float = 1.0


@dataclass(frozen=True)
class PartDConfig:
    target_height: int = 40
    delays: tuple[float, ...] = (0.5, 1.0, 2.0)
    fast_power: float = 3.0
    slow_power: float = 1.0


@dataclass(frozen=True)
class MinerTemplate:
    power: float = 1.0


@dataclass(frozen=True)
class SimulationConfig:
    mining: MiningConfig = field(default_factory=MiningConfig)
    part_a: PartAConfig = field(default_factory=PartAConfig)
    part_b: PartBConfig = field(default_factory=PartBConfig)
    part_c: PartCConfig = field(default_factory=PartCConfig)
    part_d: PartDConfig = field(default_factory=PartDConfig)
    miner_template: MinerTemplate = field(default_factory=MinerTemplate)
