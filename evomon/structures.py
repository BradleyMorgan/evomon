"""evomon.structures: molecular structure representations

ASCII art and other representations of amino acid molecular structures.
Supports multiple representation types for different display contexts.
"""

from typing import Dict, List, Optional, Tuple
from .schema import (
	MolecularStructure, StructureRepresentation,
	RepresentationType, StructureView
)
from .finery import (
	ansi, chars, render_colored_structure,
	format_type_icon, format_stat_bar, format_hp_bar,
	format_header, format_divider, TYPE_ICONS, FUNCTIONAL_GROUP_ICONS
)


# ═══════════════════════════════════════════════════════════════════════════
# MOLECULAR FORMULAS AND SMILES
# ═══════════════════════════════════════════════════════════════════════════

MOLECULAR_DATA = {
	'A': {'formula': 'C3H7NO2', 'smiles': 'CC(N)C(=O)O', 'mw': 89.09},
	'R': {'formula': 'C6H14N4O2', 'smiles': 'NC(CCCNC(=N)N)C(=O)O', 'mw': 174.20},
	'N': {'formula': 'C4H8N2O3', 'smiles': 'NC(CC(=O)N)C(=O)O', 'mw': 132.12},
	'D': {'formula': 'C4H7NO4', 'smiles': 'NC(CC(=O)O)C(=O)O', 'mw': 133.10},
	'C': {'formula': 'C3H7NO2S', 'smiles': 'NC(CS)C(=O)O', 'mw': 121.16},
	'Q': {'formula': 'C5H10N2O3', 'smiles': 'NC(CCC(=O)N)C(=O)O', 'mw': 146.14},
	'E': {'formula': 'C5H9NO4', 'smiles': 'NC(CCC(=O)O)C(=O)O', 'mw': 147.13},
	'G': {'formula': 'C2H5NO2', 'smiles': 'NCC(=O)O', 'mw': 75.07},
	'H': {'formula': 'C6H9N3O2', 'smiles': 'NC(Cc1cnc[nH]1)C(=O)O', 'mw': 155.15},
	'I': {'formula': 'C6H13NO2', 'smiles': 'CCC(C)C(N)C(=O)O', 'mw': 131.17},
	'L': {'formula': 'C6H13NO2', 'smiles': 'CC(C)CC(N)C(=O)O', 'mw': 131.17},
	'K': {'formula': 'C6H14N2O2', 'smiles': 'NCCCCC(N)C(=O)O', 'mw': 146.19},
	'M': {'formula': 'C5H11NO2S', 'smiles': 'CSCCC(N)C(=O)O', 'mw': 149.21},
	'F': {'formula': 'C9H11NO2', 'smiles': 'NC(Cc1ccccc1)C(=O)O', 'mw': 165.19},
	'P': {'formula': 'C5H9NO2', 'smiles': 'OC(=O)C1CCCN1', 'mw': 115.13},
	'S': {'formula': 'C3H7NO3', 'smiles': 'NC(CO)C(=O)O', 'mw': 105.09},
	'T': {'formula': 'C4H9NO3', 'smiles': 'CC(O)C(N)C(=O)O', 'mw': 119.12},
	'W': {'formula': 'C11H12N2O2', 'smiles': 'NC(Cc1c[nH]c2ccccc12)C(=O)O', 'mw': 204.23},
	'Y': {'formula': 'C9H11NO3', 'smiles': 'NC(Cc1ccc(O)cc1)C(=O)O', 'mw': 181.19},
	'V': {'formula': 'C5H11NO2', 'smiles': 'CC(C)C(N)C(=O)O', 'mw': 117.15},
}


# ═══════════════════════════════════════════════════════════════════════════
# ASCII SIMPLE - Basic text characters only
# ═══════════════════════════════════════════════════════════════════════════

# Full amino acid structures (backbone + side chain)
ASCII_SIMPLE_FULL = {
	'G': '''
    H
    |
H-N-C-COOH
    |
    H
''',
	'A': '''
    H    CH3
    |    |
H-N-C----C-COOH
    |
    H
''',
	'V': '''
    H    CH3
    |    |
H-N-C----C-COOH
         |
         CH3
''',
	'L': '''
    H         CH3
    |         |
H-N-C----CH2-C-CH3
    |
    H
''',
	'I': '''
    H    CH3
    |    |
H-N-C----C-CH2-CH3
    |
    H
''',
	'M': '''
    H
    |
H-N-C----CH2-CH2-S-CH3
    |
   COOH
''',
	'F': '''
    H              ____
    |             /    \\
H-N-C----CH2----<      >
    |             \\____/
   COOH
''',
	'W': '''
    H              ____
    |             / N  \\
H-N-C----CH2----<  |   ||
    |             \\_|__/\\
   COOH                  \\
''',
	'P': '''
      /---\\
     |     |
H-N--C-----CH2
     |     |
    COOH  CH2
''',
	'S': '''
    H    OH
    |    |
H-N-C----CH2
    |
   COOH
''',
	'T': '''
    H    OH
    |    |
H-N-C----C-CH3
    |
   COOH
''',
	'C': '''
    H    SH
    |    |
H-N-C----CH2
    |
   COOH
''',
	'Y': '''
    H              ____
    |             /    \\
H-N-C----CH2----<      >-OH
    |             \\____/
   COOH
''',
	'N': '''
    H         O
    |         ||
H-N-C----CH2-C-NH2
    |
   COOH
''',
	'Q': '''
    H              O
    |              ||
H-N-C----CH2-CH2-C-NH2
    |
   COOH
''',
	'D': '''
    H         O
    |         ||
H-N-C----CH2-C-OH
    |
   COOH
''',
	'E': '''
    H              O
    |              ||
H-N-C----CH2-CH2-C-OH
    |
   COOH
''',
	'K': '''
    H
    |
H-N-C----CH2-CH2-CH2-CH2-NH3+
    |
   COOH
''',
	'R': '''
    H                        NH2+
    |                        ||
H-N-C----CH2-CH2-CH2-NH-C
    |                        \\
   COOH                       NH2
''',
	'H': '''
    H         ___
    |        / N \\
H-N-C----CH2     |
    |        \\N--/
   COOH        H
''',
}

# Side chain only representations
ASCII_SIMPLE_SIDECHAIN = {
	'G': '-H',
	'A': '-CH3',
	'V': '-CH(CH3)2',
	'L': '-CH2-CH(CH3)2',
	'I': '-CH(CH3)-CH2-CH3',
	'M': '-CH2-CH2-S-CH3',
	'F': '-CH2-[benzene]',
	'W': '-CH2-[indole]',
	'P': '-[pyrrolidine]-',
	'S': '-CH2-OH',
	'T': '-CH(OH)-CH3',
	'C': '-CH2-SH',
	'Y': '-CH2-[phenol]',
	'N': '-CH2-CONH2',
	'Q': '-CH2-CH2-CONH2',
	'D': '-CH2-COO-',
	'E': '-CH2-CH2-COO-',
	'K': '-CH2-CH2-CH2-CH2-NH3+',
	'R': '-CH2-CH2-CH2-NH-C(=NH2+)-NH2',
	'H': '-CH2-[imidazole]',
}


# ═══════════════════════════════════════════════════════════════════════════
# ASCII ENHANCED - Unicode box drawing and special characters
# ═══════════════════════════════════════════════════════════════════════════

ASCII_ENHANCED_FULL = {
	'G': '''
      H
      │
H₂N───Cα───COOH
      │
      H
''',
	'A': '''
      H    CH₃
      │    │
H₂N───Cα───Cβ───COOH
''',
	'V': '''
      H    CH₃
      │    │
H₂N───Cα───Cβ───COOH
           │
           CH₃
''',
	'L': '''
      H              CH₃
      │              │
H₂N───Cα───CH₂───Cγ───CH₃
      │
     COOH
''',
	'I': '''
      H    CH₃
      │    │
H₂N───Cα───Cβ───CH₂───CH₃
      │
     COOH
''',
	'M': '''
      H
      │
H₂N───Cα───CH₂───CH₂───S───CH₃
      │
     COOH
''',
	'F': '''
      H           ┌───┐
      │           │   │
H₂N───Cα───CH₂───◇   ◇
      │           │   │
     COOH         └───┘
''',
	'W': '''
      H           ┌─N─┐
      │           │ H │\\
H₂N───Cα───CH₂───◇   ◇ ◇
      │           │   │ │
     COOH         └───┴─┘
''',
	'P': '''
      ┌────CH₂
      │      │
H₂N───Cα────CH₂
      │      │
     COOH   CH₂
''',
	'S': '''
      H    OH
      │    │
H₂N───Cα───CH₂
      │
     COOH
''',
	'T': '''
      H    OH
      │    │
H₂N───Cα───Cβ───CH₃
      │
     COOH
''',
	'C': '''
      H    SH
      │    │
H₂N───Cα───CH₂
      │
     COOH
''',
	'Y': '''
      H           ┌───┐
      │           │   │
H₂N───Cα───CH₂───◇   ◇───OH
      │           │   │
     COOH         └───┘
''',
	'N': '''
      H           O
      │           ║
H₂N───Cα───CH₂───C───NH₂
      │
     COOH
''',
	'Q': '''
      H                O
      │                ║
H₂N───Cα───CH₂───CH₂───C───NH₂
      │
     COOH
''',
	'D': '''
      H           O
      │           ║
H₂N───Cα───CH₂───C───O⁻
      │
     COOH
''',
	'E': '''
      H                O
      │                ║
H₂N───Cα───CH₂───CH₂───C───O⁻
      │
     COOH
''',
	'K': '''
      H
      │
H₂N───Cα───CH₂───CH₂───CH₂───CH₂───NH₃⁺
      │
     COOH
''',
	'R': '''
      H                           NH₂⁺
      │                           ║
H₂N───Cα───CH₂───CH₂───CH₂───NH───C
      │                           │
     COOH                         NH₂
''',
	'H': '''
      H         ╭─N═╮
      │         │ H │
H₂N───Cα───CH₂──◇   ║
      │         ╰N──╯
     COOH
''',
}

# Backbone representation (generic for all)
ASCII_ENHANCED_BACKBONE = '''
      R
      │
H₂N───Cα───COOH
      │
      H
'''


# ═══════════════════════════════════════════════════════════════════════════
# FUNCTIONAL GROUP HIGHLIGHTING
# ═══════════════════════════════════════════════════════════════════════════

FUNCTIONAL_GROUPS = {
	'G': [],
	'A': ['methyl'],
	'V': ['methyl', 'methyl'],
	'L': ['methyl', 'methyl'],
	'I': ['methyl', 'methyl'],
	'M': ['thioether'],
	'F': ['benzene'],
	'W': ['indole'],
	'P': ['pyrrolidine'],
	'S': ['hydroxyl'],
	'T': ['hydroxyl', 'methyl'],
	'C': ['thiol'],
	'Y': ['phenol'],
	'N': ['carboxamide'],
	'Q': ['carboxamide'],
	'D': ['carboxyl'],
	'E': ['carboxyl'],
	'K': ['amine'],
	'R': ['guanidinium'],
	'H': ['imidazole'],
}

FUNCTIONAL_GROUP_INFO = {
	'methyl': {
		'formula': '-CH₃',
		'description': 'Nonpolar alkyl group',
		'properties': ['hydrophobic'],
	},
	'hydroxyl': {
		'formula': '-OH',
		'description': 'Polar, can form hydrogen bonds',
		'properties': ['polar', 'h-bond donor', 'h-bond acceptor'],
	},
	'thiol': {
		'formula': '-SH',
		'description': 'Can form disulfide bonds, weak acid',
		'properties': ['polar', 'h-bond donor', 'nucleophilic'],
	},
	'thioether': {
		'formula': '-S-',
		'description': 'Sulfur linkage, oxidation-sensitive',
		'properties': ['nonpolar', 'nucleophilic'],
	},
	'carboxyl': {
		'formula': '-COOH/-COO⁻',
		'description': 'Acidic, negatively charged at physiological pH',
		'properties': ['charged', 'h-bond donor/acceptor', 'acidic'],
	},
	'carboxamide': {
		'formula': '-CONH₂',
		'description': 'Polar, can form hydrogen bonds',
		'properties': ['polar', 'h-bond donor', 'h-bond acceptor'],
	},
	'amine': {
		'formula': '-NH₃⁺',
		'description': 'Basic, positively charged at physiological pH',
		'properties': ['charged', 'h-bond donor', 'basic'],
	},
	'guanidinium': {
		'formula': '-C(=NH₂⁺)NH₂',
		'description': 'Strongly basic, always positively charged',
		'properties': ['charged', 'h-bond donor', 'basic'],
	},
	'imidazole': {
		'formula': 'C₃H₄N₂',
		'description': 'Aromatic, pH-sensitive charge, proton shuttle',
		'properties': ['aromatic', 'h-bond donor/acceptor', 'pH-sensitive'],
	},
	'benzene': {
		'formula': 'C₆H₅-',
		'description': 'Aromatic ring, hydrophobic, π-stacking',
		'properties': ['aromatic', 'hydrophobic', 'planar'],
	},
	'phenol': {
		'formula': 'C₆H₄(OH)-',
		'description': 'Aromatic ring with hydroxyl, can ionize at high pH',
		'properties': ['aromatic', 'h-bond donor', 'amphipathic'],
	},
	'indole': {
		'formula': 'C₈H₆N-',
		'description': 'Fused bicyclic aromatic, largest side chain',
		'properties': ['aromatic', 'hydrophobic', 'h-bond donor', 'UV-absorbing'],
	},
	'pyrrolidine': {
		'formula': 'C₄H₈N-',
		'description': 'Five-membered ring bonded to backbone, restricts φ angle',
		'properties': ['cyclic', 'rigid', 'helix-breaking'],
	},
}


# ═══════════════════════════════════════════════════════════════════════════
# STRUCTURE REGISTRY
# ═══════════════════════════════════════════════════════════════════════════

class StructureRegistry:
	"""manages molecular structure representations for all amino acids"""

	def __init__(self):
		self._structures: Dict[str, MolecularStructure] = {}
		self._loaded = False

	def load(self):
		"""load all structure data"""
		if self._loaded:
			return

		for code in MOLECULAR_DATA.keys():
			self._structures[code] = self._build_structure(code)

		self._loaded = True

	def _build_structure(self, code: str) -> MolecularStructure:
		"""build MolecularStructure for an amino acid"""
		data = MOLECULAR_DATA[code]

		structure = MolecularStructure(
			code=code,
			name=self._get_name(code),
			formula=data['formula'],
			smiles=data['smiles'],
		)

		# Add simple ASCII full
		if code in ASCII_SIMPLE_FULL:
			structure.add_representation(StructureRepresentation(
				rep_type=RepresentationType.ASCII_SIMPLE,
				view=StructureView.FULL,
				content=ASCII_SIMPLE_FULL[code].strip(),
				metadata={'source': 'evomon.structures'}
			))

		# Add simple ASCII side chain
		if code in ASCII_SIMPLE_SIDECHAIN:
			structure.add_representation(StructureRepresentation(
				rep_type=RepresentationType.ASCII_SIMPLE,
				view=StructureView.SIDE_CHAIN,
				content=ASCII_SIMPLE_SIDECHAIN[code],
				metadata={'source': 'evomon.structures'}
			))

		# Add enhanced ASCII full
		if code in ASCII_ENHANCED_FULL:
			structure.add_representation(StructureRepresentation(
				rep_type=RepresentationType.ASCII_ENHANCED,
				view=StructureView.FULL,
				content=ASCII_ENHANCED_FULL[code].strip(),
				metadata={'source': 'evomon.structures'}
			))

		# Add SMILES
		structure.add_representation(StructureRepresentation(
			rep_type=RepresentationType.SMILES,
			view=StructureView.FULL,
			content=data['smiles'],
			metadata={'canonical': True}
		))

		# Add colored ASCII
		colored = render_colored_structure(code)
		if colored:
			structure.add_representation(StructureRepresentation(
				rep_type=RepresentationType.ASCII_COLORED,
				view=StructureView.FULL,
				content=colored.strip(),
				metadata={'source': 'evomon.finery', 'uses_ansi': True}
			))

		return structure

	def _get_name(self, code: str) -> str:
		"""get full name for amino acid code"""
		names = {
			'A': 'Alanine', 'R': 'Arginine', 'N': 'Asparagine',
			'D': 'Aspartic Acid', 'C': 'Cysteine', 'Q': 'Glutamine',
			'E': 'Glutamic Acid', 'G': 'Glycine', 'H': 'Histidine',
			'I': 'Isoleucine', 'L': 'Leucine', 'K': 'Lysine',
			'M': 'Methionine', 'F': 'Phenylalanine', 'P': 'Proline',
			'S': 'Serine', 'T': 'Threonine', 'W': 'Tryptophan',
			'Y': 'Tyrosine', 'V': 'Valine',
		}
		return names.get(code, code)

	def get(self, code: str) -> Optional[MolecularStructure]:
		"""get structure for an amino acid"""
		if not self._loaded:
			self.load()
		return self._structures.get(code.upper())

	def get_ascii(self, code: str, enhanced: bool = True, colored: bool = False,
	              view: StructureView = StructureView.FULL) -> Optional[str]:
		"""convenience: get ASCII representation as string"""
		structure = self.get(code)
		if not structure:
			return None

		if colored:
			rep_type = RepresentationType.ASCII_COLORED
		elif enhanced:
			rep_type = RepresentationType.ASCII_ENHANCED
		else:
			rep_type = RepresentationType.ASCII_SIMPLE
		rep = structure.get(rep_type, view)
		return rep.content if rep else None

	def get_functional_groups(self, code: str) -> List[dict]:
		"""get functional group information for an amino acid"""
		groups = FUNCTIONAL_GROUPS.get(code.upper(), [])
		return [FUNCTIONAL_GROUP_INFO[g] for g in groups if g in FUNCTIONAL_GROUP_INFO]

	def list_codes(self) -> List[str]:
		"""list all available amino acid codes"""
		return list(MOLECULAR_DATA.keys())


# ═══════════════════════════════════════════════════════════════════════════
# DISPLAY HELPERS
# ═══════════════════════════════════════════════════════════════════════════

def format_structure_card(code: str, enhanced: bool = True, colored: bool = False,
                          show_info: bool = True) -> str:
	"""format a structure display card for terminal output"""
	registry = get_structure_registry()
	structure = registry.get(code)

	if not structure:
		return f"Unknown amino acid: {code}"

	lines = []
	data = MOLECULAR_DATA[code]

	# Header with optional color
	if colored:
		header_line = f"{ansi.color.cyan}{'═' * 50}{ansi.reset}"
		name_line = (f"  {ansi.bold}{structure.name}{ansi.reset} "
		             f"({ansi.color.gold}{code}{ansi.reset})  "
		             f"{ansi.dim}|{ansi.reset}  {ansi.color.light_gray}{data['formula']}{ansi.reset}  "
		             f"{ansi.dim}|{ansi.reset}  {ansi.color.green}{data['mw']:.2f} Da{ansi.reset}")
		footer_line = f"{ansi.color.cyan}{'═' * 50}{ansi.reset}"
	else:
		header_line = f"{'═' * 50}"
		name_line = f"  {structure.name} ({code})  |  {data['formula']}  |  {data['mw']:.2f} Da"
		footer_line = f"{'─' * 50}"

	lines.append(header_line)
	lines.append(name_line)
	lines.append(header_line if colored else f"{'═' * 50}")

	# Structure - use colored if requested
	if colored:
		rep = structure.get(RepresentationType.ASCII_COLORED, StructureView.FULL)
	elif enhanced:
		rep = structure.get(RepresentationType.ASCII_ENHANCED, StructureView.FULL)
	else:
		rep = structure.get(RepresentationType.ASCII_SIMPLE, StructureView.FULL)

	if rep:
		lines.append("")
		for line in rep.as_lines():
			lines.append(f"  {line}")

	if show_info:
		# SMILES
		lines.append("")
		if colored:
			lines.append(f"  {ansi.dim}SMILES:{ansi.reset} {ansi.color.light_gray}{data['smiles']}{ansi.reset}")
		else:
			lines.append(f"  SMILES: {data['smiles']}")

		# Functional groups with icons and labels
		groups = FUNCTIONAL_GROUPS.get(code, [])
		if groups:
			if colored:
				formatted_groups = []
				for g in groups:
					icon_data = FUNCTIONAL_GROUP_ICONS.get(g)
					if icon_data:
						formula, color, desc = icon_data if len(icon_data) == 3 else (*icon_data, '')
						# Show name with formula: "indole (⬡+⬠)"
						formatted_groups.append(f"{color}{g}{ansi.reset} {ansi.dim}({formula}){ansi.reset}")
					else:
						formatted_groups.append(g)
				lines.append(f"  {ansi.dim}Functional groups:{ansi.reset} {', '.join(formatted_groups)}")
			else:
				lines.append(f"  Functional groups: {', '.join(groups)}")

	lines.append(footer_line)

	return '\n'.join(lines)


def format_sidechain_comparison(codes: List[str]) -> str:
	"""format side-by-side comparison of side chains"""
	registry = get_structure_registry()

	lines = []
	lines.append("SIDE CHAIN COMPARISON")
	lines.append("─" * 60)

	for code in codes:
		structure = registry.get(code)
		if not structure:
			continue

		data = MOLECULAR_DATA.get(code, {})
		sidechain = ASCII_SIMPLE_SIDECHAIN.get(code, "?")
		groups = FUNCTIONAL_GROUPS.get(code, [])

		lines.append(f"  {code} ({structure.name})")
		lines.append(f"    R-group: {sidechain}")
		if groups:
			lines.append(f"    Features: {', '.join(groups)}")
		lines.append("")

	return '\n'.join(lines)


# ═══════════════════════════════════════════════════════════════════════════
# SINGLETON REGISTRY
# ═══════════════════════════════════════════════════════════════════════════

_structure_registry: Optional[StructureRegistry] = None


def get_structure_registry() -> StructureRegistry:
	"""get or create global structure registry"""
	global _structure_registry
	if _structure_registry is None:
		_structure_registry = StructureRegistry()
		_structure_registry.load()
	return _structure_registry
