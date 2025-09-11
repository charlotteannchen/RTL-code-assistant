```verilog
module adder_8bit (
    input [7:0] a,
    input [7:0] b,
    input cin,
    output [7:0] sum,
    output cout
);
// 8-bit Adder Module
// Implements: sum = a + b + cin
// Output: sum[7:0], cout

wire [8:0] temp_sum;
assign temp_sum = a + b + cin;
assign sum = temp_sum[7:0];
assign cout = temp_sum[8];
endmodule

`timescale 1ns/1ps

module adder_8bit_tb;
    reg [7:0] a, b;
    reg cin;
    wire [7:0] sum;
    wire cout;
    
    adder_8bit dut (
        .a(a),
        .b(b),
        .cin(cin),
        .sum(sum),
        .cout(cout)
    );
    
    initial begin
        $dumpfile("adder_8bit_tb.vcd");
        $dumpvars(0, adder_8bit_tb);
        
        // Test cases
        a = 8'b0; b = 8'b0; cin = 1'b0; #10;
        $display("a=%b, b=%b, cin=%b, sum=%b, cout=%b", a, b, cin, sum, cout);
        
        a = 8'b1; b = 8'b1; cin = 1'b0; #10;
        $display("a=%b, b=%b, cin=%b, sum=%b, cout=%b", a, b, cin, sum, cout);
        
        a = 8'b11111111; b = 8'b00000001; cin = 1'b0; #10;
        $display("a=%b, b=%b, cin=%b, sum=%b, cout=%b", a, b, cin, sum, cout);
        
        $finish;
    end
endmodule
```