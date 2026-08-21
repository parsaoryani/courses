"""
Hash-Power Catch-up Calculator (Absorbing Markov Chain / DP)
Calculates the required hash rate (alpha) to overcome a deficit 
before a specific deadline.
"""

def calculate_catchup_prob(alpha, starting_deficit=10, max_honest_blocks=30):
    max_possible_deficit = starting_deficit + max_honest_blocks
    
    # Initialize DP table with zeros
    P = [[0.0 for _ in range(max_possible_deficit + 2)] for _ in range(max_honest_blocks + 1)]
    
    # Base Case 1: If h == 30, the deadline is reached. 
    # Probability of winning is 0.0 for all d > 0 (already 0.0 from initialization).
    # Base Case 2: If d <= 0, the attacker caught up. We handle this implicitly 
    # by ensuring 'd' never drops below 1 in our DP logic.

    # Work backwards from the deadline (h = 29 down to 0)
    for h in range(max_honest_blocks - 1, -1, -1):
        # The maximum deficit we could possibly face at this step
        max_d_at_h = starting_deficit + h 
        
        for d in range(1, max_d_at_h + 1):
            # Scenario A: Attacker finds 'd' or more blocks BEFORE the honest network finds 1.
            # They catch up immediately.
            prob_win_immediately = alpha ** d
            
            # Scenario B: Attacker finds 'k' blocks (where k < d), THEN the honest network finds 1.
            # Deficit becomes (d - k + 1) and honest block count increments to (h + 1).
            prob_continue = 0.0
            for k in range(d):
                new_deficit = d - k + 1
                transition_prob = (alpha ** k) * (1 - alpha)
                prob_continue += transition_prob * P[h + 1][new_deficit]
                
            P[h][d] = prob_win_immediately + prob_continue
            
    return P[0][starting_deficit]


def find_required_hashpower(target_prob=0.70, deficit=10, deadline=30):
    
    low = 0.0
    high = 1.0
    tolerance = 1e-6
    best_alpha = 0.0
    
    print(f"--- Searching for required Hash Power (Target: {target_prob*100}%) ---")
    
    while high - low > tolerance:
        mid = (low + high) / 2.0
        current_prob = calculate_catchup_prob(mid, deficit, deadline)
        
        if current_prob < target_prob:
            low = mid
        else:
            high = mid
            best_alpha = mid
            
    return best_alpha


if __name__ == "__main__":
    # 1. Verify against the specific values mentioned in the math document
    print("--- Verifying known probabilities from the document ---")

    test_alphas = [x / 100.0 for x in range(10, 100, 10)]
    for a in test_alphas:
        prob = calculate_catchup_prob(alpha=a)
        print(f"If alpha = {a:.2f}  =>  Probability = {prob:.3f}")
    
    print("\n")
    
    # 2. Find the exact alpha for a 70% success rate
    exact_alpha = find_required_hashpower(target_prob=0.70)
    
    print("\n--- Final Result ---")
    print(f"To achieve a 70% success rate, the required hash power is:")
    print(f"Alpha = {exact_alpha:.6f} (approx {exact_alpha*100:.2f}%)")