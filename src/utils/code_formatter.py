"""
Code Formatter - Formats and refactors Verilog code
"""

import re
from typing import List, Tuple, Optional


class VerilogFormatter:
    """Formats and refactors Verilog code"""
    
    def __init__(self):
        self.indent_level = 0
        self.indent_size = 2
    
    def format_code(self, code: str) -> str:
        """Format Verilog code with proper indentation and spacing"""
        lines = code.split('\n')
        formatted_lines = []
        self.indent_level = 0
        
        for line in lines:
            formatted_line = self._format_line(line)
            if formatted_line:
                formatted_lines.append(formatted_line)
        
        return '\n'.join(formatted_lines)
    
    def _format_line(self, line: str) -> str:
        """Format a single line"""
        line = line.strip()
        
        if not line or line.startswith('//'):
            return line
        
        # Handle end statements (decrease indent)
        if line.startswith(('end', 'endcase', 'endmodule')):
            self.indent_level = max(0, self.indent_level - 1)
        
        # Add indentation
        indented_line = ' ' * (self.indent_level * self.indent_size) + line
        
        # Handle begin statements (increase indent for next line)
        if line.endswith('begin'):
            self.indent_level += 1
        
        return indented_line
    
    def add_comments(self, code: str) -> str:
        """Add helpful comments to Verilog code"""
        lines = code.split('\n')
        commented_lines = []
        
        for i, line in enumerate(lines):
            commented_lines.append(line)
            
            # Add comments for module declaration
            if re.match(r'module\s+\w+', line.strip()):
                commented_lines.append('// Module: ' + re.search(r'module\s+(\w+)', line).group(1))
            
            # Add comments for always blocks
            elif re.match(r'always\s*@', line.strip()):
                if 'posedge' in line or 'negedge' in line:
                    commented_lines.append('// Sequential logic block')
                else:
                    commented_lines.append('// Combinational logic block')
            
            # Add comments for assign statements
            elif line.strip().startswith('assign'):
                commented_lines.append('// Continuous assignment')
            
            # Add comments for case statements
            elif 'case' in line and 'endcase' not in line:
                commented_lines.append('// Case statement')
        
        return '\n'.join(commented_lines)
    
    def refactor_code(self, code: str) -> str:
        """Refactor Verilog code for better readability and maintainability"""
        # Add proper spacing around operators
        code = re.sub(r'(\w+)([=<>!&|^]+)(\w+)', r'\1 \2 \3', code)
        
        # Add proper spacing around parentheses
        code = re.sub(r'(\w+)\s*\(\s*', r'\1 (', code)
        code = re.sub(r'\s*\)\s*', r') ', code)
        
        # Add proper spacing around brackets
        code = re.sub(r'\[\s*', r'[', code)
        code = re.sub(r'\s*\]', r']', code)
        
        # Format module ports
        code = self._format_module_ports(code)
        
        # Format always blocks
        code = self._format_always_blocks(code)
        
        return code
    
    def _format_module_ports(self, code: str) -> str:
        """Format module port declarations"""
        lines = code.split('\n')
        formatted_lines = []
        in_port_list = False
        port_lines = []
        
        for line in lines:
            if re.match(r'module\s+\w+', line.strip()):
                formatted_lines.append(line)
                in_port_list = True
                continue
            
            if line.strip() == ');' and in_port_list:
                # Format port list
                for port_line in port_lines:
                    if port_line.strip():
                        formatted_lines.append('    ' + port_line.strip())
                formatted_lines.append(');')
                in_port_list = False
                port_lines = []
                continue
            
            if in_port_list:
                port_lines.append(line)
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def _format_always_blocks(self, code: str) -> str:
        """Format always blocks with proper indentation"""
        lines = code.split('\n')
        formatted_lines = []
        in_always_block = False
        always_indent = 0
        
        for line in lines:
            if re.match(r'always\s*@', line.strip()):
                formatted_lines.append(line)
                in_always_block = True
                always_indent = 1
                continue
            
            if in_always_block and line.strip() == 'end':
                formatted_lines.append('end')
                in_always_block = False
                always_indent = 0
                continue
            
            if in_always_block:
                indented_line = '    ' * always_indent + line.strip()
                formatted_lines.append(indented_line)
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def extract_ports(self, code: str) -> List[Tuple[str, str, str]]:
        """Extract port information from module"""
        ports = []
        lines = code.split('\n')
        in_port_list = False
        
        for line in lines:
            if re.match(r'module\s+\w+', line.strip()):
                in_port_list = True
                continue
            
            if line.strip() == ');' and in_port_list:
                break
            
            if in_port_list and line.strip():
                # Parse port declaration
                port_match = re.match(r'(\w+)\s*,\s*$', line.strip())
                if port_match:
                    ports.append((port_match.group(1), "unknown", "unknown"))
        
        return ports
    
    def generate_documentation(self, code: str) -> str:
        """Generate documentation for Verilog module"""
        lines = code.split('\n')
        doc_lines = []
        
        # Find module name
        module_name = None
        for line in lines:
            module_match = re.match(r'module\s+(\w+)', line.strip())
            if module_match:
                module_name = module_match.group(1)
                break
        
        if module_name:
            doc_lines.append(f"// {module_name} Module")
            doc_lines.append("// " + "=" * (len(module_name) + 8))
            doc_lines.append("")
        
        # Add port documentation
        ports = self.extract_ports(code)
        if ports:
            doc_lines.append("// Ports:")
            for port_name, direction, width in ports:
                doc_lines.append(f"//   {port_name}: {direction} {width}")
            doc_lines.append("")
        
        # Add functionality description
        doc_lines.append("// Description:")
        doc_lines.append("//   Generated by RTL Code Assistant")
        doc_lines.append("//   TODO: Add specific functionality description")
        doc_lines.append("")
        
        return '\n'.join(doc_lines)
