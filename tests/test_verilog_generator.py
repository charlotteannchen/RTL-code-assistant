"""
Tests for Verilog Generator
"""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from generators.verilog_generator import VerilogGenerator


class TestVerilogGenerator(unittest.TestCase):
    
    def setUp(self):
        self.generator = VerilogGenerator()
    
    def test_4bit_counter_generation(self):
        """Test 4-bit counter generation"""
        description = "4-bit counter with reset and enable"
        module = self.generator.generate_from_natural_language(description)
        
        self.assertEqual(module.name, "counter_4bit")
        self.assertEqual(len(module.ports), 4)
        self.assertIn("clk", [port["name"] for port in module.ports])
        self.assertIn("reset", [port["name"] for port in module.ports])
        self.assertIn("enable", [port["name"] for port in module.ports])
        self.assertIn("count", [port["name"] for port in module.ports])
        self.assertIsNotNone(module.testbench)
    
    def test_8bit_adder_generation(self):
        """Test 8-bit adder generation"""
        description = "8-bit adder with carry in and carry out"
        module = self.generator.generate_from_natural_language(description)
        
        self.assertEqual(module.name, "adder_8bit")
        self.assertEqual(len(module.ports), 5)
        self.assertIn("a", [port["name"] for port in module.ports])
        self.assertIn("b", [port["name"] for port in module.ports])
        self.assertIn("cin", [port["name"] for port in module.ports])
        self.assertIn("sum", [port["name"] for port in module.ports])
        self.assertIn("cout", [port["name"] for port in module.ports])
    
    def test_module_name_extraction(self):
        """Test module name extraction from descriptions"""
        test_cases = [
            ("4-bit counter", "counter_4bit"),
            ("8-bit adder", "adder_8bit"),
            ("16-bit register", "register_16bit"),
            ("simple module", "simple"),
        ]
        
        for description, expected_name in test_cases:
            with self.subTest(description=description):
                module = self.generator.generate_from_natural_language(description)
                self.assertEqual(module.name, expected_name)
    
    def test_width_extraction(self):
        """Test bit width extraction from descriptions"""
        test_cases = [
            ("4-bit counter", 4),
            ("8-bit adder", 8),
            ("16-bit register", 16),
            ("32-bit counter", 32),
        ]
        
        for description, expected_width in test_cases:
            with self.subTest(description=description):
                module = self.generator.generate_from_natural_language(description)
                # Check if width is reflected in port definitions
                count_port = next((port for port in module.ports if port["name"] == "count"), None)
                if count_port:
                    self.assertIn(str(expected_width-1), count_port["width"])


if __name__ == '__main__':
    unittest.main()
