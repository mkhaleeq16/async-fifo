`timescale 1ns/1ps

module async_fifo #(
    parameter DATA_WIDTH = 8,
    parameter DEPTH = 16,
    parameter ADDR_WIDTH = $clog2(DEPTH)
)(
    // Write clock domain
    input  wire                  wr_clk,
    input  wire                  wr_rst_n,
    input  wire                  wr_en,
    input  wire [DATA_WIDTH-1:0] wr_data,
    output reg                   full,
    output reg  [ADDR_WIDTH:0]   wr_count,
    
    // Read clock domain
    input  wire                  rd_clk,
    input  wire                  rd_rst_n,
    input  wire                  rd_en,
    output reg  [DATA_WIDTH-1:0] rd_data,
    output reg                   empty,
    output reg  [ADDR_WIDTH:0]   rd_count
);

    // TODO: Implement the asynchronous FIFO
    // 
    // Required components:
    // 1. Dual-port memory array
    // 2. Write pointer (binary and gray code)
    // 3. Read pointer (binary and gray code)
    // 4. Gray code synchronizers (2-stage)
    // 5. Full flag generation (write domain)
    // 6. Empty flag generation (read domain)
    // 7. Count calculation for both domains
    //
    // Key functions needed:
    // - Binary to Gray code conversion
    // - Gray to Binary code conversion
    // - Pointer synchronization across clock domains
    //
    // See docs/Specification.md for complete details

endmodule

