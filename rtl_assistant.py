#!/usr/bin/env python3
"""
RTL Code Assistant - Main CLI Interface
AI-powered Verilog/VHDL code generation and analysis
"""

import click
import os
import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
from rich.prompt import Prompt, Confirm

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from generators.verilog_generator import VerilogGenerator
from generators.vhdl_generator import VHDLGenerator
from verifiers.verilog_analyzer import VerilogAnalyzer
from utils.code_formatter import VerilogFormatter
from utils.llm_refiner import LLMRefiner

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """RTL Code Assistant - AI-powered Verilog/VHDL code generation and analysis"""
    pass


@cli.command()
@click.argument('description')
@click.option('--language', '-l', type=click.Choice(['verilog', 'vhdl']), default='verilog', 
              help='Target language (verilog or vhdl)')
@click.option('--output', '-o', help='Output file path')
@click.option('--testbench', '-t', is_flag=True, help='Generate testbench')
@click.option('--analyze', '-a', is_flag=True, help='Analyze generated code for issues')
@click.option('--autofix', is_flag=True, help='Use LLM to auto-fix issues after analysis')
def generate(description, language, output, testbench, analyze, autofix):
    """Generate RTL code from natural language description"""
    
    console.print(f"\n[bold blue]Generating {language.upper()} code...[/bold blue]")
    console.print(f"[dim]Description: {description}[/dim]\n")
    
    try:
        if language == 'verilog':
            generator = VerilogGenerator()
            module = generator.generate_from_natural_language(description)
            
            # Generate complete module code
            module_code = f"""module {module.name} (
{_format_verilog_ports(module.ports)}
);
{module.body}
endmodule"""
            
            if testbench and module.testbench:
                module_code += f"\n\n{module.testbench}"
            
        else:  # VHDL
            generator = VHDLGenerator()
            module = generator.generate_from_natural_language(description)
            
            # Generate complete VHDL code
            module_code = f"""library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

{module.entity}

{module.architecture}"""
            
            if testbench and module.testbench:
                module_code += f"\n\n{module.testbench}"
        
        # Display generated code
        syntax = Syntax(module_code, language, theme="monokai", line_numbers=True)
        console.print(Panel(syntax, title=f"Generated {language.upper()} Code", border_style="green"))
        
        # Analyze code if requested
        issues_text = None
        if analyze and language == 'verilog':
            console.print("\n[bold yellow]Analyzing code for issues...[/bold yellow]")
            analyzer = VerilogAnalyzer()
            issues = analyzer.analyze_code(module_code)
            
            if issues:
                console.print("\n[bold red]Issues Found:[/bold red]")
                issues_text = analyzer.format_issues()
                console.print(issues_text)
            else:
                console.print("\n[bold green]✓ No issues found![/bold green]")

        # Autofix with LLM
        if autofix:
            try:
                if language != 'verilog':
                    console.print("[bold yellow]Autofix currently supports Verilog best. Proceeding anyway...[/bold yellow]")
                console.print("\n[bold blue]Refining code with LLM...[/bold blue]")
                refiner = LLMRefiner()
                refined = refiner.refine(description, language, module_code, issues_text or "")
                module_code = refined or module_code
            except Exception as e:
                console.print(f"[bold yellow]Autofix skipped:[/bold yellow] {e}")
        
        # Save to file if output specified
        if output:
            with open(output, 'w') as f:
                f.write(module_code)
            console.print(f"\n[bold green]Code saved to: {output}[/bold green]")
        
        # Interactive mode
        if not output:
            if Confirm.ask("\nWould you like to save this code to a file?"):
                filename = Prompt.ask("Enter filename", default=f"{module.name}.{language}")
                with open(filename, 'w') as f:
                    f.write(module_code)
                console.print(f"[bold green]Code saved to: {filename}[/bold green]")
    
    except Exception as e:
        console.print(f"[bold red]Error: {str(e)}[/bold red]")
        sys.exit(1)


@cli.command()
@click.argument('file_path')
@click.option('--format', '-f', is_flag=True, help='Format the code')
@click.option('--comments', '-c', is_flag=True, help='Add helpful comments')
@click.option('--autofix', is_flag=True, help='Use LLM to auto-fix detected issues')
def analyze(file_path, format, comments, autofix):
    """Analyze existing Verilog code for issues"""
    
    if not os.path.exists(file_path):
        console.print(f"[bold red]Error: File '{file_path}' not found[/bold red]")
        sys.exit(1)
    
    with open(file_path, 'r') as f:
        code = f.read()
    
    console.print(f"\n[bold blue]Analyzing: {file_path}[/bold blue]\n")
    
    # Format code if requested
    if format:
        console.print("[dim]Formatting code...[/dim]")
        formatter = VerilogFormatter()
        code = formatter.format_code(code)
        
        if comments:
            code = formatter.add_comments(code)
        
        # Save formatted code
        formatted_file = file_path.replace('.v', '_formatted.v')
        with open(formatted_file, 'w') as f:
            f.write(code)
        console.print(f"[bold green]Formatted code saved to: {formatted_file}[/bold green]")
    
    # Analyze code
    analyzer = VerilogAnalyzer()
    issues = analyzer.analyze_code(code)
    
    if issues:
        console.print("[bold red]Issues Found:[/bold red]")
        console.print(analyzer.format_issues())
        
        # Show summary
        summary = analyzer.get_issues_summary()
        table = Table(title="Issue Summary")
        table.add_column("Severity", style="bold")
        table.add_column("Count", justify="right")
        
        for severity, count in summary.items():
            if count > 0:
                color = {"error": "red", "warning": "yellow", "info": "blue"}[severity]
                table.add_row(f"[{color}]{severity.title()}[/{color}]", str(count))
        
        console.print(table)
    else:
        console.print("\n[bold green]✓ No issues found![/bold green]")

    # Optional autofix
    if autofix:
        try:
            console.print("\n[bold blue]Refining code with LLM...[/bold blue]")
            refiner = LLMRefiner()
            refined = refiner.refine("Refine existing RTL per issues above", "verilog", code, analyzer.format_issues())
            syntax = Syntax(refined, "verilog", theme="monokai", line_numbers=True)
            console.print(Panel(syntax, title="Refined Code", border_style="cyan"))
            output_file = file_path.replace('.v', '_refined.v')
            with open(output_file, 'w') as f:
                f.write(refined)
            console.print(f"[bold green]Refined code saved to: {output_file}[/bold green]")
        except Exception as e:
            console.print(f"[bold yellow]Autofix skipped:[/bold yellow] {e}")


@cli.command()
@click.argument('file_path')
@click.option('--output', '-o', help='Output file path')
def format(file_path, output):
    """Format and refactor Verilog code"""
    
    if not os.path.exists(file_path):
        console.print(f"[bold red]Error: File '{file_path}' not found[/bold red]")
        sys.exit(1)
    
    with open(file_path, 'r') as f:
        code = f.read()
    
    console.print(f"\n[bold blue]Formatting: {file_path}[/bold blue]\n")
    
    formatter = VerilogFormatter()
    
    # Format code
    formatted_code = formatter.format_code(code)
    
    # Add comments
    commented_code = formatter.add_comments(formatted_code)
    
    # Refactor code
    refactored_code = formatter.refactor_code(commented_code)
    
    # Generate documentation
    doc = formatter.generate_documentation(refactored_code)
    final_code = doc + "\n" + refactored_code
    
    # Display formatted code
    syntax = Syntax(final_code, "verilog", theme="monokai", line_numbers=True)
    console.print(Panel(syntax, title="Formatted Code", border_style="green"))
    
    # Save to file
    output_file = output or file_path.replace('.v', '_formatted.v')
    with open(output_file, 'w') as f:
        f.write(final_code)
    
    console.print(f"\n[bold green]Formatted code saved to: {output_file}[/bold green]")


@cli.command()
@click.option('--autofix', is_flag=True, help='Use LLM to auto-fix generated code')
def demo(autofix):
    """Run interactive demo"""
    
    console.print(Panel(
        "[bold blue]RTL Code Assistant Demo[/bold blue]\n\n"
        "This demo will show you how to use the RTL Code Assistant\n"
        "to generate Verilog/VHDL code from natural language descriptions.",
        title="Welcome",
        border_style="blue"
    ))
    
    # Demo examples
    examples = [
        "4-bit counter with reset and enable",
        "8-bit adder with carry in and carry out",
        "16-bit register with enable",
        "4:1 multiplexer with 8-bit data",
        "3-to-8 decoder with enable"
    ]
    
    console.print("\n[bold]Available examples:[/bold]")
    for i, example in enumerate(examples, 1):
        console.print(f"  {i}. {example}")
    
    # Let user choose
    choice = Prompt.ask("\nSelect an example (1-5)", default="1")
    
    try:
        choice_idx = int(choice) - 1
        if 0 <= choice_idx < len(examples):
            selected_example = examples[choice_idx]
            
            # Generate code
            console.print(f"\n[bold blue]Generating code for: {selected_example}[/bold blue]")
            
            generator = VerilogGenerator()
            module = generator.generate_from_natural_language(selected_example)
            
            # Generate complete module code
            module_code = f"""module {module.name} (
{_format_verilog_ports(module.ports)}
);
{module.body}
endmodule

{module.testbench}"""
            
            # Display code
            syntax = Syntax(module_code, "verilog", theme="monokai", line_numbers=True)
            console.print(Panel(syntax, title="Generated Verilog Code", border_style="green"))
            
            # Analyze code
            console.print("\n[bold yellow]Analyzing code...[/bold yellow]")
            analyzer = VerilogAnalyzer()
            issues = analyzer.analyze_code(module_code)
            
            if issues:
                console.print("\n[bold red]Issues Found:[/bold red]")
                issues_text = analyzer.format_issues()
                console.print(issues_text)
            else:
                issues_text = ""
                console.print("\n[bold green]✓ No issues found![/bold green]")

            if autofix:
                try:
                    console.print("\n[bold blue]Refining code with LLM...[/bold blue]")
                    refiner = LLMRefiner()
                    refined = refiner.refine(selected_example, "verilog", module_code, issues_text)
                    module_code = refined or module_code
                except Exception as e:
                    console.print(f"[bold yellow]Autofix skipped:[/bold yellow] {e}")
            
            # Save demo file
            demo_file = f"demo_{module.name}.v"
            with open(demo_file, 'w') as f:
                f.write(module_code)
            console.print(f"\n[bold green]Demo code saved to: {demo_file}[/bold green]")
            
        else:
            console.print("[bold red]Invalid choice[/bold red]")
    
    except ValueError:
        console.print("[bold red]Invalid input[/bold red]")


def _format_verilog_ports(ports):
    """Format Verilog port list"""
    if not ports:
        return "    // No ports"
    
    port_lines = []
    for i, port in enumerate(ports):
        direction = port["direction"]
        name = port["name"]
        width = port.get("width", "")
        # Normalize single-bit widths to no range
        if width == "1":
            width = ""
        
        if width:
            port_line = f"    {direction} {width} {name}"
        else:
            port_line = f"    {direction} {name}"
        
        if i < len(ports) - 1:
            port_line += ","
        
        port_lines.append(port_line)
    
    return "\n".join(port_lines)


if __name__ == '__main__':
    cli()
