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