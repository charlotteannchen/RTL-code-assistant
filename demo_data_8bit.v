module data_8bit (
    input [1:0] sel,
    output [7:0] data_out,
    input [7:0] data0,
    input [7:0] data1,
    input [7:0] data2,
    input [7:0] data3
);
// 4:1 Multiplexer Module (8-bit)
// Selects one of 4 inputs based on sel[1:0]

always @(*) begin
    case (sel)
        2'b00: data_out = data0;
        2'b01: data_out = data1;
        2'b10: data_out = data2;
        2'b11: data_out = data3;
        default: data_out = 8'b0;
    endcase
end
endmodule

`timescale 1ns/1ps

module data_8bit_tb;
    reg [1:0] sel;
    reg [7:0] data0, data1, data2, data3;
    wire [7:0] data_out;
    
    data_8bit dut (
        .sel(sel),
        .data_out(data_out),
        .data0(data0), .data1(data1), .data2(data2), .data3(data3)
    );
    
    initial begin
        $dumpfile("data_8bit_tb.vcd");
        $dumpvars(0, data_8bit_tb);
        
        data0 = 8'b00000001;
        data1 = 8'b00000010;
        data2 = 8'b00000100;
        data3 = 8'b00001000;
        
        sel = 2'b00; #10;
        $display("sel=%b, data_out=%b", sel, data_out);
        
        sel = 2'b01; #10;
        $display("sel=%b, data_out=%b", sel, data_out);
        
        sel = 2'b10; #10;
        $display("sel=%b, data_out=%b", sel, data_out);
        
        sel = 2'b11; #10;
        $display("sel=%b, data_out=%b", sel, data_out);
        
        $finish;
    end
endmodule