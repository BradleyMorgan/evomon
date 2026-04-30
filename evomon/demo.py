#!/usr/bin/env python3
"""
EVOMON Demo Script - Automated demonstration for screen recording

Requirements:
    Terminal width: 120 columns minimum (for TUI display)

Usage:
    python -m evomon.demo              # Run full demo
    python -m evomon.demo --fast       # Faster timing for testing
    python -m evomon.demo --section 3  # Run specific section only

Sections:
    1. Introduction & Help
    2. Cards & Structures
    3. Pairwise Battle
    4. Sequence Battle (TUI)
    5. Learning & References
"""

import sys
import time
import random
from typing import Optional

# Timing configuration
class Timing:
    CHAR_DELAY = 0.04      # delay between characters when "typing"
    COMMAND_PAUSE = 4.5    # pause after command output
    SECTION_PAUSE = 5.5    # pause on section title screen
    TYPING_PAUSE = 0.3     # pause before typing starts
    TITLE_PAUSE = 5.5      # pause on main title screen
    END_SECTION = 3.0      # pause at end of section before next title
    NARRATION = 1.5        # pause after showing narration

class C:
    """ANSI codes for demo styling"""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'

def clear_screen():
    print('\033[2J\033[H', end='', flush=True)

def type_text(text: str, delay: float = Timing.CHAR_DELAY):
    """Simulate typing with character-by-character output"""
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print(flush=True)

def show_prompt():
    """Display the evomon prompt"""
    print(f"{C.CYAN}evomon>{C.RESET} ", end='', flush=True)

def narrate(text: str):
    """Display narration/description text before a command"""
    print(f"\n{C.DIM}# {text}{C.RESET}")
    time.sleep(Timing.NARRATION)

def run_command(cli, cmd: str, desc: str = "", pause: float = Timing.COMMAND_PAUSE):
    """Simulate typing a command and executing it"""
    if desc:
        narrate(desc)

    time.sleep(Timing.TYPING_PAUSE)
    show_prompt()
    type_text(cmd)
    time.sleep(0.2)

    # Parse and execute
    parts = cmd.strip().split(maxsplit=1)
    if parts:
        cmd_name = parts[0]
        args = parts[1] if len(parts) > 1 else ''
        method = getattr(cli, f'cmd_{cmd_name}', None)
        if method:
            method(args)

    time.sleep(pause)

def end_section():
    """Pause at end of section to allow reading before next title"""
    time.sleep(Timing.END_SECTION)

def section_header(num: int, title: str, subtitle: str = ""):
    """Clear screen and display section title card"""
    clear_screen()

    # Centered section title card
    width = 70
    print()
    print()
    print(f"{C.CYAN}{'─' * width}{C.RESET}".center(120))
    print()
    print(f"{C.BOLD}{C.YELLOW}Section {num}{C.RESET}".center(120))
    print()
    print(f"{C.BOLD}{C.CYAN}{title}{C.RESET}".center(120))
    if subtitle:
        print(f"{C.DIM}{subtitle}{C.RESET}".center(120))
    print()
    print(f"{C.CYAN}{'─' * width}{C.RESET}".center(120))
    print()

    time.sleep(Timing.SECTION_PAUSE)
    clear_screen()

def run_demo(cli, sections: Optional[list] = None, fast: bool = False):
    """Run the demo sequence"""

    if fast:
        Timing.CHAR_DELAY = 0.01
        Timing.COMMAND_PAUSE = 0.5
        Timing.SECTION_PAUSE = 0.8
        Timing.TYPING_PAUSE = 0.1
        Timing.TITLE_PAUSE = 1.5
        Timing.END_SECTION = 0.5
        Timing.NARRATION = 0.3

    all_sections = [1, 2, 3, 4, 5]
    sections = sections or all_sections

    clear_screen()

    # Title card
    print(f"""
{C.BOLD}{C.CYAN}
    ███████╗██╗   ██╗ ██████╗ ███╗   ███╗ ██████╗ ███╗   ██╗
    ██╔════╝██║   ██║██╔═══██╗████╗ ████║██╔═══██╗████╗  ██║
    █████╗  ██║   ██║██║   ██║██╔████╔██║██║   ██║██╔██╗ ██║
    ██╔══╝  ╚██╗ ██╔╝██║   ██║██║╚██╔╝██║██║   ██║██║╚██╗██║
    ███████╗ ╚████╔╝ ╚██████╔╝██║ ╚═╝ ██║╚██████╔╝██║ ╚████║
    ╚══════╝  ╚═══╝   ╚═════╝ ╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
{C.RESET}
{C.DIM}    Pokemon-style battles for amino acid interactions{C.RESET}
{C.DIM}    Visualizing protein chemistry through gameplay mechanics{C.RESET}
""")
    time.sleep(Timing.TITLE_PAUSE)

    # Section 1: Introduction
    if 1 in sections:
        section_header(1, "Introduction & Help", "Available commands and navigation")
        run_command(cli, "help",
            desc="Show all available commands organized by category")
        end_section()

    # Section 2: Cards & Structures
    if 2 in sections:
        section_header(2, "Amino Acid Cards & Structures", "Viewing molecular data and representations")
        run_command(cli, "card W",
            desc="View detailed card for Tryptophan - stats, types, moves, and abilities")
        run_command(cli, "set structure color",
            desc="Enable colored molecular structure display")
        run_command(cli, "structure W",
            desc="Show colored ASCII molecular structure with element highlighting")
        run_command(cli, "set structure enhanced",
            desc="Switch back to enhanced (non-colored) mode")
        run_command(cli, "types",
            desc="Display type effectiveness chart - how amino acid types interact")
        end_section()

    # Section 3: Pairwise Battle
    if 3 in sections:
        section_header(3, "Pairwise & Random Battles", "Simulating amino acid interactions")
        run_command(cli, "env",
            desc="Show current battle environment (affects interactions)")
        run_command(cli, "battle W G",
            desc="Run a pairwise battle between Tryptophan and Glycine")
        run_command(cli, "random 6",
            desc="Generate and battle a random 6-residue sequence")
        end_section()

    # Section 4: Sequence Battle with TUI
    if 4 in sections:
        section_header(4, "Sequence Battle (TUI Mode)", "Animated visualization of protein folding")
        # For demo, use a shorter delay
        original_delay = cli.delay
        cli.delay = 0.8
        run_command(cli, "watch MVLSPAD",
            desc="Watch animated TUI battle for Hemoglobin N-terminus sequence")
        cli.delay = original_delay
        end_section()

    # Section 5: Learning & References
    if 5 in sections:
        section_header(5, "Learning & References", "Educational deep-dives and citations")
        run_command(cli, "learn",
            desc="List available educational topics")
        run_command(cli, "learn hydrophobicity",
            desc="Deep-dive into hydrophobicity - the core defensive stat")
        run_command(cli, "refs",
            desc="Show academic references and citations used in EVOMON")
        end_section()

    # Outro
    clear_screen()
    print(f"""
{C.BOLD}{C.GREEN}
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║   Thank you for watching the EVOMON demonstration!        ║
    ║                                                           ║
    ║   EVOMON models amino acid interactions as turn-based     ║
    ║   battles, making protein chemistry intuitive and         ║
    ║   engaging for learning and exploration.                  ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
{C.RESET}
""")
    time.sleep(3)

def main():
    import argparse
    parser = argparse.ArgumentParser(
        description='EVOMON Demo Script',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Sections:
  1  Introduction & Help
  2  Cards & Structures
  3  Pairwise Battle & Random
  4  Sequence Battle (TUI)
  5  Learning & References

Examples:
  python -m evomon.demo              # Full demo
  python -m evomon.demo --fast       # Quick preview
  python -m evomon.demo -s 2 3       # Sections 2 and 3 only
  python -m evomon.demo --list       # List sections
"""
    )
    parser.add_argument('--fast', '-f', action='store_true',
                        help='Faster timing for testing')
    parser.add_argument('--section', '-s', type=int, nargs='+', metavar='N',
                        help='Run specific section(s), e.g., -s 2 3')
    parser.add_argument('--list', '-l', action='store_true',
                        help='List available sections and exit')
    parser.add_argument('--speed', type=float, default=1.0,
                        help='Speed multiplier (0.5=slower, 2.0=faster)')
    args = parser.parse_args()

    if args.list:
        print("""
EVOMON Demo Sections:
  1. Introduction & Help     - Overview and available commands
  2. Cards & Structures      - Amino acid cards, colored structures
  3. Pairwise Battle         - Single battle + random sequence
  4. Sequence Battle (TUI)   - Full TUI sequence visualization
  5. Learning & References   - Educational deep-dives, citations
""")
        return

    # Import and initialize CLI
    from .cli import EvomonCLI
    cli = EvomonCLI()

    # Apply speed multiplier
    if args.speed != 1.0:
        Timing.CHAR_DELAY /= args.speed
        Timing.COMMAND_PAUSE /= args.speed
        Timing.SECTION_PAUSE /= args.speed
        Timing.TYPING_PAUSE /= args.speed

    sections = args.section if args.section else None
    run_demo(cli, sections=sections, fast=args.fast)

if __name__ == '__main__':
    main()
