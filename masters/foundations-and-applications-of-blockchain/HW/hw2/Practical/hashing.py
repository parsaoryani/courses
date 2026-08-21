from __future__ import annotations

import hashlib
import json
from dataclasses import asdict

from models import Block, BlockHeader


def sha256_hex(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def hash_block_header(header: BlockHeader) -> str:
    payload = asdict(header)
    return sha256_hex(canonical_json(payload))


def hash_block(parent_hash: str, body: str, difficulty: float, timestamp_ms: int, nonce: int) -> tuple[str, str]:
    digest = sha256_hex(body)
    header = BlockHeader(
        parent=parent_hash,
        digest=digest,
        difficulty=float(difficulty),
        timestamp=int(timestamp_ms),
        nonce=int(nonce),
    )
    block_hash = hash_block_header(header)
    return block_hash, digest
