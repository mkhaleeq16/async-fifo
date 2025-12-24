# Asynchronous FIFO Buffer Specification

## Overview

An asynchronous FIFO (First-In-First-Out) buffer is a dual-clock domain memory structure that allows data to be written in one clock domain and read in another independent clock domain. This design uses Gray code pointers to safely cross clock domains and prevent metastability issues.

## Module Interface

### Module Name: `async_fifo`

### Parameters
- `DATA_WIDTH` - Width of data bus (default: 8 bits)
- `DEPTH` - FIFO depth, must be power of 2 (default: 16)
- `ADDR_WIDTH` - Address width, calculated as log2(DEPTH)

### Ports

#### Write Clock Domain
- `wr_clk` (input) - Write clock
- `wr_rst_n` (input) - Write domain active-low asynchronous reset
- `wr_en` (input) - Write enable signal
- `wr_data` (input, `[DATA_WIDTH-1:0]`) - Data to write
- `full` (output) - FIFO full flag (write domain)
- `wr_count` (output, `[ADDR_WIDTH:0]`) - Approximate number of words in FIFO (write domain perspective)

#### Read Clock Domain
- `rd_clk` (input) - Read clock
- `rd_rst_n` (input) - Read domain active-low asynchronous reset
- `rd_en` (input) - Read enable signal
- `rd_data` (output, `[DATA_WIDTH-1:0]`) - Data read from FIFO
- `empty` (output) - FIFO empty flag (read domain)
- `rd_count` (output, `[ADDR_WIDTH:0]`) - Approximate number of words in FIFO (read domain perspective)

## Functional Description

### Write Operation
1. When `wr_en` is HIGH and `full` is LOW on a rising edge of `wr_clk`, data on `wr_data` is written to the FIFO
2. The write pointer increments after each successful write
3. If `full` is HIGH, write operations are ignored (no overwrite)
4. Reset (`wr_rst_n = 0`) initializes write pointer to 0 and sets `full = 0`

### Read Operation
1. When `rd_en` is HIGH and `empty` is LOW on a rising edge of `rd_clk`, data is read from the FIFO to `rd_data`
2. The read pointer increments after each successful read
3. If `empty` is HIGH, read operations return stale data (last valid data)
4. Reset (`rd_rst_n = 0`) initializes read pointer to 0 and sets `empty = 1`

### Gray Code Pointer Synchronization
To safely cross clock domains:
1. Write and read pointers are maintained as binary counters in their respective domains
2. Pointers are converted to Gray code before crossing domains
3. Gray code pointers are synchronized using 2-stage flip-flop synchronizers
4. Synchronized Gray pointers are converted back to binary for comparison

### Full and Empty Generation

#### Empty Flag (Read Domain)
```
empty = (rd_ptr_gray == synced_wr_ptr_gray)
```
Empty when read pointer catches up to write pointer.

#### Full Flag (Write Domain)
```
full = (wr_ptr_gray == {~synced_rd_ptr_gray[ADDR_WIDTH:ADDR_WIDTH-1], 
                         synced_rd_ptr_gray[ADDR_WIDTH-2:0]})
```
Full when write pointer is one full cycle ahead of read pointer (MSB and MSB-1 inverted comparison).

### Count Calculation
- `wr_count`: Approximate difference between write and synchronized read pointers (in write domain)
- `rd_count`: Approximate difference between synchronized write and read pointers (in read domain)
- Counts may lag by a few clock cycles due to synchronization delay

## Memory Implementation
- Dual-port RAM with separate read and write ports
- Write port: synchronous write on `wr_clk`
- Read port: synchronous read on `rd_clk`
- No write-through; reading while writing to the same address is safe due to separate clocks

## Binary to Gray Code Conversion
```verilog
gray = binary ^ (binary >> 1)
```

## Gray to Binary Code Conversion
```verilog
binary[N] = gray[N]
binary[N-1] = binary[N] ^ gray[N-1]
binary[N-2] = binary[N-1] ^ gray[N-2]
...
```

## Reset Behavior
- Both domains have independent asynchronous active-low resets
- Write domain reset: Clears write pointer, clears `full` flag
- Read domain reset: Clears read pointer, sets `empty` flag
- FIFO content is not cleared on reset
- Both domains should be reset simultaneously for predictable behavior

## Timing Constraints
- No specific frequency requirement, but synchronizers assume at least 2 clock cycles for metastability resolution
- Write and read clocks are completely asynchronous (no phase relationship required)
- Maximum safe frequency difference: Limited by synchronizer settling time

## Design Constraints
1. DEPTH must be a power of 2 (4, 8, 16, 32, etc.)
2. Minimum depth: 4 words (to ensure proper full/empty detection)
3. Both resets should be asserted for at least 2 clock cycles in their respective domains

## Example Operation

### Example 1: Basic Write and Read

**Conditions:**
- DEPTH = 8
- DATA_WIDTH = 8
- Initial state: FIFO empty

**Operation:**

| Time | wr_clk | wr_en | wr_data | full | rd_clk | rd_en | rd_data | empty | Description |
|------|--------|-------|---------|------|--------|-------|---------|-------|-------------|
| T0   | ↑      | 0     | XX      | 0    | ↑      | 0     | XX      | 1     | Initial state |
| T1   | ↑      | 1     | 0xAA    | 0    | -      | 0     | XX      | 1     | Write 0xAA |
| T2   | ↑      | 1     | 0xBB    | 0    | -      | 0     | XX      | 1     | Write 0xBB |
| T3   | -      | 1     | 0xCC    | 0    | ↑      | 0     | XX      | 0     | Empty clears (sync delay) |
| T4   | ↑      | 1     | 0xCC    | 0    | ↑      | 1     | 0xAA    | 0     | Write 0xCC, Read 0xAA |
| T5   | ↑      | 0     | XX      | 0    | ↑      | 1     | 0xBB    | 0     | Read 0xBB |
| T6   | -      | 0     | XX      | 0    | ↑      | 1     | 0xCC    | 0     | Read 0xCC |
| T7   | -      | 0     | XX      | 0    | ↑      | 0     | 0xCC    | 1     | FIFO now empty |

### Example 2: Full FIFO Behavior

**Conditions:**
- DEPTH = 4
- DATA_WIDTH = 8

**Operation:**
Write 4 words consecutively:

| Write # | wr_data | full (after write) | Notes |
|---------|---------|-------------------|-------|
| 1       | 0x11    | 0                 | FIFO: [0x11, _, _, _] |
| 2       | 0x22    | 0                 | FIFO: [0x11, 0x22, _, _] |
| 3       | 0x33    | 0                 | FIFO: [0x11, 0x22, 0x33, _] |
| 4       | 0x44    | 1                 | FIFO: [0x11, 0x22, 0x33, 0x44] |
| 5       | 0x55    | 1 (ignored)       | Write ignored, FIFO still full |

After reading one word:
- `full` flag clears (after sync delay)
- Next write succeeds

## Common Pitfalls to Avoid
1. **Not using Gray code** - Binary counters can cause metastability when crossing domains
2. **Insufficient synchronizer stages** - Use at least 2 flip-flop stages
3. **Incorrect full detection** - Must invert top 2 bits of Gray code for comparison
4. **Non-power-of-2 depth** - Causes incorrect pointer wrapping
5. **Single reset** - Both domains need independent resets
6. **Reading empty FIFO** - Should maintain last valid data, not cause errors

## Verification Points
1. Write to full FIFO and verify no data corruption
2. Read from empty FIFO and verify empty flag is set
3. Fill and drain FIFO multiple times
4. Verify data integrity with different clock frequency ratios
5. Test simultaneous read/write operations
6. Verify correct pointer wrapping at boundary
7. Test reset behavior in both domains independently and simultaneously
8. Verify count values are approximately correct (within sync delay)

## Performance Metrics
- **Latency**: 2-3 clock cycles (read domain) from write to data available
- **Throughput**: 1 word per clock cycle (in each domain independently)
- **Area**: Approximately (DEPTH × DATA_WIDTH) bits for memory + control logic

