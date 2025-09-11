# RTL Code Assistant

An AI-powered tool for generating, analyzing, and refactoring Verilog/VHDL code from natural language descriptions.

## Features

### 🚀 Code Generation
- **Natural Language to RTL**: Convert plain English descriptions to Verilog/VHDL modules
- **Multiple Module Types**: Adders, counters, registers, multiplexers, decoders, FSMs
- **Automatic Testbench Generation**: Generate comprehensive testbenches for your modules
- **Both Verilog and VHDL Support**: Generate code in your preferred language

### 🔍 Code Analysis
- **Error Detection**: Find undefined signals, sensitivity list issues, and common mistakes
- **Best Practice Checks**: Verify proper use of blocking vs non-blocking assignments
- **Code Quality Metrics**: Get detailed analysis of your RTL code

### 🎨 Code Formatting & Refactoring
- **Auto-formatting**: Clean up indentation and spacing
- **Comment Generation**: Add helpful comments to improve readability
- **Code Refactoring**: Improve code structure and maintainability

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/RTL-code-assistant.git
cd RTL-code-assistant
```

2. Install dependencies:
```bash
conda create -n rtl-assistant python=3.10
conda activate rtl-assistant
pip install -r requirements.txt
```

3. Make the CLI executable:
```bash
chmod +x rtl_assistant.py
```

## Quick Start

### Generate Code from Natural Language

```bash
# Generate a 4-bit counter with reset and enable
python rtl_assistant.py generate "4-bit counter with reset and enable"

# Generate an 8-bit adder with testbench
python rtl_assistant.py generate "8-bit adder with carry in and carry out" --testbench

# Generate VHDL code
python rtl_assistant.py generate "16-bit register with enable" --language vhdl

# Save to file and analyze
python rtl_assistant.py generate "4:1 multiplexer with 8-bit data" -o mux.v --analyze
```

### Analyze Existing Code

```bash
# Analyze Verilog file for issues
python rtl_assistant.py analyze my_module.v

# Format and add comments
python rtl_assistant.py analyze my_module.v --format --comments

# Format code and save to new file
python rtl_assistant.py format my_module.v -o my_module_formatted.v
```

### Interactive Demo

```bash
# Run interactive demo with examples
python rtl_assistant.py demo
```

## Examples

### 1. 4-bit Counter
**Input**: "4-bit counter with reset and enable"

**Generated Verilog**:
```verilog
module counter_4bit (
    input clk,
    input reset,
    input enable,
    output [3:0] count
);

reg [3:0] count_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        count_reg <= 4'b0;
    else if (enable)
        count_reg <= count_reg + 1'b1;
end

assign count = count_reg;
endmodule
```

### 2. 8-bit Adder
**Input**: "8-bit adder with carry in and carry out"

**Generated Verilog**:
```verilog
module adder_8bit (
    input [7:0] a,
    input [7:0] b,
    input cin,
    output [7:0] sum,
    output cout
);

wire [8:0] temp_sum;
assign temp_sum = a + b + cin;
assign sum = temp_sum[7:0];
assign cout = temp_sum[8];
endmodule
```

### 3. VHDL Counter
**Input**: "4-bit counter with reset and enable" (VHDL)

**Generated VHDL**:
```vhdl
entity counter_4bit is
    port (
        clk     : in  std_logic;
        reset   : in  std_logic;
        enable  : in  std_logic;
        count   : out std_logic_vector(3 downto 0)
    );
end entity counter_4bit;

architecture rtl of counter_4bit is
    signal count_reg : std_logic_vector(3 downto 0);
begin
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
end architecture rtl;
```

## Supported Module Types

| Module Type | Description | Example Input |
|-------------|-------------|---------------|
| **Adder** | Arithmetic addition | "8-bit adder with carry" |
| **Counter** | Counting circuits | "4-bit counter with reset" |
| **Register** | Data storage | "16-bit register with enable" |
| **Multiplexer** | Data selection | "4:1 multiplexer with 8-bit data" |
| **Decoder** | Address decoding | "3-to-8 decoder with enable" |
| **FSM** | State machines | "4-state FSM with reset" |

## Code Analysis Features

### Error Detection
- ❌ **Undefined Signals**: Find signals used but not declared
- ⚠️ **Sensitivity List Issues**: Check for incomplete sensitivity lists
- ⚠️ **Assignment Type Issues**: Verify blocking vs non-blocking assignments
- ℹ️ **Naming Conventions**: Suggest parameter naming improvements

### Example Analysis Output
```
❌ Line 15: Undefined signal 'undefined_signal'
   💡 Suggestion: Declare signal 'undefined_signal' as input, output, wire, or reg

⚠️ Line 8: Blocking assignment (=) used in sequential logic
   💡 Suggestion: Use non-blocking assignment (<=) for sequential logic to avoid race conditions

ℹ️ Line 3: Parameter name should be uppercase
   💡 Suggestion: Consider renaming 'width' to 'WIDTH'
```

## Command Line Interface

### Generate Command
```bash
./rtl_assistant.py generate [OPTIONS] DESCRIPTION

Options:
  -l, --language [verilog|vhdl]  Target language (default: verilog)
  -o, --output TEXT              Output file path
  -t, --testbench                Generate testbench
  -a, --analyze                  Analyze generated code for issues
```

### Analyze Command
```bash
./rtl_assistant.py analyze [OPTIONS] FILE_PATH

Options:
  -f, --format                   Format the code
  -c, --comments                 Add helpful comments
```

### Format Command
```bash
./rtl_assistant.py format [OPTIONS] FILE_PATH

Options:
  -o, --output TEXT              Output file path
```

## Project Structure

```
RTL-code-assistant/
├── src/
│   ├── generators/
│   │   ├── verilog_generator.py    # Verilog code generation
│   │   └── vhdl_generator.py       # VHDL code generation
│   ├── verifiers/
│   │   └── verilog_analyzer.py     # Code analysis and error detection
│   └── utils/
│       └── code_formatter.py       # Code formatting and refactoring
├── examples/                       # Example generated code
├── tests/                         # Unit tests
├── rtl_assistant.py              # Main CLI interface
├── requirements.txt               # Python dependencies
└── README.md                     # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with Python and the Rich library for beautiful CLI output
- Inspired by modern AI-assisted development tools
- Designed for hardware engineers and RTL designers

## Roadmap

- [ ] Support for more complex module types (FIFOs, RAMs, etc.)
- [ ] Integration with popular EDA tools
- [ ] Web-based interface
- [ ] Machine learning-based code suggestions
- [ ] Support for SystemVerilog
- [ ] Automatic synthesis and timing analysis

---

**Happy RTL Coding! 🚀**
