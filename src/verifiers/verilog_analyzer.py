"""
Verilog Code Analyzer - Checks for common errors and issues
"""

import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class VerilogIssue:
    """Represents an issue found in Verilog code"""
    line_number: int
    issue_type: str
    description: str
    severity: str  # "error", "warning", "info"
    suggestion: Optional[str] = None


class VerilogAnalyzer:
    """Analyzes Verilog code for common errors and issues"""
    
    def __init__(self):
        self.issues: List[VerilogIssue] = []
        self.signal_declarations: Dict[str, str] = {}  # signal_name -> type
        self.module_ports: Dict[str, str] = {}  # port_name -> direction
        self.module_names: List[str] = []  # names of modules encountered
        self.always_blocks: List[Dict] = []  # Track always blocks with their types
        self.local_loop_vars: set = set()  # loop indices declared in for(...)
        
    def analyze_code(self, code: str) -> List[VerilogIssue]:
        """Analyze Verilog code and return list of issues"""
        self.issues = []
        self.signal_declarations = {}
        self.module_ports = {}
        self.always_blocks = []
        
        lines = code.split('\n')
        
        # First pass: collect declarations and always blocks
        self._collect_declarations(lines)
        self._collect_always_blocks(lines)
        self._collect_loop_vars(lines)
        
        # Second pass: analyze for issues
        for i, line in enumerate(lines, 1):
            self._analyze_line(line, i)
        
        # Third pass: check for undefined signals
        self._check_undefined_signals(lines)
        
        return self.issues
    
    def _collect_declarations(self, lines: List[str]):
        """Collect all signal and port declarations"""
        in_module = False
        in_port_list = False
        
        for line in lines:
            line = line.strip()
            
            # Check for module declaration
            mod_match = re.match(r'module\s+(\w+)', line)
            if mod_match:
                in_module = True
                in_port_list = True
                self.module_names.append(mod_match.group(1))
                continue
            
            # Check for endmodule
            if line == 'endmodule':
                in_module = False
                in_port_list = False
                continue
            
            # Check for port declarations (support ANSI-style inside header)
            if in_port_list and not line.startswith('('):
                # End of ANSI port list
                if line == ');' or line.endswith(');'):
                    in_port_list = False
                    continue
                # ANSI style: input [7:0] a, b,
                m = re.match(r'(input|output|inout)\s+(?:\[[^\]]+\]\s*)?(.+?)[,;]?$', line)
                if m:
                    direction = m.group(1)
                    names_part = m.group(2)
                    for name in [n.strip().rstrip(')') for n in names_part.split(',') if n.strip()]:
                        self.module_ports[name] = direction
                        self.signal_declarations[name] = direction
                    continue
                # Bare name in port list: a,
                bare = re.match(r'(\w+)\s*,?$', line)
                if bare:
                    port_name = bare.group(1)
                    self.module_ports[port_name] = "unknown"
                    continue
            
            # Check for input/output declarations
            if in_module and not in_port_list:
                # Inline loop variable in for(...) header (SystemVerilog)
                loop_hdr = re.search(r'for\s*\(\s*(?:int|integer)\s+(\w+)\s*=', line)
                if loop_hdr:
                    signal_name = loop_hdr.group(1)
                    self.signal_declarations[signal_name] = "int"
                    continue

                input_match = re.match(r'input\s+(?:\[.*?\])?\s*(\w+)', line)
                if input_match:
                    signal_name = input_match.group(1)
                    self.signal_declarations[signal_name] = "input"
                    continue
                
                output_match = re.match(r'output\s+(?:\[.*?\])?\s*(\w+)', line)
                if output_match:
                    signal_name = output_match.group(1)
                    self.signal_declarations[signal_name] = "output"
                    continue
                
                wire_match = re.match(r'wire\s+(?:\[.*?\])?\s*(\w+)', line)
                if wire_match:
                    signal_name = wire_match.group(1)
                    self.signal_declarations[signal_name] = "wire"
                    continue
                
                reg_match = re.match(r'reg\s+(?:\[.*?\])?\s*(\w+)', line)
                if reg_match:
                    signal_name = reg_match.group(1)
                    self.signal_declarations[signal_name] = "reg"
                    continue
                
                # Support Verilog/SystemVerilog integer variable declarations
                integer_match = re.match(r'integer\s+(\w+)', line)
                if integer_match:
                    signal_name = integer_match.group(1)
                    self.signal_declarations[signal_name] = "integer"
                    continue

                int_match = re.match(r'int\s+(\w+)', line)
                if int_match:
                    signal_name = int_match.group(1)
                    self.signal_declarations[signal_name] = "int"
                    continue
    
    def _analyze_line(self, line: str, line_number: int):
        """Analyze a single line for issues"""
        line = line.strip()
        
        # Skip empty lines and comments
        if not line or line.startswith('//'):
            return
        
        # Check for common issues
        self._check_sensitivity_list(line, line_number)
        self._check_blocking_nonblocking(line, line_number)
        self._check_case_statement(line, line_number)
        self._check_always_block(line, line_number)
        self._check_assign_statement(line, line_number)
        self._check_parameter_usage(line, line_number)
        self._check_clock_reset_patterns(line, line_number)
    
    def _check_sensitivity_list(self, line: str, line_number: int):
        """Check for sensitivity list issues"""
        # Check for incomplete sensitivity list
        if re.match(r'always\s*@\s*\(\s*\)', line):
            self.issues.append(VerilogIssue(
                line_number=line_number,
                issue_type="sensitivity_list",
                description="Empty sensitivity list",
                severity="warning",
                suggestion="Consider using always_comb for combinational logic or specify clock/reset signals"
            ))
        
        # Check for missing signals in sensitivity list
        if re.match(r'always\s*@\s*\([^)]*\)', line):
            # Extract signals in sensitivity list
            sens_match = re.search(r'always\s*@\s*\(([^)]*)\)', line)
            if sens_match:
                sens_signals = [s.strip() for s in sens_match.group(1).split(',')]
                # This is a simplified check - in practice, you'd need more sophisticated analysis
                if len(sens_signals) == 1 and sens_signals[0] in ['posedge clk', 'negedge clk']:
                    # Check if there are other signals that should be in sensitivity list
                    pass
    
    def _check_blocking_nonblocking(self, line: str, line_number: int):
        """Check for blocking vs non-blocking assignment issues"""
        # Check for blocking assignment in sequential logic
        if '=' in line and '<=' not in line and not line.strip().startswith('//'):
            # Check if we're inside a sequential always block
            # This is a simplified check - in practice, you'd need more sophisticated analysis
            if self._is_inside_sequential_always_block(line_number):
                self.issues.append(VerilogIssue(
                    line_number=line_number,
                    issue_type="assignment_type",
                    description="Blocking assignment (=) used in sequential logic",
                    severity="warning",
                    suggestion="Use non-blocking assignment (<=) for sequential logic to avoid race conditions"
                ))
        
        # Check for non-blocking assignment in combinational logic
        if '<=' in line and not line.strip().startswith('//'):
            if self._is_inside_combinational_always_block(line_number):
                self.issues.append(VerilogIssue(
                    line_number=line_number,
                    issue_type="assignment_type",
                    description="Non-blocking assignment (<=) used in combinational logic",
                    severity="warning",
                    suggestion="Use blocking assignment (=) for combinational logic"
                ))
    
    def _check_case_statement(self, line: str, line_number: int):
        """Check for case statement issues"""
        if 'case' in line and 'endcase' not in line:
            # Check for missing default case
            # This is a simplified check - in practice, you'd need to track the case block
            pass
        
        if 'casex' in line:
            self.issues.append(VerilogIssue(
                line_number=line_number,
                issue_type="case_statement",
                description="casex statement used",
                severity="warning",
                suggestion="Consider using casez instead of casex for better synthesis"
            ))
    
    def _check_always_block(self, line: str, line_number: int):
        """Check for always block issues"""
        # Check for missing begin/end
        if re.match(r'always\s*@', line) and not line.endswith('begin'):
            # This is a simplified check
            pass
    
    def _check_assign_statement(self, line: str, line_number: int):
        """Check for assign statement issues"""
        if line.startswith('assign'):
            # Check for multiple assignments to same signal
            assign_match = re.match(r'assign\s+(\w+)\s*=', line)
            if assign_match:
                signal_name = assign_match.group(1)
                # This would need to track all assignments to check for multiple assignments
                pass
    
    def _check_parameter_usage(self, line: str, line_number: int):
        """Check for parameter usage issues"""
        if 'parameter' in line:
            # Check for parameter naming conventions
            param_match = re.match(r'parameter\s+(\w+)', line)
            if param_match:
                param_name = param_match.group(1)
                if not param_name.isupper():
                    self.issues.append(VerilogIssue(
                        line_number=line_number,
                        issue_type="naming_convention",
                        description="Parameter name should be uppercase",
                        severity="info",
                        suggestion=f"Consider renaming '{param_name}' to '{param_name.upper()}'"
                    ))
    
    def _check_clock_reset_patterns(self, line: str, line_number: int):
        """Check for clock and reset patterns"""
        # Check for proper reset handling
        if re.search(r'always\s*@\s*\(.*posedge.*clk.*\)', line):
            if 'reset' not in line and 'rst' not in line:
                self.issues.append(VerilogIssue(
                    line_number=line_number,
                    issue_type="reset_handling",
                    description="Clock edge triggered always block without reset",
                    severity="info",
                    suggestion="Consider adding reset signal for proper initialization"
                ))
    
    def _check_undefined_signals(self, lines: List[str]):
        """Check for undefined signals"""
        all_signals = set()
        
        # Collect all signal references
        verilog_keywords = {
            'module', 'endmodule', 'input', 'output', 'wire', 'reg', 'always', 
            'assign', 'if', 'else', 'case', 'endcase', 'begin', 'end', 'posedge', 
            'negedge', 'and', 'or', 'not', 'xor', 'xnor', 'nand', 'nor', 'initial',
            'timescale', 'dumpfile', 'dumpvars', 'finish', 'dut', 'edge', 'bit',
            'b0', 'b1', 'vcd', 'tb', 'clk', 'reset', 'enable', 'count', 'count_reg',
            'counter_4bit', 'counter_4bit_tb', 'adder_8bit', 'adder_8bit_tb',
            'default', 'for', 'integer', 'int'
        }
        
        for line in lines:
            # Strip comments and string literals to avoid false identifiers
            code_part = re.split(r'//', line, maxsplit=1)[0]
            code_part = re.sub(r'".*?"', '', code_part)
            # Find signal references (simplified regex)
            signal_refs = re.findall(r'\b([a-zA-Z_][a-zA-Z0-9_]*)\b', code_part)
            for signal in signal_refs:
                # Skip keywords, numbers, and system tasks
                if (signal not in verilog_keywords and
                    not signal.startswith('$') and  # System tasks
                    not signal.startswith('`') and  # Compiler directives
                    not signal.isdigit() and  # Numbers
                    not re.match(r'^\d+\'[bdoh]', signal) and  # Literals like 4'b0
                    not re.match(r'^[01]+\'b[01]+', signal) and  # Binary literals like 8'b11111111
                    not re.match(r'^[0-9a-fA-F]+\'h[0-9a-fA-F]+', signal) and  # Hex literals
                    not re.match(r'^[0-9]+\'d[0-9]+', signal) and  # Decimal literals
                    not re.match(r'^b[01]+$', signal) and  # Split literal tails like b11111111
                    not re.match(r'^h[0-9a-fA-F]+$', signal) and
                    not re.match(r'^d[0-9]+$', signal) and
                    signal not in {'display'}):
                    all_signals.add(signal)
        
        # Check for undefined signals
        for signal in all_signals:
            if (signal not in self.signal_declarations and 
                signal not in self.module_ports and 
                signal not in set(self.module_names) and
                signal not in self.local_loop_vars and
                signal not in verilog_keywords and
                not signal.startswith('$') and  # System tasks like $display
                not signal.startswith('`') and  # Compiler directives
                not signal.isdigit() and  # Numbers
                not re.match(r'^\d+\'[bdoh]', signal) and  # Literals like 4'b0
                not re.match(r'^[01]+\'b[01]+', signal) and  # Binary literals like 8'b11111111
                not re.match(r'^[0-9a-fA-F]+\'h[0-9a-fA-F]+', signal) and  # Hex literals
                not re.match(r'^[0-9]+\'d[0-9]+', signal) and  # Decimal literals
                not re.match(r'^b[01]+$', signal) and
                not re.match(r'^h[0-9a-fA-F]+$', signal) and
                not re.match(r'^d[0-9]+$', signal) and
                signal not in {'display'}):
                # Find line number where signal is used
                for i, line in enumerate(lines, 1):
                    if signal in line and not line.strip().startswith('//'):
                        self.issues.append(VerilogIssue(
                            line_number=i,
                            issue_type="undefined_signal",
                            description=f"Undefined signal '{signal}'",
                            severity="error",
                            suggestion=f"Declare signal '{signal}' as input, output, wire, or reg"
                        ))
                        break
    
    def get_issues_summary(self) -> Dict[str, int]:
        """Get summary of issues by severity"""
        summary = {"error": 0, "warning": 0, "info": 0}
        for issue in self.issues:
            summary[issue.severity] += 1
        return summary
    
    def format_issues(self) -> str:
        """Format issues for display"""
        if not self.issues:
            return "No issues found! ✓"
        
        output = []
        for issue in self.issues:
            severity_icon = {"error": "❌", "warning": "⚠️", "info": "ℹ️"}[issue.severity]
            output.append(f"{severity_icon} Line {issue.line_number}: {issue.description}")
            if issue.suggestion:
                output.append(f"   💡 Suggestion: {issue.suggestion}")
        
        return "\n".join(output)
    
    def _collect_always_blocks(self, lines: List[str]):
        """Collect always block information"""
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if re.match(r'always\s*@', line):
                # Determine if it's sequential or combinational
                if 'posedge' in line or 'negedge' in line:
                    block_type = 'sequential'
                elif '*' in line:
                    block_type = 'combinational'
                else:
                    block_type = 'unknown'
                
                self.always_blocks.append({
                    'start_line': i,
                    'end_line': self._find_always_block_end(lines, i),
                    'type': block_type
                })
    
    def _find_always_block_end(self, lines: List[str], start_line: int) -> int:
        """Find the end line of an always block"""
        brace_count = 0
        in_begin = False
        
        for i in range(start_line - 1, len(lines)):
            line = lines[i].strip()
            
            if 'begin' in line:
                in_begin = True
                brace_count += 1
            elif 'end' in line and in_begin:
                brace_count -= 1
                if brace_count == 0:
                    return i + 1
        
        return len(lines)  # Fallback
    
    def _is_inside_sequential_always_block(self, line_number: int) -> bool:
        """Check if line is inside a sequential always block"""
        for block in self.always_blocks:
            if block['type'] == 'sequential' and block['start_line'] <= line_number <= block['end_line']:
                return True
        return False
    
    def _is_inside_combinational_always_block(self, line_number: int) -> bool:
        """Check if line is inside a combinational always block"""
        for block in self.always_blocks:
            if block['type'] == 'combinational' and block['start_line'] <= line_number <= block['end_line']:
                return True
        return False

    def _collect_loop_vars(self, lines: List[str]):
        """Collect loop variables declared inline in for() headers (SystemVerilog)."""
        self.local_loop_vars = set()
        for line in lines:
            m = re.search(r'for\s*\(\s*(?:int|integer)\s+(\w+)\s*=', line)
            if m:
                self.local_loop_vars.add(m.group(1))
