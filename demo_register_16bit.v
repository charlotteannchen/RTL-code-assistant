module register_16bit (
    input 1 clk,
    input 1 reset,
    input 1 enable,
    input [15:0] data_in,
    output [15:0] data_out
);
// 16-bit Register Module
// Features: reset, enable control
// Stores data on positive clock edge when enabled

reg [15:0] data_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        data_reg <= 16'b0;
    else if (enable)
        data_reg <= data_in;
end

assign data_out = data_reg;
endmodule

`timescale 1ns/1ps

module register_16bit_tb;
    reg clk, reset, enable;
    reg [15:0] data_in;
    wire [15:0] data_out;
    
    register_16bit dut (
        .clk(clk),
        .reset(reset),
        .enable(enable),
        .data_in(data_in),
        .data_out(data_out)
    );
    
    // Clock generation
    always #5 clk = ~clk;
    
    initial begin
        $dumpfile("register_16bit_tb.vcd");
        $dumpvars(0, register_16bit_tb);
        
        clk = 0; reset = 1; enable = 0; data_in = 16'b0;
        #20 reset = 0; enable = 1; data_in = 16'b10101010;
        #10 data_in = 16'b11110000;
        #10 enable = 0; data_in = 16'b00001111;
        #10 enable = 1;
        #20;
        
        $finish;
    end
endmodule