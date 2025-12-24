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

    // Dual-port memory
    reg [DATA_WIDTH-1:0] mem [0:DEPTH-1];
    
    // Write domain signals
    reg [ADDR_WIDTH:0] wr_ptr_bin;
    reg [ADDR_WIDTH:0] wr_ptr_gray;
    reg [ADDR_WIDTH:0] wr_ptr_gray_sync1;
    reg [ADDR_WIDTH:0] wr_ptr_gray_sync2;
    reg [ADDR_WIDTH:0] rd_ptr_gray_synced;
    reg [ADDR_WIDTH:0] rd_ptr_bin_synced;
    
    // Read domain signals
    reg [ADDR_WIDTH:0] rd_ptr_bin;
    reg [ADDR_WIDTH:0] rd_ptr_gray;
    reg [ADDR_WIDTH:0] rd_ptr_gray_sync1;
    reg [ADDR_WIDTH:0] rd_ptr_gray_sync2;
    reg [ADDR_WIDTH:0] wr_ptr_gray_synced;
    reg [ADDR_WIDTH:0] wr_ptr_bin_synced;
    
    // Binary to Gray code conversion function
    function [ADDR_WIDTH:0] bin2gray;
        input [ADDR_WIDTH:0] binary;
        begin
            bin2gray = binary ^ (binary >> 1);
        end
    endfunction
    
    // Gray to Binary code conversion function
    function [ADDR_WIDTH:0] gray2bin;
        input [ADDR_WIDTH:0] gray;
        integer i;
        begin
            gray2bin[ADDR_WIDTH] = gray[ADDR_WIDTH];
            for (i = ADDR_WIDTH-1; i >= 0; i = i - 1) begin
                gray2bin[i] = gray2bin[i+1] ^ gray[i];
            end
        end
    endfunction
    
    //========================================================================
    // Write Domain Logic
    //========================================================================
    
    // Write pointer and memory write
    always @(posedge wr_clk or negedge wr_rst_n) begin
        if (!wr_rst_n) begin
            wr_ptr_bin <= 0;
            wr_ptr_gray <= 0;
        end else if (wr_en && !full) begin
            wr_ptr_bin <= wr_ptr_bin + 1;
            wr_ptr_gray <= bin2gray(wr_ptr_bin + 1);
            mem[wr_ptr_bin[ADDR_WIDTH-1:0]] <= wr_data;
        end
    end
    
    // Synchronize read pointer to write domain (2-stage synchronizer)
    always @(posedge wr_clk or negedge wr_rst_n) begin
        if (!wr_rst_n) begin
            rd_ptr_gray_sync1 <= 0;
            rd_ptr_gray_sync2 <= 0;
        end else begin
            rd_ptr_gray_sync1 <= rd_ptr_gray;
            rd_ptr_gray_sync2 <= rd_ptr_gray_sync1;
        end
    end
    
    always @(*) begin
        rd_ptr_gray_synced = rd_ptr_gray_sync2;
        rd_ptr_bin_synced = gray2bin(rd_ptr_gray_synced);
    end
    
    // Full flag generation
    always @(*) begin
        // Full when write pointer is one full cycle ahead of read pointer
        // This means: MSB differs, MSB-1 differs, but all other bits are same
        full = (wr_ptr_gray == {~rd_ptr_gray_synced[ADDR_WIDTH:ADDR_WIDTH-1], 
                                 rd_ptr_gray_synced[ADDR_WIDTH-2:0]});
    end
    
    // Write count
    always @(*) begin
        wr_count = wr_ptr_bin - rd_ptr_bin_synced;
    end
    
    //========================================================================
    // Read Domain Logic
    //========================================================================
    
    // Read pointer
    always @(posedge rd_clk or negedge rd_rst_n) begin
        if (!rd_rst_n) begin
            rd_ptr_bin <= 0;
            rd_ptr_gray <= 0;
        end else if (rd_en && !empty) begin
            rd_ptr_bin <= rd_ptr_bin + 1;
            rd_ptr_gray <= bin2gray(rd_ptr_bin + 1);
        end
    end
    
    // Memory read
    always @(posedge rd_clk or negedge rd_rst_n) begin
        if (!rd_rst_n) begin
            rd_data <= 0;
        end else if (rd_en && !empty) begin
            rd_data <= mem[rd_ptr_bin[ADDR_WIDTH-1:0]];
        end
    end
    
    // Synchronize write pointer to read domain (2-stage synchronizer)
    always @(posedge rd_clk or negedge rd_rst_n) begin
        if (!rd_rst_n) begin
            wr_ptr_gray_sync1 <= 0;
            wr_ptr_gray_sync2 <= 0;
        end else begin
            wr_ptr_gray_sync1 <= wr_ptr_gray;
            wr_ptr_gray_sync2 <= wr_ptr_gray_sync1;
        end
    end
    
    always @(*) begin
        wr_ptr_gray_synced = wr_ptr_gray_sync2;
        wr_ptr_bin_synced = gray2bin(wr_ptr_gray_synced);
    end
    
    // Empty flag generation
    always @(*) begin
        empty = (rd_ptr_gray == wr_ptr_gray_synced);
    end
    
    // Read count
    always @(*) begin
        rd_count = wr_ptr_bin_synced - rd_ptr_bin;
    end

endmodule

