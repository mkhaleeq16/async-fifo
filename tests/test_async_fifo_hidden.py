import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer, ClockCycles
import random

@cocotb.test()
async def test_basic_write_read(dut):
    """Test basic write and read operations"""
    # Start clocks
    wr_clock = Clock(dut.wr_clk, 10, units="ns")
    rd_clock = Clock(dut.rd_clk, 10, units="ns")
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(20, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    # Check initial empty
    await RisingEdge(dut.rd_clk)
    await RisingEdge(dut.rd_clk)
    assert dut.empty.value == 1, "FIFO should be empty after reset"
    assert dut.full.value == 0, "FIFO should not be full after reset"
    
    # Write single value
    dut.wr_data.value = 0xAA
    dut.wr_en.value = 1
    await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Wait for synchronization
    await ClockCycles(dut.rd_clk, 4)
    
    # Check not empty
    assert dut.empty.value == 0, "FIFO should not be empty after write"
    
    # Read the value
    dut.rd_en.value = 1
    await RisingEdge(dut.rd_clk)
    dut.rd_en.value = 0
    await RisingEdge(dut.rd_clk)
    
    assert int(dut.rd_data.value) == 0xAA, f"Expected 0xAA, got 0x{int(dut.rd_data.value):02X}"
    dut._log.info("Basic write/read test passed")


@cocotb.test()
async def test_multiple_writes_reads(dut):
    """Test multiple consecutive writes and reads"""
    # Start clocks
    wr_clock = Clock(dut.wr_clk, 10, units="ns")
    rd_clock = Clock(dut.rd_clk, 10, units="ns")
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(20, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    # Write multiple values
    test_data = [0x11, 0x22, 0x33, 0x44, 0x55]
    for data in test_data:
        dut.wr_data.value = data
        dut.wr_en.value = 1
        await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Wait for synchronization
    await ClockCycles(dut.rd_clk, 4)
    
    # Read and verify all values
    for expected in test_data:
        dut.rd_en.value = 1
        await RisingEdge(dut.rd_clk)
        dut.rd_en.value = 0
        await RisingEdge(dut.rd_clk)
        actual = int(dut.rd_data.value)
        assert actual == expected, f"Expected 0x{expected:02X}, got 0x{actual:02X}"
    
    dut._log.info("Multiple writes/reads test passed")


@cocotb.test()
async def test_full_condition(dut):
    """Test FIFO full condition"""
    # Start clocks
    wr_clock = Clock(dut.wr_clk, 10, units="ns")
    rd_clock = Clock(dut.rd_clk, 10, units="ns")
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(20, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    # Get FIFO depth from parameters
    depth = 16  # Default depth
    
    # Fill the FIFO completely
    for i in range(depth):
        dut.wr_data.value = i & 0xFF
        dut.wr_en.value = 1
        await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Wait for full flag to propagate
    await ClockCycles(dut.wr_clk, 4)
    
    # Check full flag
    assert dut.full.value == 1, "FIFO should be full"
    
    # Try to write when full (should be ignored)
    dut.wr_data.value = 0xFF
    dut.wr_en.value = 1
    await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Read one item
    await ClockCycles(dut.rd_clk, 4)
    dut.rd_en.value = 1
    await RisingEdge(dut.rd_clk)
    dut.rd_en.value = 0
    
    # Wait for synchronization
    await ClockCycles(dut.wr_clk, 4)
    
    # Full should clear
    assert dut.full.value == 0, "FIFO should not be full after reading"
    
    dut._log.info("Full condition test passed")


@cocotb.test()
async def test_empty_condition(dut):
    """Test FIFO empty condition"""
    # Start clocks
    wr_clock = Clock(dut.wr_clk, 10, units="ns")
    rd_clock = Clock(dut.rd_clk, 10, units="ns")
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(20, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    # Check initial empty
    await ClockCycles(dut.rd_clk, 2)
    assert dut.empty.value == 1, "FIFO should be empty initially"
    
    # Write one value
    dut.wr_data.value = 0xAB
    dut.wr_en.value = 1
    await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Wait for synchronization
    await ClockCycles(dut.rd_clk, 4)
    assert dut.empty.value == 0, "FIFO should not be empty after write"
    
    # Read the value
    dut.rd_en.value = 1
    await RisingEdge(dut.rd_clk)
    dut.rd_en.value = 0
    
    # Wait a cycle
    await RisingEdge(dut.rd_clk)
    
    # Should be empty again
    assert dut.empty.value == 1, "FIFO should be empty after reading last item"
    
    dut._log.info("Empty condition test passed")


@cocotb.test()
async def test_simultaneous_read_write(dut):
    """Test simultaneous read and write operations"""
    # Start clocks
    wr_clock = Clock(dut.wr_clk, 10, units="ns")
    rd_clock = Clock(dut.rd_clk, 10, units="ns")
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(20, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    # Pre-fill FIFO with some data
    for i in range(5):
        dut.wr_data.value = i
        dut.wr_en.value = 1
        await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Wait for data to be available
    await ClockCycles(dut.rd_clk, 4)
    
    # Simultaneously write and read for several cycles
    write_data = []
    read_data = []
    
    async def writer():
        for i in range(5, 15):
            dut.wr_data.value = i
            dut.wr_en.value = 1
            await RisingEdge(dut.wr_clk)
            write_data.append(i)
        dut.wr_en.value = 0
    
    async def reader():
        await Timer(1, units="ns")  # Small offset
        for _ in range(10):
            dut.rd_en.value = 1
            await RisingEdge(dut.rd_clk)
            dut.rd_en.value = 0
            await RisingEdge(dut.rd_clk)
            read_data.append(int(dut.rd_data.value))
    
    # Run both concurrently
    await cocotb.start(writer())
    await cocotb.start(reader())
    await ClockCycles(dut.wr_clk, 30)
    
    # Verify data integrity (first 10 values should match 0-9)
    for i in range(10):
        assert read_data[i] == i, f"Data mismatch at position {i}"
    
    dut._log.info("Simultaneous read/write test passed")


@cocotb.test()
async def test_different_clock_speeds(dut):
    """Test with different write and read clock speeds"""
    # Start clocks with different periods
    wr_clock = Clock(dut.wr_clk, 10, units="ns")  # 100 MHz
    rd_clock = Clock(dut.rd_clk, 15, units="ns")  # 66.7 MHz
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(30, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    # Write data quickly
    test_data = list(range(10))
    for data in test_data:
        dut.wr_data.value = data
        dut.wr_en.value = 1
        await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Wait for synchronization
    await Timer(100, units="ns")
    
    # Read data slowly
    for expected in test_data:
        dut.rd_en.value = 1
        await RisingEdge(dut.rd_clk)
        dut.rd_en.value = 0
        await RisingEdge(dut.rd_clk)
        actual = int(dut.rd_data.value)
        assert actual == expected, f"Expected {expected}, got {actual}"
    
    dut._log.info("Different clock speeds test passed")


@cocotb.test()
async def test_pointer_wraparound(dut):
    """Test pointer wraparound at FIFO boundary"""
    # Start clocks
    wr_clock = Clock(dut.wr_clk, 10, units="ns")
    rd_clock = Clock(dut.rd_clk, 10, units="ns")
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(20, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    depth = 16  # Default depth
    
    # Fill and drain FIFO multiple times to test wraparound
    for cycle in range(3):
        # Write full FIFO
        for i in range(depth):
            value = (cycle * depth + i) & 0xFF
            dut.wr_data.value = value
            dut.wr_en.value = 1
            await RisingEdge(dut.wr_clk)
        dut.wr_en.value = 0
        
        # Wait for sync
        await ClockCycles(dut.rd_clk, 4)
        
        # Read full FIFO
        for i in range(depth):
            expected = (cycle * depth + i) & 0xFF
            dut.rd_en.value = 1
            await RisingEdge(dut.rd_clk)
            dut.rd_en.value = 0
            await RisingEdge(dut.rd_clk)
            actual = int(dut.rd_data.value)
            assert actual == expected, f"Cycle {cycle}, index {i}: expected {expected}, got {actual}"
        
        # Wait before next cycle
        await ClockCycles(dut.wr_clk, 4)
    
    dut._log.info("Pointer wraparound test passed")


@cocotb.test()
async def test_count_values(dut):
    """Test that count values are approximately correct"""
    # Start clocks
    wr_clock = Clock(dut.wr_clk, 10, units="ns")
    rd_clock = Clock(dut.rd_clk, 10, units="ns")
    cocotb.start_soon(wr_clock.start())
    cocotb.start_soon(rd_clock.start())
    
    # Reset
    dut.wr_rst_n.value = 0
    dut.rd_rst_n.value = 0
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    await Timer(20, units="ns")
    dut.wr_rst_n.value = 1
    dut.rd_rst_n.value = 1
    await RisingEdge(dut.wr_clk)
    
    # Write several items
    for i in range(8):
        dut.wr_data.value = i
        dut.wr_en.value = 1
        await RisingEdge(dut.wr_clk)
    dut.wr_en.value = 0
    
    # Wait for synchronization
    await ClockCycles(dut.rd_clk, 6)
    
    # Check count is approximately 8 (may be a bit off due to sync delay)
    rd_count = int(dut.rd_count.value)
    assert 6 <= rd_count <= 8, f"Read count {rd_count} out of expected range [6-8]"
    
    # Read 4 items
    for _ in range(4):
        dut.rd_en.value = 1
        await RisingEdge(dut.rd_clk)
        dut.rd_en.value = 0
        await RisingEdge(dut.rd_clk)
    
    # Wait for sync
    await ClockCycles(dut.rd_clk, 4)
    
    # Count should be approximately 4
    rd_count = int(dut.rd_count.value)
    assert 3 <= rd_count <= 5, f"Read count {rd_count} out of expected range [3-5]"
    
    dut._log.info("Count values test passed")


# ✅ CRITICAL: Pytest wrapper function
def test_async_fifo_hidden_runner():
    import os
    from pathlib import Path
    from cocotb_tools.runner import get_runner
    
    sim = os.getenv("SIM", "icarus")
    proj_path = Path(__file__).resolve().parent.parent
    
    sources = [
        proj_path / "sources/async_fifo.sv",
    ]
    
    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="async_fifo",
        always=True,
    )
    
    runner.test(
        hdl_toplevel="async_fifo",
        test_module="test_async_fifo_hidden"
    )

