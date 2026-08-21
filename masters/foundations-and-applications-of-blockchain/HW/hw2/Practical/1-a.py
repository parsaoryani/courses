from functools import lru_cache

@lru_cache(maxsize=None)
def f(t, r):
    if t == 10: return 1.0          # T-chain hit 10 confirmations, still >= rival -> success
    if r == 11: return 0.0          # rival got 11 blocks first -> T can never catch up
    pT = 0.4 if (t >= 7 and r <= t) else 0.2   # C joins only if T is >6 deep AND currently longest
    return pT * f(t+1, r) + (1 - pT) * f(t, r+1)

print(f(0, 0))   # ≈ 0.006277  ->  0.63%