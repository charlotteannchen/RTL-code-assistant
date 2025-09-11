module decoder (
    input 1 enable,
    input [7:0] data_in,
    output [255:0] data_out
);
// 8-to-256 Decoder Module
// Decodes 8-bit input to 256-bit one-hot output

assign data_out = enable ? (1'b1 << data_in) : 256'b0;
endmodule

`timescale 1ns/1ps

module decoder_tb;
    reg enable;
    reg [7:0] data_in;
    wire [255:0] data_out;
    
    decoder dut (
        .enable(enable),
        .data_in(data_in),
        .data_out(data_out)
    );
    
    initial begin
        $dumpfile("decoder_tb.vcd");
        $dumpvars(0, decoder_tb);
        
        enable = 0; data_in = 8'b0;
        #10 enable = 1;
        
        for (int i = 0; i < 256; i++) begin
            data_in = i; #10;
            $display("enable=%b, data_in=%b, data_out=%b", enable, data_in, data_out);
        end
        
        $finish;
    end
endmodule