"""
Tests for Verilog Analyzer
"""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from verifiers.verilog_analyzer import VerilogAnalyzer


class TestVerilogAnalyzer(unittest.TestCase):
    
    def setUp(self):
        self.analyzer = VerilogAnalyzer()
    
    def test_clean_code_analysis(self):
        """Test analysis of clean code with no issues"""
        clean_code = """
module test_module (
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
"""
        issues = self.analyzer.analyze_code(clean_code)
        # Should have minimal issues for clean code
        self.assertLessEqual(len(issues), 2)  # Allow for some minor warnings
    
    def test_undefined_signal_detection(self):
        """Test detection of undefined signals"""
        code_with_undefined = """
module test_module (
    input clk,
    input reset
);

reg [3:0] count_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        count_reg <= 4'b0;
    else
        count_reg <= undefined_signal + 1'b1;
end

endmodule
"""
        issues = self.analyzer.analyze_code(code_with_undefined)
        undefined_issues = [issue for issue in issues if issue.issue_type == "undefined_signal"]
        self.assertGreater(len(undefined_issues), 0)
    
    def test_blocking_assignment_in_sequential_logic(self):
        """Test detection of blocking assignment in sequential logic"""
        code_with_blocking = """
module test_module (
    input clk,
    input reset
);

reg [3:0] count_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        count_reg = 4'b0;  -- Blocking assignment in sequential logic
    else
        count_reg = count_reg + 1'b1;
end

endmodule
"""
        issues = self.analyzer.analyze_code(code_with_blocking)
        assignment_issues = [issue for issue in issues if issue.issue_type == "assignment_type"]
        self.assertGreater(len(assignment_issues), 0)
    
    def test_issues_summary(self):
        """Test issues summary generation"""
        code_with_issues = """
module test_module (
    input clk,
    input reset
);

reg [3:0] count_reg;

always @(posedge clk or posedge reset) begin
    if (reset)
        count_reg = 4'b0;  -- Blocking assignment
    else
        count_reg = undefined_signal + 1'b1;  -- Undefined signal
end

endmodule
"""
        issues = self.analyzer.analyze_code(code_with_issues)
        summary = self.analyzer.get_issues_summary()
        
        self.assertIn("error", summary)
        self.assertIn("warning", summary)
        self.assertIn("info", summary)
        self.assertGreater(sum(summary.values()), 0)


if __name__ == '__main__':
    unittest.main()
