module counter_4bit (
    input 1 clk,
    input 1 reset,
    input 1 enable,
    output [3:0] count
);
// 4-bit Counter Module
// Features: reset, enable control
// Counts up on positive clock edge when enabled

reg [3:0] count_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        count_reg <= 4'b0;
    else if (enable)
        count_reg <= count_reg + 1'b1;
end

assign count = count_reg;
endmodule

`timescale 1ns/1ps

module counter_4bit_tb;
    reg clk, reset, enable;
    wire [3:0] count;
    
    counter_4bit dut (
        .clk(clk),
        .reset(reset),
        .enable(enable),
        .count(count)
    );
    
    // Clock generation
    always #5 clk = ~clk;
    
    initial begin
        $dumpfile("counter_4bit_tb.vcd");
        $dumpvars(0, counter_4bit_tb);
        
        clk = 0; reset = 1; enable = 0;
        #20 reset = 0; enable = 1;
        
        #100 enable = 0;
        #50 enable = 1;
        #100;
        
        $finish;
    end
endmodule