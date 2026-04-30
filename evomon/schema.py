"""evomon.schema: core data structures

defines all game entities with extensibility in mind.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum, auto


# === ENUMS ===

class AminoType(Enum):
	"""amino acid type classification (like pokemon types)"""
	HYDROPHOBIC = auto()   # water-fearing (A, V, L, I, M, F, W, P)
	POLAR = auto()         # neutral but polar (S, T, N, Q, Y, C)
	POSITIVE = auto()      # positively charged (K, R, H)
	NEGATIVE = auto()      # negatively charged (D, E)
	SPECIAL = auto()       # unique behaviors (G, P, C)
	AROMATIC = auto()      # ring structures (F, Y, W, H)
	ALIPHATIC = auto()     # carbon chains (A, V, L, I)
	TINY = auto()          # very small (G, A, S)
	FLEXIBLE = auto()      # high conformational freedom (G)
	RIGID = auto()         # restricted movement (P)


class StatusEffect(Enum):
	"""status conditions that persist across turns"""
	NONE = auto()
	CHARGED = auto()       # extra damage from charge interactions
	SHIELDED = auto()      # reduced incoming damage
	LINKED = auto()        # disulfide bond formed
	DESTABILIZED = auto()  # increased damage taken
	ENERGIZED = auto()     # bonus energy regen
	EXHAUSTED = auto()     # reduced energy regen
	DENATURED = auto()     # severely weakened (near death)


class TriggerType(Enum):
	"""when abilities can activate"""
	ON_ATTACK = auto()
	ON_DEFEND = auto()
	ON_TURN_START = auto()
	ON_TURN_END = auto()
	ON_DAMAGE_TAKEN = auto()
	ON_DAMAGE_DEALT = auto()
	ON_LOW_HP = auto()
	ON_ENVIRONMENT_CHANGE = auto()
	ON_CHAIN_POSITION = auto()  # first, last, specific position
	PASSIVE = auto()            # always active


class RepresentationType(Enum):
	"""molecular structure representation formats"""
	ASCII_SIMPLE = auto()       # basic text characters only (-, |, /, \)
	ASCII_ENHANCED = auto()     # unicode box drawing, special chars
	ASCII_COLORED = auto()      # enhanced + ANSI color codes
	SMILES = auto()             # simplified molecular input line entry
	PNG = auto()                # raster image
	SVG = auto()                # vector image
	MOL2 = auto()               # 3D coordinate file
	PDB = auto()                # protein data bank format


class StructureView(Enum):
	"""which part of the molecule to display"""
	FULL = auto()               # entire amino acid
	SIDE_CHAIN = auto()         # R-group only
	BACKBONE = auto()           # N-Ca-C backbone only
	FUNCTIONAL_GROUPS = auto()  # highlight functional groups
	SKELETON = auto()           # carbon skeleton only


# === CORE STATS ===

@dataclass
class Stats:
	"""base statistics for an amino acid"""
	hp: float = 50.0           # health/durability (from volume)
	attack: float = 10.0       # offensive power (from polarity)
	defense: float = 10.0      # damage reduction (from hydrophobicity)
	speed: float = 10.0        # turn order, evasion (from beta-turn)
	charge: float = 0.0        # electrical charge effect (from isoelectric)
	energy: float = 100.0      # resource pool for abilities

	def __add__(self, other: 'Stats') -> 'Stats':
		"""combine stats (for buffs)"""
		return Stats(
			hp=self.hp + other.hp,
			attack=self.attack + other.attack,
			defense=self.defense + other.defense,
			speed=self.speed + other.speed,
			charge=self.charge + other.charge,
			energy=self.energy + other.energy
		)

	def scale(self, factor: float) -> 'Stats':
		"""scale all stats by factor"""
		return Stats(
			hp=self.hp * factor,
			attack=self.attack * factor,
			defense=self.defense * factor,
			speed=self.speed * factor,
			charge=self.charge * factor,
			energy=self.energy
		)


@dataclass
class Modifier:
	"""a buff or debuff applied to stats"""
	name: str
	stat: str                  # which stat to modify
	value: float               # flat or multiplier
	is_multiplier: bool = False
	duration: int = -1         # turns remaining (-1 = permanent)
	source: str = ''           # what applied this

	def apply(self, base: float) -> float:
		if self.is_multiplier:
			return base * self.value
		return base + self.value


# === MOLECULAR STRUCTURE ===

@dataclass
class StructureRepresentation:
	"""a single representation of molecular structure"""
	rep_type: RepresentationType
	view: StructureView
	content: Any                   # str for ASCII, bytes for images, path for files
	width: int = 0                 # character width for ASCII, pixels for images
	height: int = 0                # character height for ASCII, pixels for images
	metadata: Dict[str, Any] = field(default_factory=dict)  # additional info

	def is_text(self) -> bool:
		"""check if this is a text-based representation"""
		return self.rep_type in (
			RepresentationType.ASCII_SIMPLE,
			RepresentationType.ASCII_ENHANCED,
			RepresentationType.ASCII_COLORED,
			RepresentationType.SMILES,
		)

	def is_image(self) -> bool:
		"""check if this is an image representation"""
		return self.rep_type in (
			RepresentationType.PNG,
			RepresentationType.SVG,
		)

	def as_lines(self) -> List[str]:
		"""get content as list of lines (for text representations)"""
		if isinstance(self.content, str):
			return self.content.split('\n')
		elif isinstance(self.content, list):
			return self.content
		return []


@dataclass
class MolecularStructure:
	"""container for all representations of an amino acid's structure"""
	code: str                      # amino acid single letter code
	name: str                      # full name
	formula: str                   # molecular formula (e.g., C3H7NO2)
	smiles: str = ''               # canonical SMILES string
	representations: Dict[tuple, StructureRepresentation] = field(default_factory=dict)
	# key is (RepresentationType, StructureView) tuple

	def add_representation(self, rep: StructureRepresentation):
		"""add a representation"""
		key = (rep.rep_type, rep.view)
		self.representations[key] = rep

	def get(self, rep_type: RepresentationType,
	        view: StructureView = StructureView.FULL) -> Optional[StructureRepresentation]:
		"""get a specific representation"""
		return self.representations.get((rep_type, view))

	def get_ascii(self, enhanced: bool = True,
	              colored: bool = False,
	              view: StructureView = StructureView.FULL) -> Optional[StructureRepresentation]:
		"""convenience method to get ASCII representation"""
		if colored:
			rep_type = RepresentationType.ASCII_COLORED
		elif enhanced:
			rep_type = RepresentationType.ASCII_ENHANCED
		else:
			rep_type = RepresentationType.ASCII_SIMPLE
		return self.get(rep_type, view)

	def list_available(self) -> List[tuple]:
		"""list all available representations"""
		return list(self.representations.keys())


# === ABILITIES ===

@dataclass
class Ability:
	"""a special move or passive effect"""
	id: str                    # unique identifier
	name: str                  # display name
	description: str           # what it does

	# costs and limits
	energy_cost: float = 0.0
	cooldown: int = 0          # turns before reuse
	uses_per_battle: int = -1  # -1 = unlimited

	# triggers
	trigger: TriggerType = TriggerType.ON_ATTACK
	trigger_chance: float = 1.0  # probability of activation

	# effects (defined as data, interpreted by engine)
	effects: Dict[str, Any] = field(default_factory=dict)

	# state
	current_cooldown: int = 0
	uses_remaining: int = -1


@dataclass
class Move:
	"""an action taken during a turn"""
	id: str
	name: str
	description: str

	# base power
	power: float = 10.0
	accuracy: float = 1.0      # hit chance

	# costs
	energy_cost: float = 10.0

	# type for effectiveness
	move_type: AminoType = AminoType.HYDROPHOBIC

	# stat used for damage
	attack_stat: str = 'attack'
	defense_stat: str = 'defense'

	# special flags
	priority: int = 0          # higher = goes first
	is_physical: bool = True   # vs special (uses different stats)
	makes_contact: bool = True # triggers contact abilities

	# additional effects
	effects: Dict[str, Any] = field(default_factory=dict)


# === BATTLE STATE ===

@dataclass
class BattleState:
	"""current state of an amino acid in battle"""
	current_hp: float = 50.0
	current_energy: float = 100.0

	# status
	status: StatusEffect = StatusEffect.NONE
	status_turns: int = 0

	# modifiers
	modifiers: List[Modifier] = field(default_factory=list)

	# ability tracking
	ability_cooldowns: Dict[str, int] = field(default_factory=dict)

	# battle history
	damage_dealt: float = 0.0
	damage_taken: float = 0.0
	turns_active: int = 0

	def is_alive(self) -> bool:
		return self.current_hp > 0

	def get_effective_stat(self, stat_name: str, base_value: float) -> float:
		"""apply all modifiers to a stat"""
		value = base_value
		for mod in self.modifiers:
			if mod.stat == stat_name:
				value = mod.apply(value)
		return max(0, value)

	def tick_modifiers(self):
		"""reduce duration of all modifiers, remove expired"""
		remaining = []
		for mod in self.modifiers:
			if mod.duration > 0:
				mod.duration -= 1
				if mod.duration > 0:
					remaining.append(mod)
			elif mod.duration == -1:  # permanent
				remaining.append(mod)
		self.modifiers = remaining


# === AMINO ACID (THE "CARD") ===

@dataclass
class AminoAcid:
	"""a complete amino acid card"""
	# identity
	code: str                  # single letter (A, R, N, etc.)
	name: str                  # full name (Alanine, etc.)
	abbreviation: str = ''     # three letter (Ala, Arg, etc.)

	# classification
	types: List[AminoType] = field(default_factory=list)

	# base stats (immutable)
	base_stats: Stats = field(default_factory=Stats)

	# abilities
	abilities: List[Ability] = field(default_factory=list)

	# available moves
	moves: List[Move] = field(default_factory=list)

	# battle state (mutable)
	state: BattleState = field(default_factory=BattleState)

	# flavor
	description: str = ''
	side_chain: str = ''       # R-group description

	# molecular structure (lazy-loaded)
	structure: Optional[MolecularStructure] = None

	def reset_state(self):
		"""reset to full health/energy for new battle"""
		self.state = BattleState(
			current_hp=self.base_stats.hp,
			current_energy=self.base_stats.energy
		)

	def get_stat(self, stat_name: str) -> float:
		"""get effective stat value with modifiers"""
		base = getattr(self.base_stats, stat_name, 0)
		return self.state.get_effective_stat(stat_name, base)


# === ENVIRONMENT ===

@dataclass
class Environment:
	"""the battle environment affecting all combatants"""
	name: str = 'Cytoplasm'
	description: str = 'Standard cellular environment'

	# chemical conditions
	ph: float = 7.0
	temperature: float = 310.0  # kelvin (37°C body temp)
	ionic_strength: float = 0.15

	# context
	solvent: str = 'aqueous'   # aqueous, membrane, interface

	# modifiers applied to all combatants
	global_modifiers: List[Modifier] = field(default_factory=list)

	# type effectiveness changes
	type_boosts: Dict[AminoType, float] = field(default_factory=dict)
	type_nerfs: Dict[AminoType, float] = field(default_factory=dict)

	# special rules
	flags: Dict[str, Any] = field(default_factory=dict)


# === PROTEIN STATE ===

@dataclass
class ProteinState:
	"""cumulative state of the growing protein chain"""
	# sequence
	chain: List[str] = field(default_factory=list)

	# health metrics
	total_strain: float = 0.0
	stability_score: float = 100.0
	fold_progress: float = 0.0

	# special bonds
	disulfide_bonds: List[tuple] = field(default_factory=list)

	# battle history
	battles_fought: int = 0
	total_damage: float = 0.0

	# statistics
	bond_scores: List[float] = field(default_factory=list)
	battle_results: List[dict] = field(default_factory=list)


# === BATTLE RESULT ===

@dataclass
class BattleResult:
	"""outcome of a single bond battle"""
	position: int
	aa1_code: str
	aa2_code: str

	# outcome
	winner: str                # code of winner
	loser: str                 # code of loser
	is_draw: bool = False

	# damage
	aa1_damage_dealt: float = 0.0
	aa2_damage_dealt: float = 0.0
	aa1_final_hp: float = 0.0
	aa2_final_hp: float = 0.0

	# turns
	total_turns: int = 0

	# effects on protein
	strain_added: float = 0.0
	stability_change: float = 0.0

	# log
	turn_log: List[str] = field(default_factory=list)
