# Blockchain Homework Archive

This directory contains the complete homework material for **Blockchain: Principles & Applications**.

## Homework overview

| Homework | Main topics | Materials |
| --- | --- | --- |
| [HW1](hw1/) | Mempools and transaction fees, front/back-running, commitment schemes, Merkle trees and SPV, Bitcoin P2P networking, mining targets and difficulty adjustment, Bitcoin Script, SegWit, multisig, and conditional execution | [HW1_Blockchain.pdf](hw1/HW1_Blockchain.pdf) |
| [HW2](hw2/) | Protocol-rule divergence, transaction validity, persistent forks, difficulty and chain growth, mempool behavior, transaction selection, front-running and MEV, commit-reveal and encrypted mempools, safety/liveness proofs, fruit blocks, and selfish mining | [HW2_Blockchain.pdf](hw2/HW2_Blockchain.pdf), [Practical](hw2/Practical/) |
| [HW3](hw3/) | Network propagation and stability, critical paths, block size and block interval, dishonest-node analysis, scalability trade-offs, investment-vault reentrancy, ERC-20 accounting, NFT receiver callbacks, and Solidity security fixes | [HW3_Blockchain.pdf](hw3/HW3_Blockchain.pdf), [Practical](hw3/Practical/) |

## HW1: Blockchain foundations

- Transaction fees, mempool ordering, front-running, back-running, sandwich attacks, Dandelion, and commitment schemes
- Merkle-tree construction, transaction inclusion proofs, SPV, and scalability
- Bitcoin peer discovery, `getaddr`/`addr`, `inv`/`getdata`, expander graphs, and propagation resilience
- Mining targets, difficulty calculation, retargeting, processing-power loss, and expected block time
- Bitcoin Script, SegWit witness handling, stack operations, multisig, and conditional scripts

## HW2: Consensus, transaction flow, and selfish mining

- Divergent validation rules and whether incompatible implementations converge or create persistent forks
- Difficulty-based chain-growth analysis and attacker hash-rate requirements
- Mempool entry/exit, local ordering, fee and dependency-aware transaction selection, RBF/CPFP, gas, and nonce constraints
- Front-running and sandwich attacks, public mempool visibility, and mitigations using commit-reveal, encrypted mempools, threshold decryption, and private order flow
- Formal safety and liveness reasoning for transaction inclusion and ordering
- Fruit/transaction-block protocols, block hoarding, selfish-mining simulation, difficulty-retarget periods, attacker revenue, forks, and wasted work

The HW2 practical implementation includes configurable mining and difficulty simulation, block and miner models, hashing, event-driven fork handling, experiments, selfish-mining simulations, and result charts/logs.

## HW3: Network efficiency and smart-contract security

- Network propagation delay, bandwidth, critical paths, time diameter, and stability equations
- Effects of block size and block interval on throughput, confirmation time, bandwidth waste, and fork probability
- Worst-case node behavior, connectivity failures, and separation of block proposal from propagation
- Investment-vault attack analysis, reentrancy, unsafe external-call ordering, and corrected accounting
- NFT sale and receiver-callback behavior, malicious callbacks, and secure contract fixes

The HW3 practical directory contains vulnerable and fixed Solidity examples for the vault and NFT-sale exercises, including reentrancy and NFT blacklist/receiver scenarios.

## Course projects

- opML: Optimistic Machine Learning on Blockchain
- ZKsync protocol
