# Asynchronous FIFO Buffer

HUD evaluation problem for implementing an asynchronous FIFO with Gray code synchronization.

## Problem Description

Implement a dual-clock domain FIFO buffer that safely transfers data between independent clock domains using Gray code pointer synchronization.

## Difficulty

**Medium** - Requires understanding of clock domain crossing, Gray code, and FIFO pointer management.

## Key Concepts

- Clock Domain Crossing (CDC)
- Gray Code Conversion
- Dual-Port Memory
- Synchronizer Design
- Full/Empty Flag Generation

## Files

- `sources/async_fifo.sv` - Module to implement
- `docs/Specification.md` - Complete specification
- `tests/test_async_fifo_hidden.py` - Hidden test suite
- `prompt.txt` - Task description
- `hints.txt` - Implementation hints

