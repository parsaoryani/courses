"""
Selfish Mining Attack Strategy Implementation.

Based on the seminal paper "Majority is not Enough: Bitcoin Mining is Vulnerable"
by Ittay Eyal and Emin Gün Sirer.

This module implements the attacker's state machine and decision logic for
executing the selfish mining strategy.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class SelfiahMiningState(Enum):
    """State machine for the Selfish Mining attack strategy."""
    NEUTRAL = "neutral"          # Attacker has no advantage
    LEAD = "lead"                # Attacker is ahead
    MATCH = "match"              # Attacker matches honest network (fork)
    IRRELEVANT = "irrelevant"    # Attack has failed


@dataclass
class SelfiahMinerState:
    """
    Tracks the state of a Selfish Mining attacker.
    
    Maintains:
    - The attacker's private branch
    - The public main chain state from the attacker's perspective
    - The current attack state machine
    - Strategy decisions
    """
    miner_id: str
    power: float  # α: attacker's hashing power (e.g., 0.35 for 35%)
    
    # Chain state tracking
    private_chain_length: int = 0    # Length of attacker's private branch ahead of public
    public_chain_length: int = 0     # Length of public chain (from attacker's view)
    
    # State machine
    current_state: SelfiahMiningState = SelfiahMiningState.NEUTRAL
    
    # Statistics
    blocks_mined: int = 0
    blocks_adopted: int = 0           # Blocks that made it to main chain
    blocks_discarded: int = 0         # Private blocks that were orphaned
    strategy_actions: list = field(default_factory=list)
    
    def update_state_on_mined_block(self) -> None:
        """Called when attacker mines a new block."""
        self.private_chain_length += 1
        self.blocks_mined += 1
        self._update_state_machine()
    
    def update_state_on_honest_block(self, honest_lead: int) -> None:
        """
        Called when honest network mines a block.
        
        Args:
            honest_lead: The current lead the honest network has
        """
        self._update_state_machine()
    
    def _update_state_machine(self) -> None:
        """Update the attack state based on current chain positions."""
        if self.private_chain_length == 0:
            self.current_state = SelfiahMiningState.NEUTRAL
        elif self.private_chain_length > 0:
            self.current_state = SelfiahMiningState.LEAD
        else:
            self.current_state = SelfiahMiningState.IRRELEVANT
    
    def should_reveal_block(self, attacker_lead: int, honest_lead: int) -> bool:
        """
        Determine if the attacker should reveal the next block from their private chain.
        
        Strategy from Eyal & Sirer:
        - If attacker is ahead by 1 block: Keep mining privately
        - If attacker is ahead by 2+ blocks: Reveal one to maintain lead
        - If honest network catches up and publishes: Publish competing block immediately
        - If honest network catches up completely: Abandon private blocks
        
        Args:
            attacker_lead: Blocks in attacker's private branch
            honest_lead: Honest network's lead (negative means attacker is ahead)
            
        Returns:
            True if a block should be revealed, False otherwise
        """
        if attacker_lead <= 0:
            return False
        
        # If about to be overtaken, reveal everything
        if honest_lead >= attacker_lead - 1:
            return True
        
        # Otherwise keep one block hidden if ahead
        return attacker_lead > 1
    
    def reset_for_new_round(self) -> None:
        """Reset the attacker state for a new attack round."""
        self.private_chain_length = 0
        self.public_chain_length = 0
        self.current_state = SelfiahMiningState.NEUTRAL
        self.strategy_actions.clear()


def execute_selfish_mining_strategy(
    attacker_blocks_mined: int,
    honest_blocks_mined: int,
    attacker_private_length: int,
) -> dict[str, bool | int]:
    """
    Execute the Selfish Mining strategy decision logic.
    
    Based on the attack state and the current chain situation, decide:
    1. Whether to publish blocks
    2. Which blocks to publish
    
    Args:
        attacker_blocks_mined: Total blocks mined by attacker
        honest_blocks_mined: Total blocks mined by honest network
        attacker_private_length: Length of attacker's secret branch ahead
        
    Returns:
        Dictionary with strategy decisions
    """
    result = {
        "should_publish": False,
        "blocks_to_publish": 0,
        "fork_created": False,
        "strategy_phase": "neutral",
    }
    
    if attacker_private_length == 0:
        result["strategy_phase"] = "neutral"
        return result
    
    if attacker_private_length > 0:
        result["strategy_phase"] = "lead"
        # Core strategy: maintain the lead by publishing strategically
        result["should_publish"] = True
        result["blocks_to_publish"] = max(0, attacker_private_length - 1)
        
        if attacker_private_length > 1:
            result["fork_created"] = True
    
    return result
