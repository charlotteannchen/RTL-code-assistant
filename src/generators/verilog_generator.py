"""
Verilog Code Generator - Converts natural language to Verilog modules
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class VerilogModule:
    """Represents a Verilog module with its components"""
    name: str
    ports: List[Dict[str, str]]  # [{"name": "clk", "direction": "input", "width": "1"}]
    parameters: List[Dict[str, str]]  # [{"name": "WIDTH", "value": "8"}]
    body: str
    testbench: Optional[str] = None


class VerilogGenerator:
    """Generates Verilog code from natural language descriptions"""
    
    def __init__(self):
        self.templates = {
            "adder": self._generate_adder,
            "counter": self._generate_counter,
            "register": self._generate_register,
            "multiplexer": self._generate_multiplexer,
            "decoder": self._generate_decoder,
            "fsm": self._generate_fsm,
        }
    
    def generate_from_natural_language(self, description: str) -> VerilogModule:
        """Generate Verilog module from natural language description"""
        description = description.lower().strip()
        
        # Extract module name
        module_name = self._extract_module_name(description)
        
        # Determine module type and extract parameters
        module_type, params = self._classify_and_extract_params(description)
        
        # Generate the appropriate module
        if module_type in self.templates:
            return self.templates[module_type](module_name, params)
        else:
            return self._generate_generic_module(module_name, description, params)
    
    def _extract_module_name(self, description: str) -> str:
        """Extract module name from description"""
        # Look for patterns like "8-bit adder", "4-bit counter", etc.
        patterns = [
            r'(\d+)-bit\s+(\w+)',
            r'(\w+)\s+with\s+(\w+)',
            r'(\w+)\s+module',
            r'(\w+)\s+circuit',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description)
            if match:
                if len(match.groups()) == 2:
                    return f"{match.group(2)}_{match.group(1)}bit" if match.group(1).isdigit() else match.group(1)
                else:
                    return match.group(1)
        
        # Default fallback
        words = description.split()
        if words:
            return words[0].replace('-', '_')
        return "generated_module"
    
    def _classify_and_extract_params(self, description: str) -> Tuple[str, Dict]:
        """Classify module type and extract parameters"""
        params = {}
        
        # Extract bit width
        width_match = re.search(r'(\d+)-bit', description)
        if width_match:
            params['width'] = int(width_match.group(1))
        else:
            params['width'] = 8  # default
        
        # Classify module type
        if any(word in description for word in ['adder', 'add', 'sum', 'plus']):
            return "adder", params
        elif any(word in description for word in ['counter', 'count', 'increment']):
            return "counter", params
        elif any(word in description for word in ['register', 'reg', 'flip', 'flop']):
            return "register", params
        elif any(word in description for word in ['mux', 'multiplexer', 'select']):
            return "multiplexer", params
        elif any(word in description for word in ['decoder', 'decode']):
            return "decoder", params
        elif any(word in description for word in ['fsm', 'state', 'machine']):
            return "fsm", params
        else:
            return "generic", params
    
    def _generate_adder(self, name: str, params: Dict) -> VerilogModule:
        """Generate adder module"""
        width = params.get('width', 8)
        
        ports = [
            {"name": "a", "direction": "input", "width": f"[{width-1}:0]"},
            {"name": "b", "direction": "input", "width": f"[{width-1}:0]"},
            {"name": "cin", "direction": "input", "width": "1"},
            {"name": "sum", "direction": "output", "width": f"[{width-1}:0]"},
            {"name": "cout", "direction": "output", "width": "1"}
        ]
        
        body = f"""// {width}-bit Adder Module
// Implements: sum = a + b + cin
// Output: sum[{width-1}:0], cout

wire [{width}:0] temp_sum;
assign temp_sum = a + b + cin;
assign sum = temp_sum[{width-1}:0];
assign cout = temp_sum[{width}];"""
        
        testbench = self._generate_adder_testbench(name, width)
        
        return VerilogModule(name, ports, [], body, testbench)
    
    def _generate_counter(self, name: str, params: Dict) -> VerilogModule:
        """Generate counter module"""
        width = params.get('width', 4)
        
        ports = [
            {"name": "clk", "direction": "input", "width": "1"},
            {"name": "reset", "direction": "input", "width": "1"},
            {"name": "enable", "direction": "input", "width": "1"},
            {"name": "count", "direction": "output", "width": f"[{width-1}:0]"}
        ]
        
        body = f"""// {width}-bit Counter Module
// Features: reset, enable control
// Counts up on positive clock edge when enabled

reg [{width-1}:0] count_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        count_reg <= {width}'b0;
    else if (enable)
        count_reg <= count_reg + 1'b1;
end

assign count = count_reg;"""
        
        testbench = self._generate_counter_testbench(name, width)
        
        return VerilogModule(name, ports, [], body, testbench)
    
    def _generate_register(self, name: str, params: Dict) -> VerilogModule:
        """Generate register module"""
        width = params.get('width', 8)
        
        ports = [
            {"name": "clk", "direction": "input", "width": "1"},
            {"name": "reset", "direction": "input", "width": "1"},
            {"name": "enable", "direction": "input", "width": "1"},
            {"name": "data_in", "direction": "input", "width": f"[{width-1}:0]"},
            {"name": "data_out", "direction": "output", "width": f"[{width-1}:0]"}
        ]
        
        body = f"""// {width}-bit Register Module
// Features: reset, enable control
// Stores data on positive clock edge when enabled

reg [{width-1}:0] data_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        data_reg <= {width}'b0;
    else if (enable)
        data_reg <= data_in;
end

assign data_out = data_reg;"""
        
        testbench = self._generate_register_testbench(name, width)
        
        return VerilogModule(name, ports, [], body, testbench)
    
    def _generate_multiplexer(self, name: str, params: Dict) -> VerilogModule:
        """Generate multiplexer module"""
        width = params.get('width', 8)
        num_inputs = 4  # Default 4:1 mux
        
        ports = [
            {"name": "sel", "direction": "input", "width": "[1:0]"},
            {"name": "data_out", "direction": "output", "width": f"[{width-1}:0]"}
        ]
        
        # Add data inputs
        for i in range(num_inputs):
            ports.append({"name": f"data{i}", "direction": "input", "width": f"[{width-1}:0]"})
        
        body = f"""// {num_inputs}:1 Multiplexer Module ({width}-bit)
// Selects one of {num_inputs} inputs based on sel[1:0]

always @(*) begin
    case (sel)
        2'b00: data_out = data0;
        2'b01: data_out = data1;
        2'b10: data_out = data2;
        2'b11: data_out = data3;
        default: data_out = {width}'b0;
    endcase
end"""
        
        testbench = self._generate_mux_testbench(name, width, num_inputs)
        
        return VerilogModule(name, ports, [], body, testbench)
    
    def _generate_decoder(self, name: str, params: Dict) -> VerilogModule:
        """Generate decoder module"""
        width = params.get('width', 4)
        num_outputs = 2 ** width
        
        ports = [
            {"name": "enable", "direction": "input", "width": "1"},
            {"name": "data_in", "direction": "input", "width": f"[{width-1}:0]"},
            {"name": "data_out", "direction": "output", "width": f"[{num_outputs-1}:0]"}
        ]
        
        body = f"""// {width}-to-{num_outputs} Decoder Module
// Decodes {width}-bit input to {num_outputs}-bit one-hot output

assign data_out = enable ? (1'b1 << data_in) : {num_outputs}'b0;"""
        
        testbench = self._generate_decoder_testbench(name, width, num_outputs)
        
        return VerilogModule(name, ports, [], body, testbench)
    
    def _generate_fsm(self, name: str, params: Dict) -> VerilogModule:
        """Generate simple FSM module"""
        width = params.get('width', 4)
        
        ports = [
            {"name": "clk", "direction": "input", "width": "1"},
            {"name": "reset", "direction": "input", "width": "1"},
            {"name": "enable", "direction": "input", "width": "1"},
            {"name": "state", "direction": "output", "width": f"[{width-1}:0]"}
        ]
        
        body = f"""// Simple {width}-bit FSM Module
// 4-state FSM: IDLE -> STATE1 -> STATE2 -> STATE3 -> IDLE

localparam IDLE   = {width}'b0000;
localparam STATE1 = {width}'b0001;
localparam STATE2 = {width}'b0010;
localparam STATE3 = {width}'b0011;

reg [{width-1}:0] current_state, next_state;

// State register
always @(posedge clk or posedge reset) begin
    if (reset)
        current_state <= IDLE;
    else if (enable)
        current_state <= next_state;
end

// Next state logic
always @(*) begin
    case (current_state)
        IDLE:   next_state = STATE1;
        STATE1: next_state = STATE2;
        STATE2: next_state = STATE3;
        STATE3: next_state = IDLE;
        default: next_state = IDLE;
    endcase
end

assign state = current_state;"""
        
        testbench = self._generate_fsm_testbench(name, width)
        
        return VerilogModule(name, ports, [], body, testbench)
    
    def _generate_generic_module(self, name: str, description: str, params: Dict) -> VerilogModule:
        """Generate a generic module based on description"""
        width = params.get('width', 8)
        
        ports = [
            {"name": "clk", "direction": "input", "width": "1"},
            {"name": "reset", "direction": "input", "width": "1"},
            {"name": "data_in", "direction": "input", "width": f"[{width-1}:0]"},
            {"name": "data_out", "direction": "output", "width": f"[{width-1}:0]"}
        ]
        
        body = f"""// Generic {width}-bit Module
// Generated from: {description}
// TODO: Implement specific functionality

reg [{width-1}:0] data_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        data_reg <= {width}'b0;
    else
        data_reg <= data_in;  // Placeholder logic
end

assign data_out = data_reg;"""
        
        return VerilogModule(name, ports, [], body)
    
    def _generate_adder_testbench(self, name: str, width: int) -> str:
        """Generate testbench for adder"""
        return f"""`timescale 1ns/1ps

module {name}_tb;
    reg [{width-1}:0] a, b;
    reg cin;
    wire [{width-1}:0] sum;
    wire cout;
    
    {name} dut (
        .a(a),
        .b(b),
        .cin(cin),
        .sum(sum),
        .cout(cout)
    );
    
    initial begin
        $dumpfile("{name}_tb.vcd");
        $dumpvars(0, {name}_tb);
        
        // Test cases
        a = {width}'b0; b = {width}'b0; cin = 1'b0; #10;
        $display("a=%b, b=%b, cin=%b, sum=%b, cout=%b", a, b, cin, sum, cout);
        
        a = {width}'b1; b = {width}'b1; cin = 1'b0; #10;
        $display("a=%b, b=%b, cin=%b, sum=%b, cout=%b", a, b, cin, sum, cout);
        
        a = {width}'b11111111; b = {width}'b00000001; cin = 1'b0; #10;
        $display("a=%b, b=%b, cin=%b, sum=%b, cout=%b", a, b, cin, sum, cout);
        
        $finish;
    end
endmodule"""
    
    def _generate_counter_testbench(self, name: str, width: int) -> str:
        """Generate testbench for counter"""
        return f"""`timescale 1ns/1ps

module {name}_tb;
    reg clk, reset, enable;
    wire [{width-1}:0] count;
    
    {name} dut (
        .clk(clk),
        .reset(reset),
        .enable(enable),
        .count(count)
    );
    
    // Clock generation
    always #5 clk = ~clk;
    
    initial begin
        $dumpfile("{name}_tb.vcd");
        $dumpvars(0, {name}_tb);
        
        clk = 0; reset = 1; enable = 0;
        #20 reset = 0; enable = 1;
        
        #100 enable = 0;
        #50 enable = 1;
        #100;
        
        $finish;
    end
endmodule"""
    
    def _generate_register_testbench(self, name: str, width: int) -> str:
        """Generate testbench for register"""
        return f"""`timescale 1ns/1ps

module {name}_tb;
    reg clk, reset, enable;
    reg [{width-1}:0] data_in;
    wire [{width-1}:0] data_out;
    
    {name} dut (
        .clk(clk),
        .reset(reset),
        .enable(enable),
        .data_in(data_in),
        .data_out(data_out)
    );
    
    // Clock generation
    always #5 clk = ~clk;
    
    initial begin
        $dumpfile("{name}_tb.vcd");
        $dumpvars(0, {name}_tb);
        
        clk = 0; reset = 1; enable = 0; data_in = {width}'b0;
        #20 reset = 0; enable = 1; data_in = {width}'b10101010;
        #10 data_in = {width}'b11110000;
        #10 enable = 0; data_in = {width}'b00001111;
        #10 enable = 1;
        #20;
        
        $finish;
    end
endmodule"""
    
    def _generate_mux_testbench(self, name: str, width: int, num_inputs: int) -> str:
        """Generate testbench for multiplexer"""
        data_inputs = ", ".join([f"data{i}" for i in range(num_inputs)])
        return f"""`timescale 1ns/1ps

module {name}_tb;
    reg [1:0] sel;
    reg [{width-1}:0] {data_inputs};
    wire [{width-1}:0] data_out;
    
    {name} dut (
        .sel(sel),
        .data_out(data_out),
        .data0(data0), .data1(data1), .data2(data2), .data3(data3)
    );
    
    initial begin
        $dumpfile("{name}_tb.vcd");
        $dumpvars(0, {name}_tb);
        
        data0 = {width}'b00000001;
        data1 = {width}'b00000010;
        data2 = {width}'b00000100;
        data3 = {width}'b00001000;
        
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
endmodule"""
    
    def _generate_decoder_testbench(self, name: str, width: int, num_outputs: int) -> str:
        """Generate testbench for decoder"""
        return f"""`timescale 1ns/1ps

module {name}_tb;
    reg enable;
    reg [{width-1}:0] data_in;
    wire [{num_outputs-1}:0] data_out;
    
    {name} dut (
        .enable(enable),
        .data_in(data_in),
        .data_out(data_out)
    );
    
    initial begin
        $dumpfile("{name}_tb.vcd");
        $dumpvars(0, {name}_tb);
        
        enable = 0; data_in = {width}'b0;
        #10 enable = 1;
        
        for (int i = 0; i < {num_outputs}; i++) begin
            data_in = i; #10;
            $display("enable=%b, data_in=%b, data_out=%b", enable, data_in, data_out);
        end
        
        $finish;
    end
endmodule"""
    
    def _generate_fsm_testbench(self, name: str, width: int) -> str:
        """Generate testbench for FSM"""
        return f"""`timescale 1ns/1ps

module {name}_tb;
    reg clk, reset, enable;
    wire [{width-1}:0] state;
    
    {name} dut (
        .clk(clk),
        .reset(reset),
        .enable(enable),
        .state(state)
    );
    
    // Clock generation
    always #5 clk = ~clk;
    
    initial begin
        $dumpfile("{name}_tb.vcd");
        $dumpvars(0, {name}_tb);
        
        clk = 0; reset = 1; enable = 0;
        #20 reset = 0; enable = 1;
        
        #100 enable = 0;
        #50 enable = 1;
        #100;
        
        $finish;
    end
endmodule"""
