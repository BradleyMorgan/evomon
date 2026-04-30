"""evomon.registry: amino acid card definitions

loads and manages all amino acid data, abilities, and type relationships.
"""

from pathlib import Path
from typing import Dict, List, Optional
import sys

from .schema import (
	AminoAcid, AminoType, Stats, Ability, Move,
	TriggerType, StatusEffect, Modifier
)


# === TYPE EFFECTIVENESS CHART ===
# multiplier for damage: >1 = super effective, <1 = not effective

TYPE_CHART: Dict[AminoType, Dict[AminoType, float]] = {
	AminoType.POLAR: {
		AminoType.HYDROPHOBIC: 1.5,   # water disrupts hydrophobic
		AminoType.POSITIVE: 0.8,
		AminoType.NEGATIVE: 0.8,
	},
	AminoType.HYDROPHOBIC: {
		AminoType.POLAR: 0.7,          # repelled by water
		AminoType.HYDROPHOBIC: 1.2,    # like attracts like (clustering)
		AminoType.AROMATIC: 1.3,       # pi-stacking interactions
	},
	AminoType.POSITIVE: {
		AminoType.NEGATIVE: 1.8,       # opposite charges attract (strong)
		AminoType.POSITIVE: 0.5,       # repulsion
		AminoType.AROMATIC: 1.2,       # cation-pi interaction
	},
	AminoType.NEGATIVE: {
		AminoType.POSITIVE: 1.8,       # opposite charges attract
		AminoType.NEGATIVE: 0.5,       # repulsion
	},
	AminoType.AROMATIC: {
		AminoType.AROMATIC: 1.4,       # pi-pi stacking
		AminoType.HYDROPHOBIC: 1.1,
	},
	AminoType.TINY: {
		AminoType.RIGID: 1.3,          # can slip past
	},
	AminoType.RIGID: {
		AminoType.FLEXIBLE: 0.8,       # can't catch
		AminoType.TINY: 0.8,
	},
}


def get_type_multiplier(attacker_types: List[AminoType],
                        defender_types: List[AminoType]) -> float:
	"""calculate combined type effectiveness multiplier"""
	multiplier = 1.0
	for atk_type in attacker_types:
		chart = TYPE_CHART.get(atk_type, {})
		for def_type in defender_types:
			if def_type in chart:
				multiplier *= chart[def_type]
	return multiplier


# === AMINO ACID DEFINITIONS ===

# full amino acid data
AA_DATA = {
	'A': {
		'name': 'Alanine',
		'abbr': 'Ala',
		'types': [AminoType.HYDROPHOBIC, AminoType.ALIPHATIC, AminoType.TINY],
		'side_chain': 'Methyl (-CH3)',
		'description': 'Small and simple. The vanilla of amino acids.',
		'stats': {'hp': 27.5, 'attack': 8.1, 'defense': 6.1, 'speed': 7.1, 'charge': 0.0},
	},
	'R': {
		'name': 'Arginine',
		'abbr': 'Arg',
		'types': [AminoType.POSITIVE, AminoType.POLAR],
		'side_chain': 'Guanidinium group',
		'description': 'Highly positive. Always charged, always ready.',
		'stats': {'hp': 64.5, 'attack': 10.5, 'defense': 6.0, 'speed': 5.2, 'charge': 10.8},
		'abilities': ['charge_burst'],
	},
	'N': {
		'name': 'Asparagine',
		'abbr': 'Asn',
		'types': [AminoType.POLAR],
		'side_chain': 'Carboxamide (-CONH2)',
		'description': 'Polar but neutral. A peacekeeper.',
		'stats': {'hp': 40.0, 'attack': 11.6, 'defense': 0.6, 'speed': 6.5, 'charge': 0.0},
	},
	'D': {
		'name': 'Aspartic Acid',
		'abbr': 'Asp',
		'types': [AminoType.NEGATIVE, AminoType.POLAR],
		'side_chain': 'Carboxyl (-COO-)',
		'description': 'Negatively charged acid. Bitter but essential.',
		'stats': {'hp': 36.0, 'attack': 13.0, 'defense': 4.6, 'speed': 4.4, 'charge': -3.9},
		'abilities': ['acid_spray'],
	},
	'C': {
		'name': 'Cysteine',
		'abbr': 'Cys',
		'types': [AminoType.POLAR, AminoType.SPECIAL],
		'side_chain': 'Thiol (-SH)',
		'description': 'Can form disulfide bonds. The bridge builder.',
		'stats': {'hp': 35.5, 'attack': 5.5, 'defense': 10.7, 'speed': 11.9, 'charge': 0.0},
		'abilities': ['disulfide_link'],
	},
	'Q': {
		'name': 'Glutamine',
		'abbr': 'Gln',
		'types': [AminoType.POLAR],
		'side_chain': 'Carboxamide (-CH2-CONH2)',
		'description': 'Longer asparagine. More reach, same diplomacy.',
		'stats': {'hp': 49.5, 'attack': 10.5, 'defense': 0.0, 'speed': 4.4, 'charge': 0.0},
	},
	'E': {
		'name': 'Glutamic Acid',
		'abbr': 'Glu',
		'types': [AminoType.NEGATIVE, AminoType.POLAR],
		'side_chain': 'Carboxyl (-CH2-COO-)',
		'description': 'Negatively charged. MSG in protein form.',
		'stats': {'hp': 53.0, 'attack': 12.3, 'defense': 4.7, 'speed': 5.5, 'charge': -3.2},
		'abilities': ['acid_spray'],
	},
	'G': {
		'name': 'Glycine',
		'abbr': 'Gly',
		'types': [AminoType.TINY, AminoType.FLEXIBLE, AminoType.SPECIAL],
		'side_chain': 'Hydrogen (-H)',
		'description': 'The smallest. Ultimate flexibility, no ego.',
		'stats': {'hp': 20.0, 'attack': 9.0, 'defense': 0.7, 'speed': 15.2, 'charge': 0.0},
		'abilities': ['slip_through', 'flex_dodge'],
	},
	'H': {
		'name': 'Histidine',
		'abbr': 'His',
		'types': [AminoType.POSITIVE, AminoType.AROMATIC, AminoType.SPECIAL],
		'side_chain': 'Imidazole ring',
		'description': 'pH-sensitive charger. Adapts to environment.',
		'stats': {'hp': 51.5, 'attack': 10.4, 'defense': 6.1, 'speed': 6.0, 'charge': 6.0},
		'abilities': ['ph_shift', 'adaptive_charge'],
	},
	'I': {
		'name': 'Isoleucine',
		'abbr': 'Ile',
		'types': [AminoType.HYDROPHOBIC, AminoType.ALIPHATIC],
		'side_chain': 'Branched chain',
		'description': 'Bulky and hydrophobic. Strong silent type.',
		'stats': {'hp': 56.5, 'attack': 5.2, 'defense': 22.2, 'speed': 3.7, 'charge': 0.0},
	},
	'L': {
		'name': 'Leucine',
		'abbr': 'Leu',
		'types': [AminoType.HYDROPHOBIC, AminoType.ALIPHATIC],
		'side_chain': 'Isobutyl (-CH2-CH(CH3)2)',
		'description': 'Most common hydrophobic. The workhorse.',
		'stats': {'hp': 56.5, 'attack': 4.9, 'defense': 15.3, 'speed': 6.9, 'charge': 0.0},
	},
	'K': {
		'name': 'Lysine',
		'abbr': 'Lys',
		'types': [AminoType.POSITIVE, AminoType.POLAR],
		'side_chain': 'Amino group (-NH3+)',
		'description': 'Positively charged. Social and reactive.',
		'stats': {'hp': 59.0, 'attack': 11.3, 'defense': 11.5, 'speed': 6.0, 'charge': 9.7},
		'abilities': ['charge_burst'],
	},
	'M': {
		'name': 'Methionine',
		'abbr': 'Met',
		'types': [AminoType.HYDROPHOBIC, AminoType.SPECIAL],
		'side_chain': 'Thioether (-S-CH3)',
		'description': 'Start codon amino acid. The initiator.',
		'stats': {'hp': 52.5, 'attack': 5.3, 'defense': 11.8, 'speed': 10.0, 'charge': 0.0},
		'abilities': ['initiate'],
	},
	'F': {
		'name': 'Phenylalanine',
		'abbr': 'Phe',
		'types': [AminoType.HYDROPHOBIC, AminoType.AROMATIC],
		'side_chain': 'Benzyl (-CH2-C6H5)',
		'description': 'Aromatic powerhouse. Big ring energy.',
		'stats': {'hp': 64.5, 'attack': 5.8, 'defense': 20.2, 'speed': 5.3, 'charge': 0.0},
		'abilities': ['pi_stack'],
	},
	'P': {
		'name': 'Proline',
		'abbr': 'Pro',
		'types': [AminoType.HYDROPHOBIC, AminoType.RIGID, AminoType.SPECIAL],
		'side_chain': 'Pyrrolidine ring',
		'description': 'The helix breaker. Forces structure changes.',
		'stats': {'hp': 41.5, 'attack': 8.0, 'defense': 19.5, 'speed': 0.6, 'charge': 0.0},
		'abilities': ['structure_break'],
	},
	'S': {
		'name': 'Serine',
		'abbr': 'Ser',
		'types': [AminoType.POLAR, AminoType.TINY],
		'side_chain': 'Hydroxyl (-OH)',
		'description': 'Phosphorylation site. Small but significant.',
		'stats': {'hp': 23.0, 'attack': 9.2, 'defense': 0.5, 'speed': 8.4, 'charge': 0.0},
		'abilities': ['phospho_site'],
	},
	'T': {
		'name': 'Threonine',
		'abbr': 'Thr',
		'types': [AminoType.POLAR],
		'side_chain': 'Hydroxyl + methyl',
		'description': 'Serine\'s bigger sibling. Also phosphorylatable.',
		'stats': {'hp': 37.0, 'attack': 8.6, 'defense': 0.5, 'speed': 7.5, 'charge': 0.0},
		'abilities': ['phospho_site'],
	},
	'W': {
		'name': 'Tryptophan',
		'abbr': 'Trp',
		'types': [AminoType.HYDROPHOBIC, AminoType.AROMATIC],
		'side_chain': 'Indole ring',
		'description': 'The largest. Rare and powerful. Absorbs UV.',
		'stats': {'hp': 80.8, 'attack': 5.4, 'defense': 26.5, 'speed': 7.6, 'charge': 0.0},
		'abilities': ['uv_absorb', 'pi_stack'],
	},
	'Y': {
		'name': 'Tyrosine',
		'abbr': 'Tyr',
		'types': [AminoType.POLAR, AminoType.AROMATIC],
		'side_chain': 'Phenol (-C6H4-OH)',
		'description': 'Aromatic but polar. The balanced fighter.',
		'stats': {'hp': 68.0, 'attack': 6.2, 'defense': 18.8, 'speed': 8.4, 'charge': 0.0},
		'abilities': ['phospho_site', 'pi_stack'],
	},
	'V': {
		'name': 'Valine',
		'abbr': 'Val',
		'types': [AminoType.HYDROPHOBIC, AminoType.ALIPHATIC],
		'side_chain': 'Isopropyl (-CH(CH3)2)',
		'description': 'Branched and bulky. Solid defender.',
		'stats': {'hp': 43.0, 'attack': 5.9, 'defense': 13.2, 'speed': 3.7, 'charge': 0.0},
	},
}


# === ABILITY DEFINITIONS ===

ABILITY_DEFS = {
	'charge_burst': Ability(
		id='charge_burst',
		name='Charge Burst',
		description='Release stored charge for bonus damage against oppositely charged targets.',
		energy_cost=25,
		cooldown=2,
		trigger=TriggerType.ON_ATTACK,
		effects={
			'bonus_damage_vs': [AminoType.NEGATIVE],
			'bonus_multiplier': 1.5,
			'self_damage': 5,
		}
	),
	'acid_spray': Ability(
		id='acid_spray',
		name='Acid Spray',
		description='Lower target defense with corrosive attack.',
		energy_cost=20,
		cooldown=3,
		trigger=TriggerType.ON_ATTACK,
		effects={
			'apply_debuff': {'stat': 'defense', 'value': -3, 'duration': 3},
		}
	),
	'disulfide_link': Ability(
		id='disulfide_link',
		name='Disulfide Link',
		description='Form a covalent bond with another Cysteine in the chain.',
		energy_cost=40,
		cooldown=0,
		uses_per_battle=1,
		trigger=TriggerType.ON_TURN_END,
		effects={
			'link_to': 'C',  # can only link with other Cys
			'stability_bonus': 20,
			'apply_status': StatusEffect.LINKED,
		}
	),
	'slip_through': Ability(
		id='slip_through',
		name='Slip Through',
		description='Tiny size allows evasion of first attack.',
		energy_cost=0,
		trigger=TriggerType.PASSIVE,
		effects={
			'first_attack_evade': 0.5,  # 50% chance to evade first hit
		}
	),
	'flex_dodge': Ability(
		id='flex_dodge',
		name='Flex Dodge',
		description='High flexibility grants evasion bonus.',
		energy_cost=10,
		cooldown=1,
		trigger=TriggerType.ON_DEFEND,
		effects={
			'evasion_boost': 0.3,
		}
	),
	'ph_shift': Ability(
		id='ph_shift',
		name='pH Shift',
		description='Alter local pH, affecting charged amino acids.',
		energy_cost=30,
		cooldown=4,
		trigger=TriggerType.ON_TURN_START,
		effects={
			'environment_change': {'ph': -1.0, 'duration': 3},
			'boost_self_charge': True,
		}
	),
	'adaptive_charge': Ability(
		id='adaptive_charge',
		name='Adaptive Charge',
		description='Gain positive charge at low pH.',
		energy_cost=0,
		trigger=TriggerType.PASSIVE,
		effects={
			'ph_threshold': 6.5,
			'gain_type': AminoType.POSITIVE,
		}
	),
	'initiate': Ability(
		id='initiate',
		name='Initiate',
		description='Bonus stats when first in chain.',
		energy_cost=0,
		trigger=TriggerType.ON_CHAIN_POSITION,
		effects={
			'position': 0,
			'stat_boost': {'attack': 5, 'speed': 5},
		}
	),
	'pi_stack': Ability(
		id='pi_stack',
		name='Pi Stack',
		description='Aromatic rings stack for bonus defense against aromatics.',
		energy_cost=0,
		trigger=TriggerType.PASSIVE,
		effects={
			'vs_type': AminoType.AROMATIC,
			'defense_boost': 1.3,
		}
	),
	'structure_break': Ability(
		id='structure_break',
		name='Structure Break',
		description='Force a turn in the protein chain. Adds strain but breaks patterns.',
		energy_cost=15,
		cooldown=0,
		trigger=TriggerType.ON_TURN_END,
		effects={
			'add_strain': 10,
			'break_helix': True,
			'disrupt_pattern': True,
		}
	),
	'phospho_site': Ability(
		id='phospho_site',
		name='Phosphorylation Site',
		description='Can receive phosphate group for massive stat boost.',
		energy_cost=50,
		cooldown=0,
		uses_per_battle=1,
		trigger=TriggerType.ON_LOW_HP,
		trigger_chance=0.3,
		effects={
			'apply_status': StatusEffect.ENERGIZED,
			'stat_boost': {'attack': 10, 'defense': 10, 'speed': 5},
		}
	),
	'uv_absorb': Ability(
		id='uv_absorb',
		name='UV Absorption',
		description='Absorb energy from light, restoring HP and energy.',
		energy_cost=0,
		cooldown=3,
		trigger=TriggerType.ON_TURN_START,
		effects={
			'restore_hp': 10,
			'restore_energy': 20,
			'requires_environment': 'uv_present',
		}
	),
}


# === MOVE DEFINITIONS ===

BASIC_MOVES = {
	'tackle': Move(
		id='tackle',
		name='Tackle',
		description='A basic physical attack.',
		power=10,
		accuracy=1.0,
		energy_cost=10,
		move_type=AminoType.HYDROPHOBIC,
	),
	'polar_strike': Move(
		id='polar_strike',
		name='Polar Strike',
		description='Attack with polar force.',
		power=15,
		accuracy=0.9,
		energy_cost=15,
		move_type=AminoType.POLAR,
	),
	'charge_blast': Move(
		id='charge_blast',
		name='Charge Blast',
		description='Release electrical charge.',
		power=20,
		accuracy=0.85,
		energy_cost=25,
		move_type=AminoType.POSITIVE,
	),
	'acid_touch': Move(
		id='acid_touch',
		name='Acid Touch',
		description='Corrosive negative charge attack.',
		power=18,
		accuracy=0.9,
		energy_cost=20,
		move_type=AminoType.NEGATIVE,
	),
	'hydrophobic_wall': Move(
		id='hydrophobic_wall',
		name='Hydrophobic Wall',
		description='Defensive stance using hydrophobic core.',
		power=0,
		accuracy=1.0,
		energy_cost=10,
		move_type=AminoType.HYDROPHOBIC,
		is_physical=False,
		effects={'defense_boost': 1.5, 'duration': 1},
	),
	'ring_slam': Move(
		id='ring_slam',
		name='Ring Slam',
		description='Aromatic ring attack with pi-stacking.',
		power=22,
		accuracy=0.8,
		energy_cost=25,
		move_type=AminoType.AROMATIC,
	),
}


# === REGISTRY CLASS ===

class Registry:
	"""manages all game data"""

	def __init__(self, aaindex_path: str = None):
		self.amino_acids: Dict[str, AminoAcid] = {}
		self.abilities: Dict[str, Ability] = ABILITY_DEFS.copy()
		self.moves: Dict[str, Move] = BASIC_MOVES.copy()
		self.aaindex_path = aaindex_path

	def load(self, use_aaindex: bool = True) -> dict:
		"""load all amino acid definitions\nreturns: load result"""
		loaded = 0

		for code, data in AA_DATA.items():
			# create stats with minimum floors
			stats_data = data.get('stats', {})
			stats = Stats(
				hp=max(20.0, stats_data.get('hp', 50)),         # minimum 20 HP
				attack=max(3.0, stats_data.get('attack', 10)),  # minimum 3 ATK
				defense=max(1.0, stats_data.get('defense', 10)), # minimum 1 DEF
				speed=max(1.0, stats_data.get('speed', 10)),    # minimum 1 SPD
				charge=stats_data.get('charge', 0),
				energy=100.0
			)

			# gather abilities
			ability_ids = data.get('abilities', [])
			abilities = [self.abilities[aid] for aid in ability_ids if aid in self.abilities]

			# assign moves based on types
			moves = [self.moves['tackle']]  # everyone gets tackle
			types = data.get('types', [])

			if AminoType.POLAR in types:
				moves.append(self.moves['polar_strike'])
			if AminoType.POSITIVE in types:
				moves.append(self.moves['charge_blast'])
			if AminoType.NEGATIVE in types:
				moves.append(self.moves['acid_touch'])
			if AminoType.HYDROPHOBIC in types:
				moves.append(self.moves['hydrophobic_wall'])
			if AminoType.AROMATIC in types:
				moves.append(self.moves['ring_slam'])

			# create amino acid
			aa = AminoAcid(
				code=code,
				name=data['name'],
				abbreviation=data.get('abbr', code),
				types=types,
				base_stats=stats,
				abilities=abilities,
				moves=moves,
				description=data.get('description', ''),
				side_chain=data.get('side_chain', ''),
			)

			self.amino_acids[code] = aa
			loaded += 1

		return {
			'success': True,
			'amino_acids': loaded,
			'abilities': len(self.abilities),
			'moves': len(self.moves),
		}

	def get(self, code: str) -> Optional[AminoAcid]:
		"""get amino acid by single-letter code"""
		return self.amino_acids.get(code.upper())

	def get_fresh(self, code: str) -> Optional[AminoAcid]:
		"""get a fresh copy with reset state"""
		aa = self.get(code)
		if aa:
			# create new instance with same base data
			import copy
			fresh = copy.deepcopy(aa)
			fresh.reset_state()
			return fresh
		return None

	def list_codes(self) -> List[str]:
		"""list all amino acid codes"""
		return list(self.amino_acids.keys())


# singleton instance
_registry: Optional[Registry] = None


def get_registry() -> Registry:
	"""get or create global registry"""
	global _registry
	if _registry is None:
		_registry = Registry()
		_registry.load()
	return _registry
