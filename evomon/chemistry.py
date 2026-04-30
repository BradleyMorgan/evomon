"""evomon.chemistry: translation layer between game and chemistry concepts

Maps battle terminology to biochemistry concepts and provides
contextual explanations for the simulation.
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
from .schema import AminoType, BattleResult


# === TERMINOLOGY GLOSSARY ===

GLOSSARY = {
	# Battle Terms → Chemistry Concepts
	'battle': {
		'term': 'Bond Battle',
		'chemistry': 'Pairwise Interaction Resolution',
		'explanation': (
			'When two amino acids form a peptide bond, their side chains '
			'interact through various forces (hydrophobic, electrostatic, '
			'hydrogen bonding). The "battle" simulates this energy resolution '
			'process as the residues find their equilibrium conformation.'
		),
	},
	'winner': {
		'term': 'Winner / Dominant Residue',
		'chemistry': 'Conformational Influence',
		'explanation': (
			'The "winner" is the residue whose properties dominate the local '
			'backbone conformation. Large, rigid, or strongly-interacting '
			'residues tend to "win" because they constrain the conformational '
			'freedom of their neighbors. Proline always wins because it locks '
			'the backbone. Glycine often loses because it has maximum flexibility.'
		),
	},
	'damage': {
		'term': 'Damage Dealt',
		'chemistry': 'Interaction Energy',
		'explanation': (
			'Damage represents the magnitude of forces exchanged during '
			'conformational resolution. High "damage" means strong interactions '
			'are at play—this could be favorable (stabilizing) or unfavorable '
			'(straining) depending on context. Think of it as |ΔG| of interaction.'
		),
	},
	'hp': {
		'term': 'HP (Health Points)',
		'chemistry': 'Conformational Resilience',
		'explanation': (
			'HP is derived from molecular volume and mass. Larger residues '
			'have more "conformational inertia"—they take longer to be forced '
			'into unfavorable states. A residue reaching 0 HP means it has '
			'been fully constrained by its neighbor\'s influence.'
		),
	},
	'strain': {
		'term': 'Bond Strain',
		'chemistry': 'Conformational Strain Energy',
		'explanation': (
			'Strain accumulates when residues have conflicting conformational '
			'preferences. High strain = unfavorable interactions that stress '
			'the local backbone. Low strain = compatible residues that settle '
			'quickly into a comfortable arrangement.'
		),
	},
	'turns': {
		'term': 'Battle Turns',
		'chemistry': 'Equilibration Cycles',
		'explanation': (
			'The number of turns represents how many "cycles" of conformational '
			'adjustment were needed to reach equilibrium. Quick battles (1-3 turns) '
			'indicate highly compatible pairs. Long battles (10+ turns) suggest '
			'contested conformational space requiring extensive negotiation.'
		),
	},
	'type_effectiveness': {
		'term': 'Type Effectiveness',
		'chemistry': 'Interaction Compatibility',
		'explanation': (
			'Types reflect chemical properties (hydrophobic, charged, aromatic). '
			'Type effectiveness models how different property combinations interact: '
			'POSITIVE vs NEGATIVE = strong attraction (super effective), '
			'HYDROPHOBIC vs POLAR = repulsion (not effective). This is analogous '
			'to interaction potential energy surfaces.'
		),
	},
	'environment': {
		'term': 'Battle Environment',
		'chemistry': 'Solvent/Cellular Context',
		'explanation': (
			'Environment (pH, temperature, solvent type) affects which residue '
			'properties dominate. In membranes, hydrophobic residues thrive. '
			'In acidic vesicles, charged residues are protonated. This models '
			'how protein behavior changes with cellular localization.'
		),
	},
	'stability': {
		'term': 'Protein Stability',
		'chemistry': 'Folding Favorability (ΔG)',
		'explanation': (
			'Cumulative stability score estimates folding favorability. '
			'Positive = favorable folding energy (stable structure). '
			'Negative = unfavorable (aggregation-prone, unstable). '
			'This aggregates all pairwise interaction contributions.'
		),
	},
	'knockout': {
		'term': 'KO (Knockout)',
		'chemistry': 'Conformational Dominance',
		'explanation': (
			'When a residue is "knocked out," it means its conformational '
			'preferences have been fully overridden by its neighbor. The KO\'d '
			'residue adopts whatever conformation the winner dictates. This is '
			'not destruction—it\'s conformational submission.'
		),
	},
	'moves': {
		'term': 'Battle Moves',
		'chemistry': 'Interaction Modes',
		'explanation': (
			'Moves represent different ways residues can influence each other: '
			'Polar Strike = hydrogen bonding attempts, '
			'Hydrophobic Wall = van der Waals shielding, '
			'Ring Slam = π-stacking interactions, '
			'Charge Surge = electrostatic effects.'
		),
	},
	'abilities': {
		'term': 'Special Abilities',
		'chemistry': 'Unique Chemical Behaviors',
		'explanation': (
			'Abilities model residue-specific chemistry: '
			'Cysteine\'s disulfide_link = covalent crosslinking capability, '
			'Tryptophan\'s uv_absorption = fluorescence/energy absorption, '
			'Proline\'s backbone_lock = imino acid rigidity.'
		),
	},
}


# === BOND CHARACTER CLASSIFICATION ===

def classify_bond_character(result: BattleResult, aa1_types: List[AminoType],
                            aa2_types: List[AminoType]) -> Dict:
	"""
	Classify the character of a pairwise bond based on battle outcome.

	Returns a dict with:
	- primary_character: dominant interaction type
	- interaction_mode: how the residues relate
	- compatibility: how well-matched they are
	- notes: chemistry insights
	"""

	# Determine primary interaction types
	all_types = set(aa1_types + aa2_types)

	# Classify by dominant interaction
	if AminoType.POSITIVE in all_types and AminoType.NEGATIVE in all_types:
		primary = 'electrostatic'
		mode = 'salt bridge potential'
	elif AminoType.AROMATIC in aa1_types and AminoType.AROMATIC in aa2_types:
		primary = 'aromatic'
		mode = 'π-stacking'
	elif AminoType.HYDROPHOBIC in aa1_types and AminoType.HYDROPHOBIC in aa2_types:
		primary = 'hydrophobic'
		mode = 'van der Waals clustering'
	elif AminoType.POLAR in all_types:
		if AminoType.HYDROPHOBIC in all_types:
			primary = 'amphipathic'
			mode = 'interface formation'
		else:
			primary = 'polar'
			mode = 'hydrogen bonding'
	elif AminoType.POSITIVE in all_types or AminoType.NEGATIVE in all_types:
		primary = 'charged'
		mode = 'electrostatic (single-sided)'
	else:
		primary = 'neutral'
		mode = 'backbone-dominated'

	# Assess compatibility from battle metrics
	turns = result.total_turns
	strain = result.strain_added

	if turns <= 3 and strain < 2:
		compatibility = 'excellent'
		compat_note = 'Quick equilibration, minimal strain'
	elif turns <= 6 and strain < 4:
		compatibility = 'good'
		compat_note = 'Reasonable accommodation'
	elif turns <= 12 and strain < 7:
		compatibility = 'moderate'
		compat_note = 'Some conformational negotiation required'
	else:
		compatibility = 'poor'
		compat_note = 'Significant conformational conflict'

	# Generate chemistry notes
	notes = []

	if result.is_draw:
		notes.append('Evenly matched—neither dominates conformation')
	elif result.winner:
		notes.append(f'{result.winner} dictates local backbone geometry')

	if AminoType.RIGID in all_types:
		notes.append('Proline present: restricted φ angle')
	if AminoType.FLEXIBLE in all_types:
		notes.append('Glycine present: high conformational entropy')

	total_energy = result.aa1_damage_dealt + result.aa2_damage_dealt
	if total_energy > 40:
		notes.append('High interaction energy: strong forces at play')
	elif total_energy < 15:
		notes.append('Low interaction energy: weak coupling')

	return {
		'primary_character': primary,
		'interaction_mode': mode,
		'compatibility': compatibility,
		'compatibility_note': compat_note,
		'notes': notes,
	}


def interpret_stability_score(score: float) -> Dict:
	"""Interpret cumulative stability score in chemistry terms."""

	if score > 50:
		assessment = 'Highly Favorable'
		delta_g = 'ΔG << 0'
		prediction = 'Strong folding propensity, likely stable structure'
	elif score > 20:
		assessment = 'Favorable'
		delta_g = 'ΔG < 0'
		prediction = 'Good folding propensity'
	elif score > 0:
		assessment = 'Marginally Favorable'
		delta_g = 'ΔG ≈ 0'
		prediction = 'May fold under optimal conditions'
	elif score > -30:
		assessment = 'Marginally Unfavorable'
		delta_g = 'ΔG > 0'
		prediction = 'Folding requires assistance (chaperones)'
	elif score > -60:
		assessment = 'Unfavorable'
		delta_g = 'ΔG >> 0'
		prediction = 'Aggregation-prone, unstable'
	else:
		assessment = 'Highly Unfavorable'
		delta_g = 'ΔG >>> 0'
		prediction = 'Intrinsically disordered or misfolded'

	return {
		'assessment': assessment,
		'delta_g_estimate': delta_g,
		'folding_prediction': prediction,
	}


def interpret_strain(total_strain: float, num_bonds: int) -> Dict:
	"""Interpret cumulative strain in chemistry terms."""

	if num_bonds == 0:
		return {'assessment': 'N/A', 'per_bond': 0}

	per_bond = total_strain / num_bonds

	if per_bond < 2:
		assessment = 'Minimal'
		meaning = 'Residues accommodate each other well'
	elif per_bond < 4:
		assessment = 'Low'
		meaning = 'Normal conformational adjustments'
	elif per_bond < 6:
		assessment = 'Moderate'
		meaning = 'Some steric clashes or competing preferences'
	elif per_bond < 10:
		assessment = 'High'
		meaning = 'Significant backbone distortion required'
	else:
		assessment = 'Severe'
		meaning = 'Major conformational conflicts throughout'

	return {
		'assessment': assessment,
		'per_bond_average': per_bond,
		'meaning': meaning,
		'total': total_strain,
	}


def get_dominant_interactions(battle_results: List[dict],
                              registry) -> List[Tuple[str, int]]:
	"""Analyze which residues dominate across the sequence."""

	wins = {}
	for br in battle_results:
		winner = br.get('winner')
		if winner:
			wins[winner] = wins.get(winner, 0) + 1

	# Sort by win count
	sorted_wins = sorted(wins.items(), key=lambda x: x[1], reverse=True)

	return sorted_wins


def explain_term(term: str) -> Optional[Dict]:
	"""Get explanation for a battle/chemistry term."""
	term_lower = term.lower().replace(' ', '_').replace('-', '_')
	return GLOSSARY.get(term_lower)


def get_all_terms() -> List[str]:
	"""List all explainable terms."""
	return list(GLOSSARY.keys())


# === BATTLE RESULT ENRICHMENT ===

def enrich_battle_result(result: BattleResult, aa1_types: List[AminoType],
                         aa2_types: List[AminoType]) -> Dict:
	"""
	Add chemistry-informed interpretations to a battle result.

	Returns enriched dict with both game and chemistry perspectives.
	"""

	bond_char = classify_bond_character(result, aa1_types, aa2_types)

	# Calculate derived metrics
	total_energy = result.aa1_damage_dealt + result.aa2_damage_dealt
	energy_balance = abs(result.aa1_damage_dealt - result.aa2_damage_dealt)

	# Equilibration assessment
	if result.total_turns <= 2:
		equilibration = 'instant'
		eq_meaning = 'Highly compatible, minimal adjustment needed'
	elif result.total_turns <= 5:
		equilibration = 'quick'
		eq_meaning = 'Compatible pair, efficient equilibration'
	elif result.total_turns <= 10:
		equilibration = 'moderate'
		eq_meaning = 'Required conformational negotiation'
	elif result.total_turns <= 15:
		equilibration = 'slow'
		eq_meaning = 'Contested conformational space'
	else:
		equilibration = 'prolonged'
		eq_meaning = 'Strongly competing preferences'

	return {
		# Game perspective
		'game': {
			'winner': result.winner or 'Draw',
			'loser': result.loser,
			'turns': result.total_turns,
			'damage_dealt': {
				result.aa1_code: result.aa1_damage_dealt,
				result.aa2_code: result.aa2_damage_dealt,
			},
		},
		# Chemistry perspective
		'chemistry': {
			'dominant_residue': result.winner or 'Neither (balanced)',
			'interaction_energy': total_energy,
			'energy_asymmetry': energy_balance,
			'conformational_strain': result.strain_added,
			'equilibration_speed': equilibration,
			'equilibration_meaning': eq_meaning,
			'bond_character': bond_char['primary_character'],
			'interaction_mode': bond_char['interaction_mode'],
			'compatibility': bond_char['compatibility'],
			'notes': bond_char['notes'],
		},
	}


# === FORMATTED OUTPUT HELPERS ===

def format_battle_chemistry_summary(enriched: Dict) -> str:
	"""Format enriched battle result as chemistry-focused summary."""

	chem = enriched['chemistry']
	game = enriched['game']

	lines = [
		f"Bond Analysis: {game['winner']} dominates",
		f"  Character: {chem['bond_character']} ({chem['interaction_mode']})",
		f"  Energy: {chem['interaction_energy']:.1f} | Strain: {chem['conformational_strain']:.1f}",
		f"  Equilibration: {chem['equilibration_speed']} ({game['turns']} cycles)",
		f"  Compatibility: {chem['compatibility']}",
	]

	if chem['notes']:
		lines.append(f"  Notes: {'; '.join(chem['notes'])}")

	return '\n'.join(lines)


def format_protein_chemistry_summary(stability: float, strain: float,
                                     num_bonds: int, battle_results: List[dict]) -> str:
	"""Format protein-level chemistry summary."""

	stab_interp = interpret_stability_score(stability)
	strain_interp = interpret_strain(strain, num_bonds)

	# Count interaction types
	char_counts = {}
	for br in battle_results:
		# This would need type info passed in; simplified here
		pass

	lines = [
		"═══ Protein Folding Analysis ═══",
		"",
		f"Thermodynamic Assessment: {stab_interp['assessment']}",
		f"  Estimated {stab_interp['delta_g_estimate']}",
		f"  {stab_interp['folding_prediction']}",
		"",
		f"Conformational Strain: {strain_interp['assessment']}",
		f"  Total: {strain_interp['total']:.1f} across {num_bonds} bonds",
		f"  Average: {strain_interp['per_bond_average']:.2f} per bond",
		f"  {strain_interp['meaning']}",
	]

	return '\n'.join(lines)
