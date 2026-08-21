from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DifficultyController:
    """
    Manages the difficulty adjustment algorithm for the simulated blockchain.
    Designed to be purely stateless to prevent cross-miner state pollution.
    """
    initial_difficulty: float = 1.0
    target_block_interval: float = 1.0
    retarget_window: int = 3
    min_difficulty: float = 1e-6
    max_difficulty: float = 1e6

    def calculate_next_difficulty(
        self, 
        parent_height: int, 
        parent_difficulty: float, 
        chain_timestamps: list[float]
    ) -> float:
        """
        Calculates the difficulty for the *next* block purely based on the parent's chain history.

        Args:
            parent_height: The height of the parent block (Genesis is height 0).
            parent_difficulty: The difficulty of the parent block.
            chain_timestamps: A chronological list of timestamps for the chain ending at the parent block.

        Returns:
            The calculated difficulty for the new block.
        """
        next_height = parent_height + 1

        # Check if the next block falls on a retarget boundary
        if next_height % self.retarget_window != 0:
            return parent_difficulty

        # Need at least 2 timestamps to calculate a time span
        if len(chain_timestamps) < 2:
            return parent_difficulty

        # Calculate how many timestamps we can actually use. 
        # To measure N blocks, we need N+1 timestamps.
        # If we are at the first retarget, we might have fewer timestamps than the full window.
        num_timestamps_to_use = min(len(chain_timestamps), self.retarget_window + 1)
        window = chain_timestamps[-num_timestamps_to_use:]
        
        # Calculate actual time taken (prevent division by zero)
        actual_span = max(window[-1] - window[0], 1e-9)
        
        # Calculate target time based on the ACTUAL number of intervals in our window
        intervals = len(window) - 1
        target_span = self.target_block_interval * intervals

        # Calculate adjustment factor: target time / actual time
        factor = target_span / actual_span
        
        # Apply damping to prevent extreme fluctuations (Bitcoin standard is x4 or /4)
        factor = max(0.25, min(4.0, factor))
        
        # Calculate and clamp new difficulty
        new_difficulty = parent_difficulty * factor
        new_difficulty = max(self.min_difficulty, min(self.max_difficulty, new_difficulty))
        
        return float(new_difficulty)
