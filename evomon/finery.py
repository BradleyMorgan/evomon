"""evomon.finery: visual enhancement layer

Adapts internal easme character/color libraries for evomon display.
Provides colored molecular representations, icons for types/stats,
and enhanced terminal output.
"""

from typing import Dict, Optional, List
from dataclasses import dataclass


# === ANSI COLOR SUPPORT ===
# Adapted from easme.splash.py

class ansi:
    """ANSI escape codes for terminal manipulation"""

    reset = '\033[0m'
    bold = '\033[1m'
    dim = '\033[2m'
    italic = '\033[3m'
    underline = '\033[4m'

    class color:
        @staticmethod
        def fg(n: int) -> str:
            return f'\033[38;5;{n}m'

        @staticmethod
        def bg(n: int) -> str:
            return f'\033[48;5;{n}m'

        # color shortcuts
        black = '\033[38;5;0m'
        red = '\033[38;5;1m'
        green = '\033[38;5;2m'
        yellow = '\033[38;5;3m'
        blue = '\033[38;5;4m'
        purple = '\033[38;5;5m'
        cyan = '\033[38;5;6m'
        white = '\033[38;5;7m'
        gray = '\033[38;5;8m'
        orange = '\033[38;5;214m'
        sky = '\033[38;5;33m'
        light_gray = '\033[38;5;249m'
        pink = '\033[38;5;213m'
        lime = '\033[38;5;118m'
        gold = '\033[38;5;220m'
        coral = '\033[38;5;209m'
        teal = '\033[38;5;30m'


# === CHARACTER COLLECTIONS ===
# Adapted from easme chars.py

class chars:
    """Character and symbol collections for evomon"""

    # shapes - lines for molecular structure drawing
    lines = {
        'vert': '│', 'horiz': '─',
        'corner_tl': '┌', 'corner_tr': '┐',
        'corner_bl': '└', 'corner_br': '┘',
        'tee_right': '├', 'tee_left': '┤',
        'tee_down': '┬', 'tee_up': '┴',
        'cross': '┼',
        'vert_double': '║', 'horiz_double': '═',
        'corner_tl_double': '╔', 'corner_tr_double': '╗',
        'corner_bl_double': '╚', 'corner_br_double': '╝',
    }

    # blocks for visual elements
    blocks = {
        'full': '█', 'light': '░', 'medium': '▒', 'dark': '▓',
        'upper_half': '▀', 'lower_half': '▄',
        'left_half': '▌', 'right_half': '▐',
    }

    # circles for atoms
    circles = {
        'filled': '●', 'empty': '○', 'dotted': '◌',
        'bullseye': '◎', 'half_left': '◐', 'half_right': '◑',
        'small': '•', 'tiny': '·',
    }

    # triangles for direction indicators
    triangles = {
        'up': '▲', 'down': '▼', 'left': '◀', 'right': '►',
        'up_small': '▴', 'down_small': '▾',
    }

    # science symbols
    science = {
        'atom': '⚛', 'dna': '🧬', 'test_tube': '🧪',
        'microscope': '🔬', 'petri_dish': '🧫',
        'biohazard': '☣', 'warning': '⚠', 'zap': '⚡',
        'microbe': '🦠', 'thermometer': '🌡',
    }

    # greek letters for chemistry
    greek = {
        'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ',
        'epsilon': 'ε', 'zeta': 'ζ', 'eta': 'η', 'theta': 'θ',
        'iota': 'ι', 'kappa': 'κ', 'lambda': 'λ', 'mu': 'μ',
        'nu': 'ν', 'xi': 'ξ', 'pi': 'π', 'rho': 'ρ',
        'sigma': 'σ', 'tau': 'τ', 'phi': 'φ', 'chi': 'χ', 'psi': 'ψ',
        'omega': 'ω',
    }

    # indicators and status
    indicators = {
        'check': '✓', 'cross': '✗', 'star': '★', 'star_empty': '☆',
        'heart': '♥', 'diamond': '◆', 'club': '♣', 'spade': '♠',
        'arrow_up': '↑', 'arrow_down': '↓',
        'arrow_left': '←', 'arrow_right': '→',
        'bullet': '•', 'ring': '○',
    }

    # emotion/status emoji
    status = {
        'sparkle': '✨', 'fire': '🔥', 'lightning': '⚡',
        'shield': '🛡', 'sword': '⚔', 'target': '🎯',
        'trophy': '🏆', 'medal': '🏅', 'crown': '👑',
        'skull': '💀', 'boom': '💥', 'dizzy': '💫',
    }

    # chemistry bonds
    bonds = {
        'single': '─', 'double': '═', 'triple': '≡',
        'wedge': '▸', 'dash': '┄', 'aromatic': '◯',
    }


# === AMINO ACID TYPE ICONS ===
# Using single-width Unicode symbols for consistent monospace alignment

TYPE_ICONS = {
    'HYDROPHOBIC': ('≈', ansi.color.blue, '~'),        # water-fearing (waves)
    'POLAR': ('*', ansi.color.cyan, '*'),              # polar/neutral (asterisk)
    'POSITIVE': ('⊕', ansi.color.red, '+'),            # positive charge
    'NEGATIVE': ('⊖', ansi.color.purple, '-'),         # negative charge
    'SPECIAL': ('✦', ansi.color.gold, '!'),            # special properties
    'AROMATIC': ('◎', ansi.color.pink, '@'),           # ring structures
    'ALIPHATIC': ('▬', ansi.color.green, '='),         # carbon chains
    'TINY': ('·', ansi.color.gray, '.'),               # very small
    'FLEXIBLE': ('~', ansi.color.light_gray, '~'),     # high flexibility
    'RIGID': ('▮', ansi.color.orange, '|'),            # restricted
}

# === STAT ICONS ===
# Using single-width Unicode symbols for consistent monospace alignment
# Avoiding emoji which often render as 2-cells wide

STAT_ICONS = {
    'hp': ('♥', ansi.color.red, 'HP'),           # heart (single-width)
    'attack': ('†', ansi.color.orange, 'ATK'),   # dagger (single-width)
    'defense': ('◆', ansi.color.blue, 'DEF'),    # diamond (single-width)
    'speed': ('»', ansi.color.yellow, 'SPD'),    # guillemet (single-width)
    'charge': ('±', ansi.color.purple, 'CHG'),   # plus-minus (single-width)
    'energy': ('✧', ansi.color.cyan, 'NRG'),     # sparkle (single-width)
}

# === STATUS EFFECT ICONS ===
# Using single-width Unicode symbols for consistent monospace alignment

STATUS_ICONS = {
    'NONE': ('', ansi.reset, ''),
    'CHARGED': ('±', ansi.color.yellow, 'CHG'),      # plus-minus
    'SHIELDED': ('◆', ansi.color.blue, 'SHD'),       # diamond
    'LINKED': ('∞', ansi.color.gold, 'LNK'),         # infinity
    'DESTABILIZED': ('~', ansi.color.purple, 'DST'), # tilde
    'ENERGIZED': ('✧', ansi.color.lime, 'NRG'),      # sparkle
    'EXHAUSTED': ('○', ansi.color.gray, 'EXH'),      # empty circle
    'DENATURED': ('✗', ansi.color.red, 'DNT'),       # cross mark
}

# === ELEMENT COLORS FOR MOLECULAR DISPLAY ===

ELEMENT_COLORS = {
    'C': ansi.color.white,      # carbon - white/gray
    'N': ansi.color.blue,       # nitrogen - blue
    'O': ansi.color.red,        # oxygen - red
    'H': ansi.color.light_gray, # hydrogen - light gray
    'S': ansi.color.yellow,     # sulfur - yellow
    'P': ansi.color.orange,     # phosphorus - orange
}

# === FUNCTIONAL GROUP ICONS ===
# Format: 'group_name': (display_formula, color, description)
# Ring symbols: ⬡ benzene, ⬠ 5-ring, ⬢ fused rings

FUNCTIONAL_GROUP_ICONS = {
    # Basic groups
    'amino': ('-NH₂', ansi.color.blue, 'amine'),
    'amine': ('-NH₂', ansi.color.blue, 'amine'),
    'carboxyl': ('-COOH', ansi.color.red, 'acid'),
    'hydroxyl': ('-OH', ansi.color.coral, 'alcohol'),
    'thiol': ('-SH', ansi.color.yellow, 'thiol'),
    'thioether': ('-S-', ansi.color.yellow, 'thioether'),
    'amide': ('-CONH₂', ansi.color.purple, 'amide'),
    'carboxamide': ('-CONH₂', ansi.color.purple, 'amide'),

    # Charged groups
    'guanidinium': ('-C(NH₂)₂⁺', ansi.color.red, 'guanidine'),

    # Ring structures (using hexagon symbols)
    'imidazole': ('⬠', ansi.color.pink, '5-ring'),
    'indole': ('⬡+⬠', ansi.color.pink, 'fused rings'),
    'benzene': ('⬡', ansi.color.pink, 'aromatic'),
    'phenol': ('⬡-OH', ansi.color.coral, 'phenol'),
    'pyrrolidine': ('⬠', ansi.color.cyan, '5-ring'),

    # Alkyl groups
    'methyl': ('-CH₃', ansi.color.gray, 'alkyl'),
    'isopropyl': ('-CH(CH₃)₂', ansi.color.gray, 'alkyl'),
    'isobutyl': ('-CH₂CH(CH₃)₂', ansi.color.gray, 'alkyl'),
    'benzyl': ('-CH₂-⬡', ansi.color.pink, 'aromatic'),
}


# === COLORED ASCII MOLECULAR STRUCTURES ===

def colorize_atom(atom: str) -> str:
    """Apply element-appropriate color to an atom symbol."""
    color = ELEMENT_COLORS.get(atom[0].upper(), ansi.color.white)
    return f"{color}{atom}{ansi.reset}"


def colorize_structure(ascii_art: str) -> str:
    """
    Colorize an ASCII molecular structure.

    Recognizes:
    - Atom symbols (C, N, O, H, S)
    - Bonds (-, =, |, /, \\)
    - Functional groups
    """
    result = []
    i = 0
    text = ascii_art

    while i < len(text):
        char = text[i]

        # Check for two-letter elements or groups
        if i + 1 < len(text):
            two_char = text[i:i+2]

            # Common groups
            if two_char == 'NH':
                result.append(f"{ansi.color.blue}NH{ansi.reset}")
                i += 2
                continue
            elif two_char == 'OH':
                result.append(f"{ansi.color.red}OH{ansi.reset}")
                i += 2
                continue
            elif two_char == 'SH':
                result.append(f"{ansi.color.yellow}SH{ansi.reset}")
                i += 2
                continue
            elif two_char == 'CO':
                result.append(f"{ansi.color.white}C{ansi.color.red}O{ansi.reset}")
                i += 2
                continue

        # Single atoms
        if char == 'C':
            result.append(f"{ansi.color.white}C{ansi.reset}")
        elif char == 'N':
            result.append(f"{ansi.color.blue}N{ansi.reset}")
        elif char == 'O':
            result.append(f"{ansi.color.red}O{ansi.reset}")
        elif char == 'H':
            result.append(f"{ansi.color.light_gray}H{ansi.reset}")
        elif char == 'S':
            result.append(f"{ansi.color.yellow}S{ansi.reset}")
        # Bonds - use dim gray
        elif char in '-|/\\':
            result.append(f"{ansi.dim}{ansi.color.gray}{char}{ansi.reset}")
        elif char == '=':
            result.append(f"{ansi.color.gray}={ansi.reset}")
        # Special drawing chars
        elif char in '─│┌┐└┘├┤┬┴┼═║':
            result.append(f"{ansi.dim}{ansi.color.gray}{char}{ansi.reset}")
        # Charges
        elif char == '+':
            result.append(f"{ansi.color.red}+{ansi.reset}")
        elif char == '-' and (i == 0 or text[i-1] in ' \n'):
            result.append(f"{ansi.color.purple}-{ansi.reset}")
        else:
            result.append(char)

        i += 1

    return ''.join(result)


# === ENHANCED LINE DRAWING STRUCTURES ===

ASCII_COLORED_FULL = {
    'A': """
    {H}H{r}
    {dim}|{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}═{r}{O}O{r}
{H}H{r}{dim}/  \\{r}
   {H}H{r} {O}O{r}{H}H{r}
""",
    'R': """
       {N}NH{r}{dim}₂{r}
       {dim}║{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{N}N{r}{dim}═{r}{C}C{r}{dim}─{r}{N}NH{r}{dim}₂{r}
{H}H{r}{dim}/ \\{r}           {pos}⊕{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'N': """
    {O}O{r}
    {dim}║{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{N}NH{r}{dim}₂{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'D': """
    {O}O{r}  {neg}⊖{r}
    {dim}║{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}═{r}{O}O{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'C': """
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{S}S{r}{H}H{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'E': """
       {O}O{r}  {neg}⊖{r}
       {dim}║{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}═{r}{O}O{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'Q': """
       {O}O{r}
       {dim}║{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{N}NH{r}{dim}₂{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'G': """
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}═{r}{O}O{r}
{H}H{r}{dim}/ \\{r}
  {H}H  {O}O{r}{H}H{r}
""",
    'H': """
       {N}N{r}{dim}═{r}{C}C{r}
      {dim}/{r}    {dim}\\{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}   {N}N{r}{H}H{r}
{H}H{r}{dim}/ \\{r}    {dim}\\{r}  {dim}/{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}  {C}C{r}{dim}═{r}{C}C{r}
     {O}O{r}{H}H{r}   {H}H{r}
""",
    'I': """
    {C}C{r}{H}H{r}{dim}₃{r}
    {dim}|{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{H}H{r}
{H}H{r}{dim}/ \\{r}   {dim}\\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r} {C}C{r}{H}H{r}{dim}₃{r}
     {O}O{r}{H}H{r}
""",
    'L': """
       {C}C{r}{H}H{r}{dim}₃{r}
       {dim}|{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{H}H{r}
{H}H{r}{dim}/ \\{r}      {dim}\\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}    {C}C{r}{H}H{r}{dim}₃{r}
     {O}O{r}{H}H{r}
""",
    'K': """
             {N}NH{r}{dim}₃{r}{pos}⊕{r}
             {dim}|{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'M': """
          {S}S{r}{dim}─{r}{C}C{r}{H}H{r}{dim}₃{r}
          {dim}|{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'F': """
         {arom}⬡{r}
        {dim}/{r} {dim}\\{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}   {C}C{r}
{H}H{r}{dim}/ \\{r}   {dim}\\{r}  {dim}/{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r} {C}C{r}{dim}═{r}{C}C{r}
     {O}O{r}{H}H{r}
""",
    'P': """
  {dim}┌───┐{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}  {dim}│{r}
  {dim}\\{r}   {dim}└─┘{r}
   {C}C{r}{dim}═{r}{O}O{r}
   {O}O{r}{H}H{r}
""",
    'S': """
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{O}O{r}{H}H{r}
{H}H{r}{dim}/ \\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r}
     {O}O{r}{H}H{r}
""",
    'T': """
    {O}O{r}{H}H{r}
    {dim}|{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{H}H{r}
{H}H{r}{dim}/ \\{r}   {dim}\\{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r} {C}C{r}{H}H{r}{dim}₃{r}
     {O}O{r}{H}H{r}
""",
    'W': """
           {N}N{r}{H}H{r}
          {dim}/{r}  {dim}\\{r}
         {C}C{r}    {C}C{r}
        {dim}/{r}{dim}\\{r}  {dim}/{r}{dim}\\{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}  {C}C{r}  {C}C{r}
{H}H{r}{dim}/ \\{r}    {dim}\\{r}{dim}/{r}  {dim}\\{r}{dim}/{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r} {C}C{r}{dim}═{r}{C}C{r}
     {O}O{r}{H}H{r}    {arom}⬡{r}
""",
    'Y': """
         {O}O{r}{H}H{r}
          {dim}|{r}
         {arom}⬡{r}
        {dim}/{r} {dim}\\{r}
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}   {C}C{r}
{H}H{r}{dim}/ \\{r}   {dim}\\{r}  {dim}/{r}
  {H}H{r} {C}C{r}{dim}═{r}{O}O{r} {C}C{r}{dim}═{r}{C}C{r}
     {O}O{r}{H}H{r}
""",
    'V': """
{N}N{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{dim}─{r}{C}C{r}{H}H{r}
{H}H{r}{dim}/ \\{r}  {dim}/{r} {dim}\\{r}
  {H}H{r} {C}C{r} {C}C{r}{H}H{r}{dim}₃{r}{C}C{r}{H}H{r}{dim}₃{r}
     {dim}║{r}
     {O}O{r}
     {O}O{r}{H}H{r}
""",
}


def render_colored_structure(code: str) -> Optional[str]:
    """
    Render a colored ASCII structure for an amino acid.

    Args:
        code: Single letter amino acid code

    Returns:
        Colored ASCII art string, or None if not available
    """
    template = ASCII_COLORED_FULL.get(code.upper())
    if not template:
        return None

    # Apply color substitutions
    return template.format(
        C=ansi.color.white,
        N=ansi.color.blue,
        O=ansi.color.red,
        H=ansi.color.light_gray,
        S=ansi.color.yellow,
        dim=ansi.dim + ansi.color.gray,
        pos=ansi.color.red,
        neg=ansi.color.purple,
        arom=ansi.color.pink,
        r=ansi.reset,
    )


# === DISPLAY HELPERS ===

def format_type_icon(type_name: str, use_emoji: bool = True) -> str:
    """Get formatted icon for an amino type."""
    icon_data = TYPE_ICONS.get(type_name.upper())
    if not icon_data:
        return type_name

    emoji, color, fallback = icon_data
    symbol = emoji if use_emoji else fallback
    return f"{color}{symbol}{ansi.reset}"


def format_stat_icon(stat_name: str, use_emoji: bool = True) -> str:
    """Get formatted icon for a stat."""
    icon_data = STAT_ICONS.get(stat_name.lower())
    if not icon_data:
        return stat_name

    emoji, color, fallback = icon_data
    symbol = emoji if use_emoji else fallback
    return f"{color}{symbol}{ansi.reset}"


def format_status_icon(status_name: str, use_emoji: bool = True) -> str:
    """Get formatted icon for a status effect."""
    icon_data = STATUS_ICONS.get(status_name.upper())
    if not icon_data:
        return status_name

    emoji, color, fallback = icon_data
    if not emoji:
        return ''
    symbol = emoji if use_emoji else fallback
    return f"{color}{symbol}{ansi.reset}"


def format_stat_bar(value: float, max_value: float, width: int = 20,
                    filled_color: str = ansi.color.green,
                    empty_color: str = ansi.color.gray) -> str:
    """Create a visual stat bar."""
    if max_value <= 0:
        ratio = 0
    else:
        ratio = min(1.0, max(0.0, value / max_value))

    filled = int(ratio * width)
    empty = width - filled

    bar = (f"{filled_color}{chars.blocks['full'] * filled}{ansi.reset}"
           f"{empty_color}{chars.blocks['light'] * empty}{ansi.reset}")

    return f"[{bar}]"


def format_hp_bar(current: float, max_hp: float, width: int = 15) -> str:
    """Create an HP bar with color based on health percentage."""
    if max_hp <= 0:
        ratio = 0
    else:
        ratio = min(1.0, max(0.0, current / max_hp))

    # Color based on health
    if ratio > 0.6:
        color = ansi.color.green
    elif ratio > 0.3:
        color = ansi.color.yellow
    else:
        color = ansi.color.red

    return format_stat_bar(current, max_hp, width, color, ansi.color.gray)


def format_types_display(types: List[str], use_emoji: bool = True) -> str:
    """Format a list of types with icons."""
    formatted = []
    for t in types:
        icon = format_type_icon(t, use_emoji)
        formatted.append(f"{icon} {t}")
    return ' '.join(formatted)


def colorize_number(value: float, good_threshold: float = 0,
                    bad_threshold: float = 0) -> str:
    """Colorize a number based on thresholds."""
    if value > good_threshold:
        color = ansi.color.green
    elif value < bad_threshold:
        color = ansi.color.red
    else:
        color = ansi.color.yellow

    return f"{color}{value:.1f}{ansi.reset}"


# === HEADER/TITLE FORMATTING ===

def format_header(text: str, style: str = 'double') -> str:
    """Create a formatted header with box drawing characters."""
    width = len(text) + 4

    if style == 'double':
        top = f"╔{'═' * width}╗"
        mid = f"║  {text}  ║"
        bot = f"╚{'═' * width}╝"
    else:  # single
        top = f"┌{'─' * width}┐"
        mid = f"│  {text}  │"
        bot = f"└{'─' * width}┘"

    return f"{ansi.color.cyan}{top}\n{mid}\n{bot}{ansi.reset}"


def format_divider(width: int = 40, style: str = 'single') -> str:
    """Create a divider line."""
    char = '═' if style == 'double' else '─'
    return f"{ansi.dim}{ansi.color.gray}{char * width}{ansi.reset}"
