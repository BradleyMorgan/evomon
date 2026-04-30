"""evomon.environments: predefined battle environments

different cellular/chemical contexts that affect battles.
"""

from .schema import Environment, AminoType, Modifier


# === ENVIRONMENT PRESETS ===

ENVIRONMENTS = {
	'cytoplasm': Environment(
		name='Cytoplasm',
		description='Standard cellular interior. Neutral conditions.',
		ph=7.2,
		temperature=310.0,  # 37°C
		ionic_strength=0.15,
		solvent='aqueous',
		global_modifiers=[],
		type_boosts={},
		type_nerfs={},
		flags={},
	),

	'membrane': Environment(
		name='Cell Membrane',
		description='Lipid bilayer interior. Hydrophobic paradise.',
		ph=7.0,
		temperature=310.0,
		ionic_strength=0.0,
		solvent='lipid',
		global_modifiers=[],
		type_boosts={
			AminoType.HYDROPHOBIC: 1.4,
			AminoType.AROMATIC: 1.3,
			AminoType.ALIPHATIC: 1.3,
		},
		type_nerfs={
			AminoType.POLAR: 0.7,
			AminoType.POSITIVE: 0.6,
			AminoType.NEGATIVE: 0.6,
		},
		flags={'no_water': True},
	),

	'acidic': Environment(
		name='Acidic Vesicle',
		description='Low pH environment (lysosome, stomach). Protons everywhere.',
		ph=4.5,
		temperature=310.0,
		ionic_strength=0.2,
		solvent='aqueous',
		global_modifiers=[
			Modifier(name='Acid Burn', stat='hp', value=-2, duration=-1),
		],
		type_boosts={
			AminoType.NEGATIVE: 0.5,  # protonated, loses charge
		},
		type_nerfs={
			AminoType.POSITIVE: 1.3,  # more positive in acid
		},
		flags={'histidine_charged': True},
	),

	'basic': Environment(
		name='Alkaline Environment',
		description='High pH conditions. Deprotonation zone.',
		ph=9.0,
		temperature=310.0,
		ionic_strength=0.15,
		solvent='aqueous',
		global_modifiers=[],
		type_boosts={
			AminoType.NEGATIVE: 1.3,  # fully charged
		},
		type_nerfs={
			AminoType.POSITIVE: 0.7,  # losing protons
		},
		flags={'cysteine_reactive': True},
	),

	'thermal': Environment(
		name='Thermal Stress',
		description='High temperature. Only the stable survive.',
		ph=7.0,
		temperature=350.0,  # 77°C - hot!
		ionic_strength=0.15,
		solvent='aqueous',
		global_modifiers=[
			Modifier(name='Heat Damage', stat='hp', value=-5, duration=-1),
		],
		type_boosts={
			AminoType.HYDROPHOBIC: 1.2,  # hydrophobic core stabilizes
			AminoType.RIGID: 1.3,        # proline stabilizes
		},
		type_nerfs={
			AminoType.FLEXIBLE: 0.7,     # too floppy
			AminoType.POLAR: 0.9,
		},
		flags={'denaturing': True, 'unfold_risk': 0.1},
	),

	'cold': Environment(
		name='Cryogenic',
		description='Near-freezing. Slow and stiff.',
		ph=7.0,
		temperature=277.0,  # 4°C
		ionic_strength=0.15,
		solvent='aqueous',
		global_modifiers=[
			Modifier(name='Cold Slow', stat='speed', value=-3, duration=-1),
		],
		type_boosts={
			AminoType.FLEXIBLE: 1.2,  # flexibility helps at low temp
		},
		type_nerfs={
			AminoType.RIGID: 0.8,
		},
		flags={'crystallization_risk': True},
	),

	'oxidizing': Environment(
		name='Oxidizing Conditions',
		description='Reactive oxygen species present. Disulfide heaven.',
		ph=7.0,
		temperature=310.0,
		ionic_strength=0.15,
		solvent='aqueous',
		global_modifiers=[],
		type_boosts={},
		type_nerfs={},
		flags={
			'disulfide_boost': True,
			'methionine_vulnerable': True,
			'cysteine_reactive': True,
		},
	),

	'reducing': Environment(
		name='Reducing Conditions',
		description='Glutathione-rich. Disulfide bonds break.',
		ph=7.0,
		temperature=310.0,
		ionic_strength=0.15,
		solvent='aqueous',
		global_modifiers=[],
		type_boosts={},
		type_nerfs={},
		flags={
			'disulfide_break': True,
			'cysteine_free': True,
		},
	),

	'metal_rich': Environment(
		name='Metal Binding Site',
		description='Zinc fingers, iron centers. Metal coordination.',
		ph=7.0,
		temperature=310.0,
		ionic_strength=0.2,
		solvent='aqueous',
		global_modifiers=[],
		type_boosts={
			AminoType.NEGATIVE: 1.3,  # carboxylates bind metals
		},
		type_nerfs={},
		flags={
			'metal_available': True,
			'his_cys_bonus': True,  # histidine and cysteine bind metals
		},
	),
}


def get_environment(name: str) -> Environment:
	"""get environment by name"""
	return ENVIRONMENTS.get(name.lower(), ENVIRONMENTS['cytoplasm'])


def list_environments() -> list:
	"""list all available environments"""
	return list(ENVIRONMENTS.keys())


def describe_environment(env: Environment) -> str:
	"""generate description of environment effects"""
	lines = [
		f"{env.name}",
		f"  {env.description}",
		f"  pH: {env.ph} | Temp: {env.temperature-273:.0f}°C | Solvent: {env.solvent}",
	]

	if env.type_boosts:
		boosts = ', '.join(f"{t.name}(+{int((m-1)*100)}%)"
		                   for t, m in env.type_boosts.items())
		lines.append(f"  Boosted: {boosts}")

	if env.type_nerfs:
		nerfs = ', '.join(f"{t.name}(-{int((1-m)*100)}%)"
		                  for t, m in env.type_nerfs.items())
		lines.append(f"  Weakened: {nerfs}")

	if env.global_modifiers:
		mods = ', '.join(f"{m.name}({m.stat}{m.value:+.0f})"
		                 for m in env.global_modifiers)
		lines.append(f"  Effects: {mods}")

	return '\n'.join(lines)
