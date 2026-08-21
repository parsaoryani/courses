from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class BlockHeader:
    """Represents the header of a block as defined in the protocol."""
    parent: str
    digest: str
    difficulty: float
    timestamp: int  # milliseconds
    nonce: int


@dataclass
class Block:
    """Represents a full block and its simulation metadata."""
    hash: str
    header: BlockHeader
    body: str
    miner_id: str
    height: int
    chain_work: float
    mined_at: float  # seconds, floating time in the simulator
    received_at: dict[str, float] = field(default_factory=dict)

    @property
    def parent(self) -> str:
        return self.header.parent


@dataclass
class MinerState:
    """Tracks the current state and statistics of an individual miner."""
    miner_id: str
    power: float
    active: bool = True
    tip_hash: str = "GENESIS"
    mining_epoch: int = 0
    blocks_mined: int = 0
    main_chain_blocks: int = 0
    orphan_blocks: int = 0


@dataclass
class CanonicalStats:
    """Aggregated statistics for the canonical (longest) chain."""
    average_interval: float
    block_timestamps: list[float]
    difficulties: list[float]
    blocks: list[Block]
    main_chain_tip: str
    total_forks: int
    orphan_counts: dict[str, int]
    canonical_blocks_by_miner: dict[str, int]
