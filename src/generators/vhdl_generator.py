"""
VHDL Code Generator - Converts natural language to VHDL modules
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class VHDLModule:
    """Represents a VHDL module with its components"""
    name: str
    ports: List[Dict[str, str]]  # [{"name": "clk", "direction": "in", "type": "std_logic"}]
    generics: List[Dict[str, str]]  # [{"name": "WIDTH", "type": "integer", "value": "8"}]
    entity: str
    architecture: str
    testbench: Optional[str] = None


class VHDLGenerator:
    """Generates VHDL code from natural language descriptions"""
    
    def __init__(self):
        self.templates = {
            "adder": self._generate_adder,
            "counter": self._generate_counter,
            "register": self._generate_register,
            "multiplexer": self._generate_multiplexer,
            "decoder": self._generate_decoder,
            "fsm": self._generate_fsm,
        }
    
    def generate_from_natural_language(self, description: str) -> VHDLModule:
        """Generate VHDL module from natural language description"""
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
    
    def _generate_adder(self, name: str, params: Dict) -> VHDLModule:
        """Generate adder module"""
        width = params.get('width', 8)
        
        ports = [
            {"name": "a", "direction": "in", "type": f"std_logic_vector({width-1} downto 0)"},
            {"name": "b", "direction": "in", "type": f"std_logic_vector({width-1} downto 0)"},
            {"name": "cin", "direction": "in", "type": "std_logic"},
            {"name": "sum", "direction": "out", "type": f"std_logic_vector({width-1} downto 0)"},
            {"name": "cout", "direction": "out", "type": "std_logic"}
        ]
        
        entity = f"""entity {name} is
    port (
        a    : in  std_logic_vector({width-1} downto 0);
        b    : in  std_logic_vector({width-1} downto 0);
        cin  : in  std_logic;
        sum  : out std_logic_vector({width-1} downto 0);
        cout : out std_logic
    );
end entity {name};"""
        
        architecture = f"""architecture rtl of {name} is
    signal temp_sum : std_logic_vector({width} downto 0);
begin
    -- {width}-bit Adder Implementation
    -- Implements: sum = a + b + cin
    -- Output: sum({width-1} downto 0), cout
    
    temp_sum <= ('0' & a) + ('0' & b) + ("0000000" & cin);
    sum <= temp_sum({width-1} downto 0);
    cout <= temp_sum({width});
end architecture rtl;"""
        
        testbench = self._generate_adder_testbench(name, width)
        
        return VHDLModule(name, ports, [], entity, architecture, testbench)
    
    def _generate_counter(self, name: str, params: Dict) -> VHDLModule:
        """Generate counter module"""
        width = params.get('width', 4)
        
        ports = [
            {"name": "clk", "direction": "in", "type": "std_logic"},
            {"name": "reset", "direction": "in", "type": "std_logic"},
            {"name": "enable", "direction": "in", "type": "std_logic"},
            {"name": "count", "direction": "out", "type": f"std_logic_vector({width-1} downto 0)"}
        ]
        
        entity = f"""entity {name} is
    port (
        clk     : in  std_logic;
        reset   : in  std_logic;
        enable  : in  std_logic;
        count   : out std_logic_vector({width-1} downto 0)
    );
end entity {name};"""
        
        architecture = f"""architecture rtl of {name} is
    signal count_reg : std_logic_vector({width-1} downto 0);
begin
    -- {width}-bit Counter Implementation
    -- Features: reset, enable control
    -- Counts up on positive clock edge when enabled
    
    process(clk, reset)
    begin
        if reset = '1' then
            count_reg <= (others => '0');
        elsif rising_edge(clk) then
            if enable = '1' then
                count_reg <= count_reg + 1;
            end if;
        end if;
    end process;
    
    count <= count_reg;
end architecture rtl;"""
        
        testbench = self._generate_counter_testbench(name, width)
        
        return VHDLModule(name, ports, [], entity, architecture, testbench)
    
    def _generate_register(self, name: str, params: Dict) -> VHDLModule:
        """Generate register module"""
        width = params.get('width', 8)
        
        ports = [
            {"name": "clk", "direction": "in", "type": "std_logic"},
            {"name": "reset", "direction": "in", "type": "std_logic"},
            {"name": "enable", "direction": "in", "type": "std_logic"},
            {"name": "data_in", "direction": "in", "type": f"std_logic_vector({width-1} downto 0)"},
            {"name": "data_out", "direction": "out", "type": f"std_logic_vector({width-1} downto 0)"}
        ]
        
        entity = f"""entity {name} is
    port (
        clk      : in  std_logic;
        reset    : in  std_logic;
        enable   : in  std_logic;
        data_in  : in  std_logic_vector({width-1} downto 0);
        data_out : out std_logic_vector({width-1} downto 0)
    );
end entity {name};"""
        
        architecture = f"""architecture rtl of {name} is
    signal data_reg : std_logic_vector({width-1} downto 0);
begin
    -- {width}-bit Register Implementation
    -- Features: reset, enable control
    -- Stores data on positive clock edge when enabled
    
    process(clk, reset)
    begin
        if reset = '1' then
            data_reg <= (others => '0');
        elsif rising_edge(clk) then
            if enable = '1' then
                data_reg <= data_in;
            end if;
        end if;
    end process;
    
    data_out <= data_reg;
end architecture rtl;"""
        
        testbench = self._generate_register_testbench(name, width)
        
        return VHDLModule(name, ports, [], entity, architecture, testbench)
    
    def _generate_multiplexer(self, name: str, params: Dict) -> VHDLModule:
        """Generate multiplexer module"""
        width = params.get('width', 8)
        num_inputs = 4  # Default 4:1 mux
        
        ports = [
            {"name": "sel", "direction": "in", "type": "std_logic_vector(1 downto 0)"},
            {"name": "data_out", "direction": "out", "type": f"std_logic_vector({width-1} downto 0)"}
        ]
        
        # Add data inputs
        for i in range(num_inputs):
            ports.append({"name": f"data{i}", "direction": "in", "type": f"std_logic_vector({width-1} downto 0)"})
        
        entity = f"""entity {name} is
    port (
        sel      : in  std_logic_vector(1 downto 0);
        data_out : out std_logic_vector({width-1} downto 0);
        data0    : in  std_logic_vector({width-1} downto 0);
        data1    : in  std_logic_vector({width-1} downto 0);
        data2    : in  std_logic_vector({width-1} downto 0);
        data3    : in  std_logic_vector({width-1} downto 0)
    );
end entity {name};"""
        
        architecture = f"""architecture rtl of {name} is
begin
    -- {num_inputs}:1 Multiplexer Implementation ({width}-bit)
    -- Selects one of {num_inputs} inputs based on sel(1 downto 0)
    
    process(sel, data0, data1, data2, data3)
    begin
        case sel is
            when "00" => data_out <= data0;
            when "01" => data_out <= data1;
            when "10" => data_out <= data2;
            when "11" => data_out <= data3;
            when others => data_out <= (others => '0');
        end case;
    end process;
end architecture rtl;"""
        
        testbench = self._generate_mux_testbench(name, width, num_inputs)
        
        return VHDLModule(name, ports, [], entity, architecture, testbench)
    
    def _generate_decoder(self, name: str, params: Dict) -> VHDLModule:
        """Generate decoder module"""
        width = params.get('width', 4)
        num_outputs = 2 ** width
        
        ports = [
            {"name": "enable", "direction": "in", "type": "std_logic"},
            {"name": "data_in", "direction": "in", "type": f"std_logic_vector({width-1} downto 0)"},
            {"name": "data_out", "direction": "out", "type": f"std_logic_vector({num_outputs-1} downto 0)"}
        ]
        
        entity = f"""entity {name} is
    port (
        enable   : in  std_logic;
        data_in  : in  std_logic_vector({width-1} downto 0);
        data_out : out std_logic_vector({num_outputs-1} downto 0)
    );
end entity {name};"""
        
        architecture = f"""architecture rtl of {name} is
begin
    -- {width}-to-{num_outputs} Decoder Implementation
    -- Decodes {width}-bit input to {num_outputs}-bit one-hot output
    
    process(enable, data_in)
    begin
        if enable = '1' then
            data_out <= (others => '0');
            data_out(to_integer(unsigned(data_in))) <= '1';
        else
            data_out <= (others => '0');
        end if;
    end process;
end architecture rtl;"""
        
        testbench = self._generate_decoder_testbench(name, width, num_outputs)
        
        return VHDLModule(name, ports, [], entity, architecture, testbench)
    
    def _generate_fsm(self, name: str, params: Dict) -> VHDLModule:
        """Generate simple FSM module"""
        width = params.get('width', 4)
        
        ports = [
            {"name": "clk", "direction": "in", "type": "std_logic"},
            {"name": "reset", "direction": "in", "type": "std_logic"},
            {"name": "enable", "direction": "in", "type": "std_logic"},
            {"name": "state", "direction": "out", "type": f"std_logic_vector({width-1} downto 0)"}
        ]
        
        entity = f"""entity {name} is
    port (
        clk     : in  std_logic;
        reset   : in  std_logic;
        enable  : in  std_logic;
        state   : out std_logic_vector({width-1} downto 0)
    );
end entity {name};"""
        
        architecture = f"""architecture rtl of {name} is
    -- State definitions
    constant IDLE   : std_logic_vector({width-1} downto 0) := "0000";
    constant STATE1 : std_logic_vector({width-1} downto 0) := "0001";
    constant STATE2 : std_logic_vector({width-1} downto 0) := "0010";
    constant STATE3 : std_logic_vector({width-1} downto 0) := "0011";
    
    signal current_state, next_state : std_logic_vector({width-1} downto 0);
begin
    -- Simple {width}-bit FSM Implementation
    -- 4-state FSM: IDLE -> STATE1 -> STATE2 -> STATE3 -> IDLE
    
    -- State register
    process(clk, reset)
    begin
        if reset = '1' then
            current_state <= IDLE;
        elsif rising_edge(clk) then
            if enable = '1' then
                current_state <= next_state;
            end if;
        end if;
    end process;
    
    -- Next state logic
    process(current_state)
    begin
        case current_state is
            when IDLE   => next_state <= STATE1;
            when STATE1 => next_state <= STATE2;
            when STATE2 => next_state <= STATE3;
            when STATE3 => next_state <= IDLE;
            when others => next_state <= IDLE;
        end case;
    end process;
    
    state <= current_state;
end architecture rtl;"""
        
        testbench = self._generate_fsm_testbench(name, width)
        
        return VHDLModule(name, ports, [], entity, architecture, testbench)
    
    def _generate_generic_module(self, name: str, description: str, params: Dict) -> VHDLModule:
        """Generate a generic module based on description"""
        width = params.get('width', 8)
        
        ports = [
            {"name": "clk", "direction": "in", "type": "std_logic"},
            {"name": "reset", "direction": "in", "type": "std_logic"},
            {"name": "data_in", "direction": "in", "type": f"std_logic_vector({width-1} downto 0)"},
            {"name": "data_out", "direction": "out", "type": f"std_logic_vector({width-1} downto 0)"}
        ]
        
        entity = f"""entity {name} is
    port (
        clk      : in  std_logic;
        reset    : in  std_logic;
        data_in  : in  std_logic_vector({width-1} downto 0);
        data_out : out std_logic_vector({width-1} downto 0)
    );
end entity {name};"""
        
        architecture = f"""architecture rtl of {name} is
    signal data_reg : std_logic_vector({width-1} downto 0);
begin
    -- Generic {width}-bit Module
    -- Generated from: {description}
    -- TODO: Implement specific functionality
    
    process(clk, reset)
    begin
        if reset = '1' then
            data_reg <= (others => '0');
        elsif rising_edge(clk) then
            data_reg <= data_in;  -- Placeholder logic
        end if;
    end process;
    
    data_out <= data_reg;
end architecture rtl;"""
        
        return VHDLModule(name, ports, [], entity, architecture)
    
    def _generate_adder_testbench(self, name: str, width: int) -> str:
        """Generate testbench for adder"""
        return f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity {name}_tb is
end entity {name}_tb;

architecture testbench of {name}_tb is
    signal a, b : std_logic_vector({width-1} downto 0);
    signal cin : std_logic;
    signal sum : std_logic_vector({width-1} downto 0);
    signal cout : std_logic;
    
    component {name} is
        port (
            a    : in  std_logic_vector({width-1} downto 0);
            b    : in  std_logic_vector({width-1} downto 0);
            cin  : in  std_logic;
            sum  : out std_logic_vector({width-1} downto 0);
            cout : out std_logic
        );
    end component;
    
begin
    dut : {name}
        port map (
            a => a,
            b => b,
            cin => cin,
            sum => sum,
            cout => cout
        );
    
    process
    begin
        -- Test cases
        a <= (others => '0'); b <= (others => '0'); cin <= '0';
        wait for 10 ns;
        report "a=" & to_string(a) & ", b=" & to_string(b) & ", cin=" & std_logic'image(cin) & 
               ", sum=" & to_string(sum) & ", cout=" & std_logic'image(cout);
        
        a <= (0 => '1', others => '0'); b <= (0 => '1', others => '0'); cin <= '0';
        wait for 10 ns;
        report "a=" & to_string(a) & ", b=" & to_string(b) & ", cin=" & std_logic'image(cin) & 
               ", sum=" & to_string(sum) & ", cout=" & std_logic'image(cout);
        
        a <= (others => '1'); b <= (0 => '1', others => '0'); cin <= '0';
        wait for 10 ns;
        report "a=" & to_string(a) & ", b=" & to_string(b) & ", cin=" & std_logic'image(cin) & 
               ", sum=" & to_string(sum) & ", cout=" & std_logic'image(cout);
        
        wait;
    end process;
end architecture testbench;"""
    
    def _generate_counter_testbench(self, name: str, width: int) -> str:
        """Generate testbench for counter"""
        return f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity {name}_tb is
end entity {name}_tb;

architecture testbench of {name}_tb is
    signal clk, reset, enable : std_logic;
    signal count : std_logic_vector({width-1} downto 0);
    
    component {name} is
        port (
            clk     : in  std_logic;
            reset   : in  std_logic;
            enable  : in  std_logic;
            count   : out std_logic_vector({width-1} downto 0)
        );
    end component;
    
begin
    dut : {name}
        port map (
            clk => clk,
            reset => reset,
            enable => enable,
            count => count
        );
    
    -- Clock generation
    process
    begin
        clk <= '0';
        wait for 5 ns;
        clk <= '1';
        wait for 5 ns;
    end process;
    
    process
    begin
        reset <= '1'; enable <= '0';
        wait for 20 ns;
        reset <= '0'; enable <= '1';
        wait for 100 ns;
        enable <= '0';
        wait for 50 ns;
        enable <= '1';
        wait for 100 ns;
        wait;
    end process;
end architecture testbench;"""
    
    def _generate_register_testbench(self, name: str, width: int) -> str:
        """Generate testbench for register"""
        return f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity {name}_tb is
end entity {name}_tb;

architecture testbench of {name}_tb is
    signal clk, reset, enable : std_logic;
    signal data_in, data_out : std_logic_vector({width-1} downto 0);
    
    component {name} is
        port (
            clk      : in  std_logic;
            reset    : in  std_logic;
            enable   : in  std_logic;
            data_in  : in  std_logic_vector({width-1} downto 0);
            data_out : out std_logic_vector({width-1} downto 0)
        );
    end component;
    
begin
    dut : {name}
        port map (
            clk => clk,
            reset => reset,
            enable => enable,
            data_in => data_in,
            data_out => data_out
        );
    
    -- Clock generation
    process
    begin
        clk <= '0';
        wait for 5 ns;
        clk <= '1';
        wait for 5 ns;
    end process;
    
    process
    begin
        reset <= '1'; enable <= '0'; data_in <= (others => '0');
        wait for 20 ns;
        reset <= '0'; enable <= '1'; data_in <= "10101010";
        wait for 10 ns;
        data_in <= "11110000";
        wait for 10 ns;
        enable <= '0'; data_in <= "00001111";
        wait for 10 ns;
        enable <= '1';
        wait for 20 ns;
        wait;
    end process;
end architecture testbench;"""
    
    def _generate_mux_testbench(self, name: str, width: int, num_inputs: int) -> str:
        """Generate testbench for multiplexer"""
        data_inputs = ", ".join([f"data{i}" for i in range(num_inputs)])
        return f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity {name}_tb is
end entity {name}_tb;

architecture testbench of {name}_tb is
    signal sel : std_logic_vector(1 downto 0);
    signal {data_inputs} : std_logic_vector({width-1} downto 0);
    signal data_out : std_logic_vector({width-1} downto 0);
    
    component {name} is
        port (
            sel      : in  std_logic_vector(1 downto 0);
            data_out : out std_logic_vector({width-1} downto 0);
            data0    : in  std_logic_vector({width-1} downto 0);
            data1    : in  std_logic_vector({width-1} downto 0);
            data2    : in  std_logic_vector({width-1} downto 0);
            data3    : in  std_logic_vector({width-1} downto 0)
        );
    end component;
    
begin
    dut : {name}
        port map (
            sel => sel,
            data_out => data_out,
            data0 => data0, data1 => data1, data2 => data2, data3 => data3
        );
    
    process
    begin
        data0 <= (0 => '1', others => '0');
        data1 <= (1 => '1', others => '0');
        data2 <= (2 => '1', others => '0');
        data3 <= (3 => '1', others => '0');
        
        sel <= "00"; wait for 10 ns;
        report "sel=" & to_string(sel) & ", data_out=" & to_string(data_out);
        
        sel <= "01"; wait for 10 ns;
        report "sel=" & to_string(sel) & ", data_out=" & to_string(data_out);
        
        sel <= "10"; wait for 10 ns;
        report "sel=" & to_string(sel) & ", data_out=" & to_string(data_out);
        
        sel <= "11"; wait for 10 ns;
        report "sel=" & to_string(sel) & ", data_out=" & to_string(data_out);
        
        wait;
    end process;
end architecture testbench;"""
    
    def _generate_decoder_testbench(self, name: str, width: int, num_outputs: int) -> str:
        """Generate testbench for decoder"""
        return f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity {name}_tb is
end entity {name}_tb;

architecture testbench of {name}_tb is
    signal enable : std_logic;
    signal data_in : std_logic_vector({width-1} downto 0);
    signal data_out : std_logic_vector({num_outputs-1} downto 0);
    
    component {name} is
        port (
            enable   : in  std_logic;
            data_in  : in  std_logic_vector({width-1} downto 0);
            data_out : out std_logic_vector({num_outputs-1} downto 0)
        );
    end component;
    
begin
    dut : {name}
        port map (
            enable => enable,
            data_in => data_in,
            data_out => data_out
        );
    
    process
    begin
        enable <= '0'; data_in <= (others => '0');
        wait for 10 ns;
        enable <= '1';
        
        for i in 0 to {num_outputs-1} loop
            data_in <= std_logic_vector(to_unsigned(i, {width}));
            wait for 10 ns;
            report "enable=" & std_logic'image(enable) & ", data_in=" & to_string(data_in) & 
                   ", data_out=" & to_string(data_out);
        end loop;
        
        wait;
    end process;
end architecture testbench;"""
    
    def _generate_fsm_testbench(self, name: str, width: int) -> str:
        """Generate testbench for FSM"""
        return f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity {name}_tb is
end entity {name}_tb;

architecture testbench of {name}_tb is
    signal clk, reset, enable : std_logic;
    signal state : std_logic_vector({width-1} downto 0);
    
    component {name} is
        port (
            clk     : in  std_logic;
            reset   : in  std_logic;
            enable  : in  std_logic;
            state   : out std_logic_vector({width-1} downto 0)
        );
    end component;
    
begin
    dut : {name}
        port map (
            clk => clk,
            reset => reset,
            enable => enable,
            state => state
        );
    
    -- Clock generation
    process
    begin
        clk <= '0';
        wait for 5 ns;
        clk <= '1';
        wait for 5 ns;
    end process;
    
    process
    begin
        reset <= '1'; enable <= '0';
        wait for 20 ns;
        reset <= '0'; enable <= '1';
        wait for 100 ns;
        enable <= '0';
        wait for 50 ns;
        enable <= '1';
        wait for 100 ns;
        wait;
    end process;
end architecture testbench;"""
