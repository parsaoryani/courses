# Foundations and Applications of Blockchain

Instructor: Dr. Amir Mahdi Sadeghzadeh
Semester: Spring 1404/1405 (2025)

## Topics covered
- Cryptographic primitives
- Merkle trees
- Nakamoto consensus
- P2P networks
- Bitcoin Script
- Safety and liveness
- Sharding
- Proof of stake
- EVM and Solidity
- Payment channels
- Rollups
- ZK data privacy

## Syllabus
- Blockchain foundations
- Decentralized protocols and consensus
- Smart contracts and execution environments
- Scalability and privacy techniques
- Applications and analysis of blockchain systems

## Homework 1: Blockchain Foundations

### Q1: Mempool & Transaction Fees
- (a) Front/back-running: if `fF > fV` and `fB > fV`, can the victim `TV` still be mined first?
- (b) Dependent transactions `{fA1, fV, fA2}` where `TA2` depends on `TA1`: miner revenue maximization strategy
- (c) Dandelion protocol: stem/fluff phases, transaction propagation privacy, origin obfuscation
- (d) Commitment schemes: hiding/binding properties, use for transaction privacy and front-running prevention

### Q2: Hash Functions & Merkle Trees
- (a) Purpose of `Tx_Root` in block header: commitment to all transactions
- (b) 32 transactions → Merkle tree levels (excluding leaves): 5 levels (`32 → 16 → 8 → 4 → 2 → 1`)
- (c) SPV verification: provide sibling hashes along the path to the root, verify `H(tx)` belongs to the Merkle root
- (d) Merkle proof mechanics: authentication path and logarithmic verification

### Q3: Bitcoin P2P Network
- (a) New node bootstrap: DNS seeds → `getaddr`/`addr` messages → peer exchange
- (b) `getaddr` / `addr`: peer discovery and gossip
- (c) Expander graphs: 4-regular random graph topology, fast propagation, robustness
- (d) `inv` → `getdata` → `tx/block`: efficient propagation and deduplication

### Q4: Mining Difficulty & Targets
- (a) Target meaning: inverse of difficulty; `difficulty = max_target / current_target`
- (b) Calculate hash value for difficulty at block 68544
- (c) Target increase of 30% from 947520 → new target, effect on difficulty and expected block time
- (d) Difficulty adjustment algorithm: 2016-block retargeting and clamping (±4x)

### Q5: Bitcoin Script
- (a) SegWit: witness data separated from `scriptSig`, script execution differences, malleability fix
- (b) Analyze scripts using `OP_IF`, `OP_ELSE`, `OP_ENDIF`, `OP_TUCK`, `OP_OVER`, `OP_ROT`, `OP_SWAP`, `OP_ADD`, `OP_SUB`, `OP_NUMEQUALVERIFY`, `OP_ABS`
- (c) Evaluate multisig and conditional logic in Bitcoin script semantics

## Homework 2: Consensus, Mempools, and Selfish Mining

### Q1: Protocol divergence and persistent forks
- Analyze four Bitcoin software implementations with different validity rules for a transaction.
- Determine whether a transaction can become accepted by the whole network, including the cost of maintaining the longest chain.
- Distinguish implementation disagreement from a safety failure and analyze whether a stable fork can persist.

### Q2: Difficulty, chain growth, and majority power
- Study block-specific difficulty using `d_i = 1 / T_i` under a constant total processing power model.
- Calculate the attacker hash-rate share needed to control or influence chain growth by a specified block height.
- Analyze the effect of zero propagation delay and difficulty changes on the main chain.

### Q3: Mempool and front-running
- Explain how miners and validators prioritize transactions using fees, transaction size, dependencies, RBF/CPFP, gas, nonce ordering, and local policy.
- Explain why mempools differ across nodes because of propagation delay, topology, node policy, memory pressure, and private order flow.
- Analyze front-running and sandwich attacks enabled by public pending transactions.
- Evaluate commit-reveal, encrypted mempools, threshold decryption, and private batch/order-flow mechanisms as mitigations.

### Q4: Safety, liveness, and timestamp reasoning
- Use formal safety and liveness definitions to reason about transaction ordering and inclusion.
- Prove bounds on the difference between broadcast rounds and confirmation rounds for independent transactions.
- Explain how these bounds support decentralized applications when block timestamps are manipulable.

### Q5: Fruit/transaction blocks and selfish mining
- Analyze a two-block-in-one protocol with proposer blocks and transaction/fruit blocks.
- Study how the parameter controlling fruit-block production affects liveness, attacker advantage, and block hoarding.
- Extend the selfish-mining simulator for different difficulty-retarget periods.
- Measure attacker income, fork count, discarded blocks, and network processing-power waste.
- Compare retarget periods and propose a difficulty-adjustment change to reduce selfish-mining incentives.

## Homework 3: Network Efficiency and Smart Contracts

### Q1: Network efficiency analysis
- Compute propagation delay from link propagation time and block transmission time, `D = d_prop + S/B`.
- Identify the critical path and end-to-end network time diameter in a heterogeneous, geographically distributed topology.
- Derive stability constraints relating block size, block interval, propagation delay, bandwidth, and fork probability.
- Analyze the consequences of blocks that are too large or produced too frequently, as well as blocks that are too small or too infrequent.
- Evaluate the effect of a dishonest or failed node on connectivity, critical-path delay, and fork resistance.
- Analyze separating block proposal from block propagation and its effect on throughput, latency, finality, and forks.

### Q2: Investment Vault
- Analyze a tokenized vault that accepts ERC-20 deposits and issues corresponding claims.
- Trace the reentrancy attack against the withdrawal flow and explain the vulnerable state-update/external-call ordering.
- Identify the effect of repeated callbacks on balances and token transfers.
- Propose fixes such as checks-effects-interactions, a reentrancy guard, and safer accounting.

### Q3: Non-Fungible Token Sale
- Analyze an NFT sale contract that detects contract recipients through `to.code.length` and invokes a receiver callback.
- Implement an `NftReceiver` contract that accepts NFT delivery.
- Demonstrate how callback control can be abused during a sale or transfer.
- Harden the implementation against the attack while preserving correct NFT receipt behavior.
- Relate the practical exercises to access control, external calls, callback reentrancy, and secure Solidity design.

## Homework records
- [HW1: Blockchain Foundations](HW/hw1/)
- [HW2: Consensus, mempools, transaction propagation, and selfish mining](HW/hw2/)
- [HW3: Network efficiency, scalability, and smart-contract security](HW/hw3/)

## Course projects
- opML: Optimistic Machine Learning on Blockchain
- ZKsync protocol

## Notes
This course connected core distributed systems and cryptographic ideas to real blockchain protocols, consensus design, scalability techniques, and practical application-level analysis.
