---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-universe-1-meta
fingerprint: sha256:u1m-v0915-cold01
prev_fingerprint: sha256:tn06-v0915-cold01
created_at: 2026-05-04T11:18:50Z
---

# Universe 1 — Domain-first

## Identity

- Theme: domain-first decomposition
- Status: **selected** (winning universe)
- Score: 39 / 40

## Architecture lens

The simulation IS the system. Code organises around the domain entities (truck, loader, crusher, edge), the topology (graph), and the experiment (replication × scenario). I/O is incidental and happens in a thin CLI shell.

## Tradeoffs

- (+) Direct mapping to SimPy idioms — no impedance mismatch
- (+) Smallest LoC for the same scorecard
- (+) Easy to unit-test each module in isolation
- (−) IO and schema concerns live with their consumers (acceptable for this scale)
