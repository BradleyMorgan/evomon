#!/usr/bin/env python3
"""evomon.cli: interactive battle system

command-line interface for amino acid battles.
"""

import sys
import os
import time
import random
import atexit
from typing import Optional, List
from pathlib import Path

# readline for command history and tab completion
try:
	import readline
	HAS_READLINE = True
except ImportError:
	# Windows fallback
	try:
		import pyreadline3 as readline
		HAS_READLINE = True
	except ImportError:
		HAS_READLINE = False

# add parent to path for imports
sys.path.insert(0, str(__file__).rsplit('/', 2)[0])

from evomon.schema import AminoAcid, Environment, AminoType, BattleResult
from evomon.registry import get_registry, TYPE_CHART
from evomon.engine import BattleEngine, SequenceEvaluator
from evomon.environments import get_environment, list_environments, describe_environment, ENVIRONMENTS
from evomon import display
from evomon.display import C, hp_bar, energy_bar, battle_screen
from evomon import chemistry
from evomon import references
from evomon import structures
from evomon import finery


# example sequences
EXAMPLES = {
	'hba': ('Hemoglobin Alpha', 'MVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTKTYFPHFDLSH'),
	'gfp': ('Green Fluorescent Protein', 'MSKGEELFTGVVPILVELDGDVNGHKFSVSGEGEGDATYGKLTLKFICTTGKLPVPWPTL'),
	'ins': ('Insulin', 'MALWMRLLPLLALLALWGPDPAAAFVNQHLCGSHLVEALYLVCGERGFFYTPKT'),
	'thermo': ('Thermostable', 'MRVLVTGAAGQIAYSLLYSIGNGSVFGKDQPIILVLLDITPMMGVLDGVLM'),
	'collagen': ('Collagen Fragment', 'GPPGPPGPPGPPGPPGPPGPPGPPGPP'),
	'hydrophobic': ('Hydrophobic Stretch', 'AVILMFWAAVILMFWAAVIL'),
	'charged': ('Charged Peptide', 'KRKRKDEDEKRKRKDEDE'),
}


class EvomonCompleter:
	"""tab completion for evomon commands"""

	def __init__(self, cli: 'EvomonCLI'):
		self.cli = cli
		self.commands = [
			'cards', 'card', 'structure', 'types', 'moves', 'abilities',
			'battle', 'watch', 'log', 'random',
			'env', 'envs', 'setenv',
			'load', 'seq', 'examples', 'evaluate', 'watch-seq', 'summary',
			'set', 'verbose', 'animate', 'speed',
			'explain', 'glossary',
			'learn', 'stat', 'refs', 'rationale',
			'clear', 'help', 'quit', 'exit',
		]
		self.matches: List[str] = []

	def complete(self, text: str, state: int) -> Optional[str]:
		"""readline completion callback"""
		if state == 0:
			# first call for this text - compute matches
			line = readline.get_line_buffer()
			begin = readline.get_begidx()

			if begin == 0:
				# completing command name
				self.matches = [c for c in self.commands if c.startswith(text.lower())]
			else:
				# completing argument - context-sensitive
				parts = line[:begin].strip().split()
				if parts:
					cmd = parts[0].lower()
					self.matches = self._complete_argument(cmd, text)
				else:
					self.matches = []

		try:
			return self.matches[state]
		except IndexError:
			return None

	def _complete_argument(self, cmd: str, text: str) -> List[str]:
		"""complete arguments for specific commands"""
		text_upper = text.upper()
		text_lower = text.lower()

		if cmd in ('card', 'structure', 'battle', 'watch'):
			# amino acid codes
			codes = self.cli.registry.list_codes()
			return [c for c in codes if c.startswith(text_upper)]

		elif cmd == 'setenv':
			# environment names
			envs = list(ENVIRONMENTS.keys())
			return [e for e in envs if e.startswith(text_lower)]

		elif cmd == 'load':
			# example sequence names
			examples = list(EXAMPLES.keys())
			return [e for e in examples if e.startswith(text_lower)]

		elif cmd == 'explain':
			# glossary terms
			terms = list(chemistry.GLOSSARY.keys())
			return [t for t in terms if t.startswith(text_lower)]

		elif cmd == 'learn':
			# concept names or numbers
			concepts = list(references.CONCEPTS.keys())
			matches = [c for c in concepts if c.startswith(text_lower)]
			# also add numbers if text is numeric or empty
			if not text or text.isdigit():
				num_concepts = len(concepts)
				matches.extend([str(i) for i in range(1, num_concepts + 1) if str(i).startswith(text)])
			return matches

		elif cmd == 'stat':
			# stat names
			stats = ['hp', 'attack', 'defense', 'speed', 'charge']
			return [s for s in stats if s.startswith(text_lower)]

		elif cmd == 'rationale':
			# type names
			types = ['hydrophobic', 'polar', 'positive', 'negative', 'aromatic', 'tiny', 'rigid', 'flexible']
			return [t.upper() for t in types if t.startswith(text_lower)]

		elif cmd == 'set':
			# settings names
			settings = ['structure', 'animate', 'verbose', 'speed', 'detail']
			return [s for s in settings if s.startswith(text_lower)]

		return []


class EvomonCLI:
	"""interactive evomon shell"""

	# history file location
	HISTORY_FILE = Path.home() / '.evomon_history'
	HISTORY_LENGTH = 500

	def __init__(self):
		self.registry = get_registry()
		self.environment = get_environment('cytoplasm')
		self.engine = BattleEngine(self.environment)
		self.evaluator = SequenceEvaluator(self.environment)
		self.current_seq = ''
		self.current_name = ''
		self.last_battle: Optional[BattleResult] = None

		# display settings
		self.verbose = False
		self.animate = True
		self.structure_mode = 'enhanced'  # simple, enhanced, or color
		self.battle_detail = 'summary'    # summary, full, or minimal

		# setup readline if available
		self._setup_readline()
		self.delay = 0.3  # animation delay

	def _setup_readline(self):
		"""configure readline for history and tab completion"""
		if not HAS_READLINE:
			return

		# set up tab completion
		self.completer = EvomonCompleter(self)
		readline.set_completer(self.completer.complete)

		# use tab for completion
		if sys.platform == 'darwin':
			# macOS uses libedit which needs different binding
			readline.parse_and_bind('bind ^I rl_complete')
		else:
			readline.parse_and_bind('tab: complete')

		# set completion display
		readline.set_completer_delims(' \t\n')

		# load history from file
		try:
			if self.HISTORY_FILE.exists():
				readline.read_history_file(str(self.HISTORY_FILE))
		except (IOError, OSError):
			pass  # ignore history load errors

		# set history length
		readline.set_history_length(self.HISTORY_LENGTH)

		# save history on exit
		atexit.register(self._save_history)

	def _save_history(self):
		"""save command history to file"""
		if not HAS_READLINE:
			return
		try:
			readline.write_history_file(str(self.HISTORY_FILE))
		except (IOError, OSError):
			pass  # ignore history save errors

	def banner(self):
		print(f"""
{C.CYAN}{C.BOLD}╔══════════════════════════════════════════════════════════════╗
║  ███████╗██╗   ██╗ ██████╗ ███╗   ███╗ ██████╗ ███╗   ██╗    ║
║  ██╔════╝██║   ██║██╔═══██╗████╗ ████║██╔═══██╗████╗  ██║    ║
║  █████╗  ██║   ██║██║   ██║██╔████╔██║██║   ██║██╔██╗ ██║    ║
║  ██╔══╝  ╚██╗ ██╔╝██║   ██║██║╚██╔╝██║██║   ██║██║╚██╗██║    ║
║  ███████╗ ╚████╔╝ ╚██████╔╝██║ ╚═╝ ██║╚██████╔╝██║ ╚████║    ║
║  ╚══════╝  ╚═══╝   ╚═════╝ ╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═══╝    ║
║           Protein Folding Through Battle Simulation           ║
╚══════════════════════════════════════════════════════════════╝{C.END}

  {C.DIM}Analyze protein sequences through turn-based amino acid battles.
  Battle mechanics model pairwise molecular interactions.
  Type 'help' for commands, 'explain' for chemistry mappings.{C.END}
""")

	def prompt(self) -> str:
		env_indicator = f"{C.DIM}[{self.environment.name[:8]}]{C.END}"
		ctx = f"{C.MAGENTA}{self.current_name}{C.END}" if self.current_name else f"{C.DIM}no seq{C.END}"
		try:
			return input(f"\n{C.BOLD}evomon{C.END} {env_indicator} [{ctx}] > ").strip()
		except (EOFError, KeyboardInterrupt):
			return 'quit'

	def cmd_help(self, args: str = ''):
		print(f"""
{C.BOLD}COMMANDS{C.END}

  {C.CYAN}Cards & Info:{C.END}
    cards            list all amino acid cards
    card <code>      show detailed card (e.g., card W)
    structure <code> show molecular structure ASCII art
    types            show type effectiveness chart
    moves            list all available moves
    abilities        list all special abilities

  {C.CYAN}Battle:{C.END}
    battle <A> <B>   pairwise battle (e.g., battle W G)
    battle <seq>     sequence battles (e.g., battle MVLSPAD)
    watch <A> <B>    animated pairwise battle
    watch <seq>      animated sequence battles (TUI mode)
    log              show last battle's full log
    random [n]       random battle (default 2=pairwise, n=sequence)

  {C.CYAN}Environment:{C.END}
    env              show current environment
    envs             list all environments
    setenv <name>    change environment (e.g., setenv membrane)

  {C.CYAN}Sequences:{C.END}
    load <name>      load example sequence
    seq <sequence>   enter custom sequence
    examples         list example sequences
    evaluate         run bond tournament on sequence
    watch-seq        animated sequence evaluation
    summary          show evaluation summary

  {C.CYAN}Settings:{C.END}
    set              show all settings
    set structure <mode>   molecule display: simple, enhanced, color
    set animate <on|off>   toggle battle animations
    set verbose <on|off>   toggle verbose output
    set detail <mode>      battle output: minimal, summary, full
    set speed <ms>         animation speed (100-1000ms)

  {C.CYAN}Understanding:{C.END}
    explain          how battle concepts map to chemistry
    explain <term>   explain specific term (e.g., explain winner)
    glossary         list all explainable terms

  {C.CYAN}Education & Provenance:{C.END}
    learn            list biochemistry topics
    learn <topic>    deep dive into a concept (e.g., learn hydrophobicity)
    stat <name>      provenance for stat derivation (e.g., stat defense)
    refs             show academic references/citations
    rationale <T> <T> explain type effectiveness (e.g., rationale positive negative)

  {C.CYAN}Other:{C.END}
    clear            clear screen
    help             show this help
    quit             exit
""")

	def cmd_cards(self, args: str = ''):
		"""list all amino acid cards"""
		print(f"\n{C.BOLD}AMINO ACID CARDS{C.END}")
		print(f"{'─' * 80}")
		print(f"  {C.BOLD}{'Code':<5} {'Name':<14} {'HP':>5} {'ATK':>5} {'DEF':>5} {'SPD':>5} {'CHG':>5} {'Types':<24}{C.END}")
		print(f"  {'─'*4} {'─'*13} {'─'*5} {'─'*5} {'─'*5} {'─'*5} {'─'*5} {'─'*23}")

		for code in sorted(self.registry.list_codes()):
			aa = self.registry.get(code)

			# format types with icons
			type_parts = []
			for t in aa.types[:2]:
				icon_data = finery.TYPE_ICONS.get(t.name)
				if icon_data:
					emoji, color, fallback = icon_data
					type_parts.append(f"{color}{fallback}{finery.ansi.reset}{t.name[:4]}")
				else:
					type_parts.append(t.name[:4])
			types_str = ' '.join(type_parts)

			# color code by primary type
			type_colors = {
				AminoType.HYDROPHOBIC: C.YELLOW,
				AminoType.POLAR: C.CYAN,
				AminoType.POSITIVE: C.BLUE,
				AminoType.NEGATIVE: C.RED,
				AminoType.AROMATIC: C.MAGENTA,
				AminoType.SPECIAL: C.GREEN,
			}
			color = type_colors.get(aa.types[0], C.WHITE) if aa.types else C.WHITE

			print(f"  {color}{code:<5}{C.END} {aa.name:<14} "
			      f"{aa.base_stats.hp:>5.0f} {aa.base_stats.attack:>5.1f} "
			      f"{aa.base_stats.defense:>5.1f} {aa.base_stats.speed:>5.1f} "
			      f"{aa.base_stats.charge:>+5.1f} "
			      f"{types_str}")

	def cmd_card(self, args: str):
		"""show detailed card"""
		if not args:
			print(f"{C.YELLOW}usage: card <code>{C.END}")
			return

		code = args.strip().upper()
		aa = self.registry.get(code)

		if not aa:
			print(f"{C.RED}unknown amino acid: {code}{C.END}")
			return

		# type colors
		type_colors = {
			AminoType.HYDROPHOBIC: C.YELLOW,
			AminoType.POLAR: C.CYAN,
			AminoType.POSITIVE: C.BLUE,
			AminoType.NEGATIVE: C.RED,
			AminoType.AROMATIC: C.MAGENTA,
			AminoType.TINY: C.GREEN,
			AminoType.FLEXIBLE: C.GREEN,
			AminoType.RIGID: C.WHITE,
			AminoType.SPECIAL: C.MAGENTA,
			AminoType.ALIPHATIC: C.YELLOW,
		}

		types_colored = ' '.join(
			f"{type_colors.get(t, C.WHITE)}{t.name}{C.END}"
			for t in aa.types
		)

		print(f"""
{C.BOLD}╔════════════════════════════════════════════════════╗
║  {aa.code}   {aa.name:^44}  ║
╠════════════════════════════════════════════════════╣{C.END}
  {C.DIM}{aa.description}{C.END}

  {C.BOLD}Types:{C.END} {types_colored}
  {C.DIM}Side chain: {aa.side_chain}{C.END}

{C.BOLD}  STATS{C.END}
  ────────────────────────────────────────────────
    {finery.format_stat_icon('hp')} HP      {self._stat_bar(aa.base_stats.hp, 100)} {aa.base_stats.hp:>6.0f}
    {finery.format_stat_icon('attack')} ATK     {self._stat_bar(aa.base_stats.attack, 15)} {aa.base_stats.attack:>6.1f}
    {finery.format_stat_icon('defense')} DEF     {self._stat_bar(aa.base_stats.defense, 30)} {aa.base_stats.defense:>6.1f}
    {finery.format_stat_icon('speed')} SPD     {self._stat_bar(aa.base_stats.speed, 20)} {aa.base_stats.speed:>6.1f}
    {finery.format_stat_icon('charge')} CHG     {self._stat_bar(abs(aa.base_stats.charge), 15)} {aa.base_stats.charge:>+6.1f}
    {finery.format_stat_icon('energy')} Energy  {self._stat_bar(aa.base_stats.energy, 100)} {aa.base_stats.energy:>6.0f}
""")

		if aa.abilities:
			print(f"{C.BOLD}  ABILITIES{C.END}")
			for ability in aa.abilities:
				cost_str = f"({ability.energy_cost} EN)" if ability.energy_cost > 0 else "(Passive)"
				print(f"    {C.MAGENTA}★ {ability.name}{C.END} {C.DIM}{cost_str}{C.END}")
				print(f"      {C.DIM}{ability.description}{C.END}")

		if aa.moves:
			print(f"\n{C.BOLD}  MOVES{C.END}")
			for move in aa.moves:
				power_str = f"PWR:{move.power:<3.0f}" if move.power > 0 else "BUFF   "
				type_color = type_colors.get(move.move_type, C.WHITE)
				print(f"    {C.GREEN}• {move.name:<18}{C.END} {power_str}  "
				      f"{type_color}{move.move_type.name:<10}{C.END} "
				      f"{C.DIM}({move.energy_cost} EN){C.END}")

		print()

	def cmd_structure(self, args: str):
		"""show molecular structure ASCII art"""
		if not args:
			print(f"{C.YELLOW}usage: structure <code>{C.END}")
			print(f"{C.DIM}example: structure W{C.END}")
			print(f"\n{C.DIM}Options:{C.END}")
			print(f"  structure <code>           use current mode ({self.structure_mode})")
			print(f"  structure <code> simple    basic ASCII only")
			print(f"  structure <code> enhanced  unicode box drawing")
			print(f"  structure <code> color     colored with element highlighting")
			print(f"  structure <code> sidechain R-group only")
			print(f"  structure <code> compare   compare with another")
			print(f"\n{C.DIM}Current mode: {self.structure_mode} (change with 'set structure <mode>'){C.END}")
			return

		parts = args.upper().split()
		code = parts[0]
		# Use explicit mode if provided, otherwise use setting
		mode = parts[1].lower() if len(parts) > 1 else self.structure_mode

		struct_registry = structures.get_structure_registry()
		structure = struct_registry.get(code)

		if not structure:
			print(f"{C.RED}unknown amino acid: {code}{C.END}")
			return

		mol_data = structures.MOLECULAR_DATA.get(code, {})

		if mode == 'simple':
			# Simple ASCII
			print(f"\n{C.BOLD}{structure.name} ({code}){C.END}  {C.DIM}{mol_data.get('formula', '')}{C.END}")
			print(f"{'─' * 40}")
			rep = struct_registry.get_ascii(code, enhanced=False)
			if rep:
				print(rep)
			else:
				print(f"{C.DIM}No simple representation available{C.END}")

		elif mode == 'color' or mode == 'colored':
			# Colored ASCII with element highlighting
			print(structures.format_structure_card(code, enhanced=True, colored=True))

		elif mode == 'sidechain':
			# Side chain only
			print(f"\n{C.BOLD}Side Chain: {structure.name} ({code}){C.END}")
			print(f"{'─' * 40}")
			sidechain = structures.ASCII_SIMPLE_SIDECHAIN.get(code, "?")
			print(f"\n  R-group: {C.CYAN}{sidechain}{C.END}")

			# functional groups with icons
			groups = structures.FUNCTIONAL_GROUPS.get(code, [])
			if groups:
				print(f"\n  {C.BOLD}Functional Groups:{C.END}")
				for g in groups:
					info = structures.FUNCTIONAL_GROUP_INFO.get(g, {})
					icon_data = finery.FUNCTIONAL_GROUP_ICONS.get(g)
					if icon_data:
						formula, color = icon_data
						print(f"    {C.GREEN}•{C.END} {g}: {color}{formula}{finery.ansi.reset}")
					else:
						print(f"    {C.GREEN}• {g}{C.END}: {info.get('formula', '')}")
					print(f"      {C.DIM}{info.get('description', '')}{C.END}")
					if info.get('properties'):
						props = ', '.join(info['properties'])
						print(f"      {C.DIM}Properties: {props}{C.END}")

		elif mode == 'compare' and len(parts) > 2:
			# Compare multiple
			codes = [parts[0]] + parts[2:]
			print(structures.format_sidechain_comparison(codes))

		elif mode == 'enhanced' or mode == 'full':
			# Enhanced unicode structure
			print(structures.format_structure_card(code, enhanced=True, colored=False))

		else:
			# Unknown mode - show help
			print(f"{C.YELLOW}unknown mode: {mode}{C.END}")
			print(f"{C.DIM}modes: simple, enhanced, color, sidechain, compare{C.END}")

	def _stat_bar(self, value: float, max_val: float, width: int = 20) -> str:
		"""create a visual stat bar"""
		filled = int((value / max_val) * width) if max_val > 0 else 0
		filled = min(width, max(0, filled))
		bar = '█' * filled + '░' * (width - filled)

		if value / max_val > 0.7:
			return f"{C.GREEN}{bar}{C.END}"
		elif value / max_val > 0.4:
			return f"{C.YELLOW}{bar}{C.END}"
		else:
			return f"{C.RED}{bar}{C.END}"

	def cmd_types(self, args: str = ''):
		"""show type effectiveness chart"""
		print(f"\n{C.BOLD}TYPE EFFECTIVENESS{C.END}")
		print(f"{'─' * 55}")
		print(f"  {C.DIM}Attacker → Defender = Damage Multiplier{C.END}\n")

		for atk_type, matchups in TYPE_CHART.items():
			print(f"  {C.CYAN}{atk_type.name}{C.END}:")
			for def_type, mult in matchups.items():
				if mult > 1.0:
					color = C.GREEN
					symbol = '▲'
				else:
					color = C.RED
					symbol = '▼'
				print(f"    {symbol} vs {def_type.name:<12} {color}x{mult:.1f}{C.END}")
			print()

	def cmd_moves(self, args: str = ''):
		"""list all moves"""
		print(f"\n{C.BOLD}AVAILABLE MOVES{C.END}")
		print(f"{'─' * 70}")
		print(f"  {C.BOLD}{'Move':<20} {'Type':<12} {'Power':>6} {'Acc':>5} {'Energy':>8}{C.END}")
		print(f"  {'─'*19} {'─'*11} {'─'*6} {'─'*5} {'─'*8}")

		for move in self.registry.moves.values():
			acc_pct = int(move.accuracy * 100)
			print(f"  {C.GREEN}{move.name:<20}{C.END} {move.move_type.name:<12} "
			      f"{move.power:>6.0f} {acc_pct:>4}% {move.energy_cost:>8.0f}")
			if move.description:
				print(f"    {C.DIM}{move.description}{C.END}")

	def cmd_abilities(self, args: str = ''):
		"""list all abilities"""
		print(f"\n{C.BOLD}SPECIAL ABILITIES{C.END}")
		print(f"{'─' * 70}")

		for ability in self.registry.abilities.values():
			trigger = ability.trigger.name.replace('_', ' ').title()
			if ability.energy_cost > 0:
				cost = f"{ability.energy_cost} EN"
			else:
				cost = "Passive"

			print(f"  {C.MAGENTA}★ {ability.name}{C.END}")
			print(f"    {C.DIM}{ability.description}{C.END}")
			print(f"    Trigger: {trigger} | Cost: {cost}", end='')
			if ability.cooldown > 0:
				print(f" | Cooldown: {ability.cooldown} turns", end='')
			if ability.uses_per_battle > 0:
				print(f" | Uses: {ability.uses_per_battle}/battle", end='')
			print()
			print()

	def cmd_env(self, args: str = ''):
		"""show current environment"""
		print(f"\n{display.environment_display(self.environment)}")

		# show effects
		if self.environment.type_boosts:
			print(f"\n  {C.GREEN}Boosted types:{C.END}")
			for t, m in self.environment.type_boosts.items():
				print(f"    {t.name}: +{int((m-1)*100)}% damage")

		if self.environment.type_nerfs:
			print(f"\n  {C.RED}Weakened types:{C.END}")
			for t, m in self.environment.type_nerfs.items():
				print(f"    {t.name}: -{int((1-m)*100)}% damage")

		if self.environment.global_modifiers:
			print(f"\n  {C.YELLOW}Global effects:{C.END}")
			for m in self.environment.global_modifiers:
				print(f"    {m.name}: {m.stat} {m.value:+.0f}")

	def cmd_envs(self, args: str = ''):
		"""list all environments"""
		print(f"\n{C.BOLD}AVAILABLE ENVIRONMENTS{C.END}")
		print(f"{'─' * 55}")

		for name, env in ENVIRONMENTS.items():
			current = f" {C.GREEN}◄ current{C.END}" if env.name == self.environment.name else ""
			temp_c = env.temperature - 273
			print(f"  {C.CYAN}{name:<12}{C.END} {env.name:<20} pH:{env.ph:.1f} T:{temp_c:.0f}°C{current}")

	def cmd_setenv(self, args: str):
		"""set environment"""
		if not args:
			print(f"{C.YELLOW}usage: setenv <name>{C.END}")
			self.cmd_envs()
			return

		name = args.strip().lower()
		if name not in ENVIRONMENTS:
			print(f"{C.RED}unknown environment: {name}{C.END}")
			self.cmd_envs()
			return

		self.environment = get_environment(name)
		self.engine = BattleEngine(self.environment)
		self.evaluator = SequenceEvaluator(self.environment)

		print(f"{C.GREEN}✓{C.END} Environment set to {C.BOLD}{self.environment.name}{C.END}")
		self.cmd_env()

	def cmd_battle(self, args: str):
		"""run battle(s) - accepts pair (W G) or sequence (MVLSPAD)"""
		if not args:
			print(f"{C.YELLOW}usage: battle <A> <B>    pairwise battle{C.END}")
			print(f"{C.YELLOW}       battle <seq>      sequence battles{C.END}")
			print(f"{C.DIM}examples: battle W G  |  battle MVLSPAD{C.END}")
			return

		parts = args.upper().split()

		# Determine if this is a pair or a sequence
		if len(parts) == 2 and len(parts[0]) == 1 and len(parts[1]) == 1:
			# Pairwise battle: two single-character codes
			self._battle_pair(parts[0], parts[1])
		elif len(parts) == 1 and len(parts[0]) >= 2:
			# Sequence battle: single argument with multiple chars
			self._battle_sequence(parts[0])
		else:
			# Could be two multi-char args or other invalid input
			# Try to interpret as sequence if single valid amino acids
			combined = ''.join(parts)
			valid_seq = ''.join(c for c in combined if c in 'ARNDCQEGHILKMFPSTWYV')
			if len(valid_seq) >= 2:
				self._battle_sequence(valid_seq)
			else:
				print(f"{C.YELLOW}usage: battle <A> <B> or battle <sequence>{C.END}")

	def _color_code_sequence(self, seq: str, bond_strains: list) -> str:
		"""Color-code a sequence based on bond strain values"""
		if not bond_strains:
			return seq

		parts = []
		for i, aa in enumerate(seq):
			if i < len(bond_strains):
				strain = bond_strains[i]
				if strain >= 5:
					parts.append(f"{C.BOLD}{C.RED}{aa}{C.END}")
				elif strain >= 3:
					parts.append(f"{C.YELLOW}{aa}{C.END}")
				elif strain >= 2:
					parts.append(f"{C.DIM}{aa}{C.END}")
				else:
					parts.append(f"{C.GREEN}{aa}{C.END}")
			else:
				# last residue - use preceding bond color
				if i > 0 and i - 1 < len(bond_strains):
					strain = bond_strains[i - 1]
					if strain >= 5:
						parts.append(f"{C.BOLD}{C.RED}{aa}{C.END}")
					elif strain >= 3:
						parts.append(f"{C.YELLOW}{aa}{C.END}")
					elif strain >= 2:
						parts.append(f"{C.DIM}{aa}{C.END}")
					else:
						parts.append(f"{C.GREEN}{aa}{C.END}")
				else:
					parts.append(aa)

		return ''.join(parts)

	def _battle_pair(self, aa1_code: str, aa2_code: str):
		"""run a single pairwise battle"""
		if not self.registry.get(aa1_code):
			print(f"{C.RED}unknown amino acid: {aa1_code}{C.END}")
			return
		if not self.registry.get(aa2_code):
			print(f"{C.RED}unknown amino acid: {aa2_code}{C.END}")
			return

		aa1 = self.registry.get(aa1_code)
		aa2 = self.registry.get(aa2_code)

		print(f"\n{C.BOLD}Initiating battle: {aa1.name} vs {aa2.name}...{C.END}")
		print(f"{display.environment_display(self.environment)}")

		result = self.engine.battle(aa1_code, aa2_code)
		self.last_battle = result

		# show result based on detail setting
		self._show_battle_result(result, aa1, aa2)

	def _battle_sequence(self, seq: str):
		"""run sequential battles for a sequence"""
		# Validate sequence
		valid_seq = ''.join(c for c in seq.upper() if c in 'ARNDCQEGHILKMFPSTWYV')
		if len(valid_seq) < 2:
			print(f"{C.RED}sequence too short (need at least 2 amino acids){C.END}")
			return

		total_battles = len(valid_seq) - 1

		# Look up sequence identity
		seq_name, seq_accession = display.lookup_sequence(valid_seq)

		print(f"\n{C.BOLD}SEQUENCE BATTLE: {len(valid_seq)} residues, {total_battles} bonds{C.END}")
		if seq_accession:
			print(f"  {C.CYAN}{seq_name}{C.END}  │  {C.DIM}{seq_accession}{C.END}")
		elif seq_name != 'Unknown':
			print(f"  {C.DIM}{seq_name}{C.END}")
		print(f"{display.environment_display(self.environment)}")
		print(f"{'─' * 55}")

		# Header based on detail level
		if self.battle_detail == 'minimal':
			print(f"  {C.DIM}Pos  Bond    Winner  Strain{C.END}")
			print(f"  {'─'*3} {'─'*6} {'─'*7} {'─'*6}")
		elif self.battle_detail == 'summary':
			print(f"  {C.DIM}Pos  Bond    Winner  Turns  Strain   Compat{C.END}")
			print(f"  {'─'*3} {'─'*6} {'─'*7} {'─'*5} {'─'*8} {'─'*10}")

		# Track cumulative stats
		total_strain = 0.0
		total_stability = 0.0
		winners = {}
		bond_strains = []  # for color-coded sequence

		for i in range(total_battles):
			aa1_code = valid_seq[i]
			aa2_code = valid_seq[i + 1]

			aa1 = self.registry.get(aa1_code)
			aa2 = self.registry.get(aa2_code)

			result = self.engine.battle(aa1_code, aa2_code)
			self.last_battle = result

			# Accumulate stats
			total_strain += result.strain_added
			total_stability += result.stability_change
			bond_strains.append(result.strain_added)
			if result.winner:
				winners[result.winner] = winners.get(result.winner, 0) + 1

			# Display based on detail level
			pair = f"{aa1_code}-{aa2_code}"
			winner = result.winner or '='
			strain = result.strain_added

			if self.battle_detail == 'minimal':
				strain_color = C.GREEN if strain < 3 else (C.YELLOW if strain < 6 else C.RED)
				print(f"  {i+1:<4} {pair:<7} {winner:<8} {strain_color}{strain:<.1f}{C.END}")

			elif self.battle_detail == 'summary':
				strain_color = C.GREEN if strain < 3 else (C.YELLOW if strain < 6 else C.RED)
				turns = result.total_turns
				# Compatibility
				if turns <= 3 and strain < 2:
					compat = f"{C.GREEN}excellent{C.END}"
				elif turns <= 6 and strain < 4:
					compat = f"{C.CYAN}good{C.END}"
				elif turns <= 12 and strain < 7:
					compat = f"{C.YELLOW}moderate{C.END}"
				else:
					compat = f"{C.RED}poor{C.END}"
				print(f"  {i+1:<4} {pair:<7} {winner:<8} {turns:<6} {strain_color}{strain:<8.1f}{C.END} {compat}")

			else:  # full
				print(f"\n{C.BOLD}Bond {i+1}: {aa1.name} ─── {aa2.name}{C.END}")
				self._show_battle_result(result, aa1, aa2)

			if self.animate and self.battle_detail != 'full':
				time.sleep(self.delay * 0.3)

		# Summary
		print(f"\n{'═' * 55}")
		print(f"{C.BOLD}SEQUENCE SUMMARY{C.END}")

		# Color-coded sequence display
		seq_colored = self._color_code_sequence(valid_seq, bond_strains)
		print(f"  {seq_colored}")
		print(f"  {C.DIM}({C.GREEN}■{C.END}{C.DIM} low  ■ mild  {C.YELLOW}■{C.END}{C.DIM} mod  {C.BOLD}{C.RED}■{C.END}{C.DIM} high){C.END}")
		print()

		avg_strain = total_strain / total_battles if total_battles > 0 else 0

		# Strain assessment
		if avg_strain < 2:
			strain_assess = f"{C.GREEN}Minimal{C.END}"
		elif avg_strain < 4:
			strain_assess = f"{C.CYAN}Low{C.END}"
		elif avg_strain < 6:
			strain_assess = f"{C.YELLOW}Moderate{C.END}"
		else:
			strain_assess = f"{C.RED}High{C.END}"

		print(f"  Total strain: {total_strain:.1f} | Avg per bond: {avg_strain:.2f} ({strain_assess})")
		print(f"  Stability delta: {total_stability:+.1f}")

		if winners:
			top = sorted(winners.items(), key=lambda x: x[1], reverse=True)[:3]
			dom_str = ', '.join(f"{aa}({n})" for aa, n in top)
			print(f"  Dominant residues: {dom_str}")

	def cmd_watch(self, args: str):
		"""animated battle - supports pair (W G) or sequence (MVLSPAD)"""
		if not args:
			print(f"{C.YELLOW}usage: watch <A> <B>    animated pairwise battle{C.END}")
			print(f"{C.YELLOW}       watch <seq>      animated sequence battles (TUI){C.END}")
			print(f"{C.DIM}examples: watch W G  |  watch MVLSPAD{C.END}")
			return

		parts = args.upper().split()

		# Determine if this is a pair or a sequence
		if len(parts) == 2 and len(parts[0]) == 1 and len(parts[1]) == 1:
			# Pairwise battle
			self._watch_pair(parts[0], parts[1])
		elif len(parts) == 1 and len(parts[0]) >= 2:
			# Sequence battle
			self._watch_sequence(parts[0])
		else:
			# Try to interpret as sequence
			combined = ''.join(parts)
			valid_seq = ''.join(c for c in combined if c in 'ARNDCQEGHILKMFPSTWYV')
			if len(valid_seq) >= 2:
				self._watch_sequence(valid_seq)
			else:
				print(f"{C.YELLOW}usage: watch <A> <B> or watch <sequence>{C.END}")

	def _watch_pair(self, aa1_code: str, aa2_code: str):
		"""animated pairwise battle"""
		if not self.registry.get(aa1_code) or not self.registry.get(aa2_code):
			print(f"{C.RED}invalid amino acid codes{C.END}")
			return

		# get fresh copies for display
		aa1 = self.registry.get_fresh(aa1_code)
		aa2 = self.registry.get_fresh(aa2_code)

		# show initial state
		print(display.environment_display(self.environment))
		print(battle_screen(aa1, aa2, "Battle begins!", 0))

		if self.animate:
			time.sleep(self.delay * 2)

		# run battle with logging
		messages = []
		def log_handler(msg):
			messages.append(msg)

		self.engine.callbacks = [log_handler]
		result = self.engine.battle(aa1_code, aa2_code)
		self.last_battle = result

		# animate through the log
		turn = 0
		for msg in result.turn_log:
			if '─── Turn' in msg:
				turn += 1
				# refresh display
				aa1_display = self.registry.get_fresh(aa1_code)
				aa2_display = self.registry.get_fresh(aa2_code)
				# simulate HP changes
				if turn > 1:
					aa1_display.state.current_hp = max(0, aa1.base_stats.hp - (result.aa2_damage_dealt * (turn-1) / result.total_turns))
					aa2_display.state.current_hp = max(0, aa2.base_stats.hp - (result.aa1_damage_dealt * (turn-1) / result.total_turns))

				if self.animate:
					os.system('clear' if os.name != 'nt' else 'cls')
					print(battle_screen(aa1_display, aa2_display, '', turn))

			print(f"  {msg}")

			if self.animate and ('damage' in msg.lower() or 'activates' in msg.lower() or 'WINS' in msg):
				time.sleep(self.delay)

		# final result
		print()
		if result.is_draw:
			print(display.draw_screen(aa1, aa2, result.total_turns))
		else:
			winner = self.registry.get(result.winner)
			loser = self.registry.get(result.loser)
			print(display.victory_screen(winner, loser, result.total_turns, result.strain_added))

	def _watch_sequence(self, seq: str):
		"""animated TUI sequence battle"""
		# Validate sequence
		valid_seq = ''.join(c for c in seq.upper() if c in 'ARNDCQEGHILKMFPSTWYV')
		if len(valid_seq) < 2:
			print(f"{C.RED}sequence too short (need at least 2 amino acids){C.END}")
			return

		# Create TUI
		tui = display.SequenceBattleTUI(valid_seq, self.environment.name)

		# Initial screen
		display.clear_screen()
		aa1 = self.registry.get_fresh(valid_seq[0])
		aa2 = self.registry.get_fresh(valid_seq[1])
		tui.add_log("Sequence loaded")
		tui.add_log(f"{len(valid_seq)} residues")
		tui.add_log(f"{tui.total_bonds} bonds to evaluate")
		tui.add_log("")
		tui.add_log("Starting evaluation...")
		print(tui.render(aa1, aa2, turn=0, message="Preparing sequence evaluation..."))

		if self.animate:
			time.sleep(self.delay * 2)

		# Run through each bond
		for i in range(tui.total_bonds):
			tui.current_bond = i
			aa1_code = valid_seq[i]
			aa2_code = valid_seq[i + 1]

			aa1 = self.registry.get_fresh(aa1_code)
			aa2 = self.registry.get_fresh(aa2_code)

			# Log bond start
			tui.add_log("")
			tui.add_log(f"─── Bond {i+1} ───")
			tui.add_log(f"{aa1.name} vs {aa2.name}")

			# Show initial state
			if self.animate:
				display.clear_screen()
				print(tui.render(aa1, aa2, turn=0, message=f"Bond {i+1}: {aa1.name} vs {aa2.name}"))
				time.sleep(self.delay * 0.5)

			# Run battle
			result = self.engine.battle(aa1_code, aa2_code)
			self.last_battle = result

			# Record bond result (tracks strain for color-coded display)
			tui.record_bond(result.strain_added, result.winner)
			tui.total_stability += result.stability_change

			# Animate through key turns
			aa1_display = self.registry.get_fresh(aa1_code)
			aa2_display = self.registry.get_fresh(aa2_code)

			for turn_num, msg in enumerate(result.turn_log):
				# Update HP simulation
				if result.total_turns > 0:
					progress = min(1.0, (turn_num + 1) / len(result.turn_log))
					aa1_display.state.current_hp = max(0, aa1.base_stats.hp - (result.aa2_damage_dealt * progress))
					aa2_display.state.current_hp = max(0, aa2.base_stats.hp - (result.aa1_damage_dealt * progress))

				# Add to log (abbreviated)
				if 'Turn' in msg or 'damage' in msg.lower() or 'WINS' in msg or 'activates' in msg.lower():
					# truncate message for log panel
					log_msg = msg.strip()[:24]
					tui.add_log(log_msg)

					if self.animate:
						display.clear_screen()
						print(tui.render(aa1_display, aa2_display, turn=turn_num + 1, message=msg.strip()))
						time.sleep(self.delay * 0.3)

			# Log result
			if result.is_draw:
				tui.add_log(f"  → Draw")
			else:
				tui.add_log(f"  → {result.winner} dominates")
			tui.add_log(f"  Strain: {result.strain_added:.1f}")

			# Show final state for this bond
			if self.animate:
				display.clear_screen()
				final_msg = f"Bond {i+1} complete: {result.winner or 'Draw'} | Strain: {result.strain_added:.1f}"
				print(tui.render(aa1_display, aa2_display, turn=result.total_turns, message=final_msg))
				time.sleep(self.delay * 0.8)

		# Final summary
		display.clear_screen()
		print(tui.render_summary())

	def cmd_random(self, args: str = ''):
		"""random battle - optionally specify length (2-n)"""
		codes = self.registry.list_codes()

		# parse length argument (default 2 for pairwise)
		length = 2
		if args.strip():
			try:
				length = int(args.strip())
				if length < 2:
					print(f"{C.RED}Length must be at least 2{C.END}")
					return
				if length > 100:
					print(f"{C.YELLOW}Capping sequence length at 100{C.END}")
					length = 100
			except ValueError:
				print(f"{C.RED}Invalid length: {args.strip()}{C.END}")
				print(f"{C.DIM}Usage: random [length]  (e.g., random 5){C.END}")
				return

		# generate random sequence
		seq = ''.join(random.choices(codes, k=length))

		if length == 2:
			# ensure different amino acids for pairwise
			while seq[0] == seq[1]:
				seq = ''.join(random.choices(codes, k=2))
			self.cmd_battle(f"{seq[0]} {seq[1]}")
		else:
			print(f"{C.DIM}Generated sequence: {seq}{C.END}\n")
			self.cmd_battle(seq)

	def _show_battle_result(self, result: BattleResult, aa1: AminoAcid, aa2: AminoAcid):
		"""display battle result with chemistry interpretation"""
		# Get enriched chemistry data
		enriched = chemistry.enrich_battle_result(result, aa1.types, aa2.types)
		chem = enriched['chemistry']

		print(f"\n{C.BOLD}{'═' * 55}{C.END}")
		print(f"{C.BOLD}BOND BATTLE RESULT{C.END}  {C.DIM}(pairwise interaction resolution){C.END}")
		print(f"{'═' * 55}")

		print(f"\n  {C.CYAN}{aa1.name}{C.END} ─── {C.MAGENTA}{aa2.name}{C.END}")
		print(f"  {C.DIM}Environment: {self.environment.name} | Equilibration: {result.total_turns} cycles{C.END}")

		# outcome with chemistry framing
		print(f"\n  {C.BOLD}Conformational Outcome:{C.END}")
		if result.is_draw:
			print(f"    {C.YELLOW}BALANCED{C.END} — neither residue dominates")
			print(f"    {C.DIM}Equal conformational influence on backbone geometry{C.END}")
		else:
			winner = self.registry.get(result.winner)
			loser = self.registry.get(result.loser)
			print(f"    {C.GREEN}{winner.name}{C.END} dominates → {C.DIM}{loser.name} accommodates{C.END}")
			print(f"    {C.DIM}{winner.code} dictates local φ/ψ angles{C.END}")

		# interaction analysis
		print(f"\n  {C.BOLD}Interaction Analysis:{C.END}")
		total_energy = result.aa1_damage_dealt + result.aa2_damage_dealt
		print(f"    Character:    {C.CYAN}{chem['bond_character']}{C.END} ({chem['interaction_mode']})")
		print(f"    Energy:       {total_energy:>5.1f}  {C.DIM}(interaction magnitude){C.END}")
		print(f"    Equilibration: {chem['equilibration_speed']:<8} {C.DIM}({chem['equilibration_meaning']}){C.END}")

		# compatibility assessment
		compat = chem['compatibility']
		if compat == 'excellent':
			compat_color = C.GREEN
		elif compat == 'good':
			compat_color = C.CYAN
		elif compat == 'moderate':
			compat_color = C.YELLOW
		else:
			compat_color = C.RED
		print(f"    Compatibility: {compat_color}{compat}{C.END}")

		# strain/stability with chemistry framing
		print(f"\n  {C.BOLD}Bond Quality:{C.END}")
		strain = result.strain_added
		if strain < 2:
			quality = f"{C.GREEN}Favorable{C.END}"
			quality_note = "minimal conformational strain"
		elif strain < 5:
			quality = f"{C.CYAN}Acceptable{C.END}"
			quality_note = "normal backbone adjustment"
		elif strain < 10:
			quality = f"{C.YELLOW}Strained{C.END}"
			quality_note = "competing conformational preferences"
		else:
			quality = f"{C.RED}Unfavorable{C.END}"
			quality_note = "significant steric/electronic conflict"
		print(f"    {quality} — {quality_note}")
		print(f"    {C.DIM}Strain: {strain:.1f} | ΔStability: {result.stability_change:+.1f}{C.END}")

		# chemistry notes
		if chem['notes']:
			print(f"\n  {C.DIM}Notes: {'; '.join(chem['notes'])}{C.END}")

		print(f"\n{C.DIM}Use 'log' for turn-by-turn detail | 'explain' for terminology{C.END}")

	def cmd_log(self, args: str = ''):
		"""show last battle log"""
		if not self.last_battle:
			print(f"{C.YELLOW}no battle yet. use 'battle <A> <B>' first{C.END}")
			return

		print(f"\n{C.BOLD}BATTLE LOG{C.END}")
		print(f"{'─' * 50}")
		for line in self.last_battle.turn_log:
			print(f"  {line}")

	def cmd_verbose(self, args: str = ''):
		self.verbose = not self.verbose
		state = f"{C.GREEN}ON{C.END}" if self.verbose else f"{C.RED}OFF{C.END}"
		print(f"Verbose mode: {state}")

	def cmd_animate(self, args: str = ''):
		self.animate = not self.animate
		state = f"{C.GREEN}ON{C.END}" if self.animate else f"{C.RED}OFF{C.END}"
		print(f"Animation: {state}")

	def cmd_speed(self, args: str):
		try:
			ms = int(args)
			self.delay = max(0.1, min(1.0, ms / 1000))
			print(f"Animation speed: {int(self.delay * 1000)}ms")
		except ValueError:
			print(f"{C.YELLOW}usage: speed <ms> (100-1000){C.END}")

	def cmd_set(self, args: str = ''):
		"""configure display and behavior settings"""
		if not args:
			# show all current settings
			print(f"\n{C.BOLD}CURRENT SETTINGS{C.END}")
			print(f"{'─' * 40}")
			print(f"  {C.CYAN}structure{C.END}  {self.structure_mode:<12} {C.DIM}(simple, enhanced, color){C.END}")
			print(f"  {C.CYAN}animate{C.END}    {'on' if self.animate else 'off':<12} {C.DIM}(on, off){C.END}")
			print(f"  {C.CYAN}verbose{C.END}    {'on' if self.verbose else 'off':<12} {C.DIM}(on, off){C.END}")
			print(f"  {C.CYAN}detail{C.END}     {self.battle_detail:<12} {C.DIM}(minimal, summary, full){C.END}")
			print(f"  {C.CYAN}speed{C.END}      {int(self.delay * 1000)}ms{'':<9} {C.DIM}(100-1000){C.END}")
			print(f"\n{C.DIM}Usage: set <setting> <value>{C.END}")
			return

		parts = args.lower().split()
		if len(parts) < 2:
			print(f"{C.YELLOW}usage: set <setting> <value>{C.END}")
			return

		setting, value = parts[0], parts[1]

		if setting == 'structure':
			if value in ('simple', 'enhanced', 'color', 'colored'):
				self.structure_mode = 'color' if value == 'colored' else value
				print(f"{C.GREEN}✓{C.END} structure mode: {C.BOLD}{self.structure_mode}{C.END}")
			else:
				print(f"{C.YELLOW}structure modes: simple, enhanced, color{C.END}")

		elif setting == 'animate':
			self.animate = value in ('on', 'true', '1', 'yes')
			state = f"{C.GREEN}ON{C.END}" if self.animate else f"{C.RED}OFF{C.END}"
			print(f"{C.GREEN}✓{C.END} animation: {state}")

		elif setting == 'verbose':
			self.verbose = value in ('on', 'true', '1', 'yes')
			state = f"{C.GREEN}ON{C.END}" if self.verbose else f"{C.RED}OFF{C.END}"
			print(f"{C.GREEN}✓{C.END} verbose: {state}")

		elif setting == 'detail':
			if value in ('minimal', 'summary', 'full'):
				self.battle_detail = value
				print(f"{C.GREEN}✓{C.END} battle detail: {C.BOLD}{self.battle_detail}{C.END}")
			else:
				print(f"{C.YELLOW}detail modes: minimal, summary, full{C.END}")

		elif setting == 'speed':
			try:
				ms = int(value)
				self.delay = max(0.1, min(1.0, ms / 1000))
				print(f"{C.GREEN}✓{C.END} animation speed: {int(self.delay * 1000)}ms")
			except ValueError:
				print(f"{C.YELLOW}speed must be a number (100-1000){C.END}")

		else:
			print(f"{C.YELLOW}unknown setting: {setting}{C.END}")
			print(f"{C.DIM}settings: structure, animate, verbose, detail, speed{C.END}")

	def cmd_examples(self, args: str = ''):
		print(f"\n{C.BOLD}EXAMPLE SEQUENCES{C.END}\n")
		for key, (name, seq) in EXAMPLES.items():
			print(f"  {C.CYAN}{key:12}{C.END} {name}")
			print(f"               {C.DIM}{seq[:40]}...{C.END} ({len(seq)} aa)")

	def cmd_load(self, args: str):
		key = args.lower().strip()
		if key not in EXAMPLES:
			print(f"{C.RED}unknown example: {key}{C.END}")
			self.cmd_examples()
			return

		name, seq = EXAMPLES[key]
		self.current_name = key
		self.current_seq = seq
		print(f"{C.GREEN}✓{C.END} loaded {C.BOLD}{name}{C.END} ({len(seq)} aa)")

	def cmd_seq(self, args: str):
		seq = ''.join(c.upper() for c in args if c.upper() in 'ARNDCQEGHILKMFPSTWYV')
		if len(seq) < 2:
			print(f"{C.RED}sequence too short{C.END}")
			return

		self.current_name = 'custom'
		self.current_seq = seq
		print(f"{C.GREEN}✓{C.END} loaded custom sequence ({len(seq)} aa)")

	def cmd_evaluate(self, args: str = ''):
		if not self.current_seq:
			print(f"{C.YELLOW}no sequence loaded. use 'load' or 'seq' first{C.END}")
			return

		total_battles = len(self.current_seq) - 1

		print(f"\n{C.BOLD}EVALUATING: {self.current_name}{C.END}")
		print(f"{display.environment_display(self.environment)}")
		print(f"{'─' * 50}")
		print(f"Running {total_battles} bond battles...\n")

		result = self.evaluator.evaluate(self.current_seq, verbose=False)

		if not result.get('success'):
			print(f"{C.RED}error: {result.get('error')}{C.END}")
			return

		# show battles with chemistry context
		print(f"{C.BOLD}PAIRWISE BOND ANALYSIS{C.END}  {C.DIM}(interaction resolution per bond){C.END}")
		print(f"{'─' * 65}")
		print(f"  {C.DIM}Pos  Bond    Dominant  Cycles  Strain   Compatibility{C.END}")
		print(f"  {'─'*3} {'─'*6} {'─'*8} {'─'*6} {'─'*7} {'─'*15}")

		for br in result['protein_state'].battle_results[:20]:
			winner = br['winner'] or '='  # = means balanced
			strain = br['strain']
			turns = br['turns']

			# Strain coloring
			strain_color = C.GREEN if strain < 3 else (C.YELLOW if strain < 6 else C.RED)

			# Compatibility assessment
			if turns <= 3 and strain < 2:
				compat = f"{C.GREEN}excellent{C.END}"
			elif turns <= 6 and strain < 4:
				compat = f"{C.CYAN}good{C.END}"
			elif turns <= 12 and strain < 7:
				compat = f"{C.YELLOW}moderate{C.END}"
			else:
				compat = f"{C.RED}poor{C.END}"

			print(f"  {br['position']:<4} {br['pair']:<7} {winner:<9} {turns:<7} {strain_color}{strain:<8.1f}{C.END}{compat}")

		remaining = len(result['results']) - 20
		if remaining > 0:
			print(f"  {C.DIM}... and {remaining} more bonds{C.END}")

		print(f"\n  {C.DIM}Dominant = residue dictating local conformation{C.END}")
		print(f"  {C.DIM}Cycles = equilibration iterations (fewer = more compatible){C.END}")

		self.cmd_summary('')

	def cmd_summary(self, args: str = ''):
		state = self.evaluator.protein_state

		if not state.chain:
			print(f"{C.YELLOW}no evaluation yet{C.END}")
			return

		# Get chemistry interpretations
		stab_interp = chemistry.interpret_stability_score(state.stability_score)
		strain_interp = chemistry.interpret_strain(state.total_strain, state.battles_fought)

		print(f"\n{C.BOLD}{'═' * 60}{C.END}")
		print(f"{C.BOLD}PROTEIN FOLDING ANALYSIS{C.END}  {C.DIM}(sequence stability assessment){C.END}")
		print(f"{'═' * 60}")

		print(f"\n  {C.BOLD}Sequence:{C.END} {len(state.chain)} residues | {state.battles_fought} pairwise bonds")

		# Thermodynamic assessment
		print(f"\n  {C.BOLD}Thermodynamic Assessment:{C.END}")
		stability = state.stability_score

		# Color based on assessment
		if 'Favorable' in stab_interp['assessment'] and 'Un' not in stab_interp['assessment']:
			stab_color = C.GREEN
		elif 'Marginally' in stab_interp['assessment']:
			stab_color = C.YELLOW
		else:
			stab_color = C.RED

		print(f"    {stab_color}{stab_interp['assessment']}{C.END}")
		print(f"    {C.DIM}Estimated {stab_interp['delta_g_estimate']}{C.END}")
		print(f"    {C.DIM}{stab_interp['folding_prediction']}{C.END}")
		print(f"    Raw score: {stability:.1f}")

		# Conformational strain
		print(f"\n  {C.BOLD}Conformational Strain:{C.END}")
		if strain_interp['assessment'] in ['Minimal', 'Low']:
			strain_color = C.GREEN
		elif strain_interp['assessment'] == 'Moderate':
			strain_color = C.YELLOW
		else:
			strain_color = C.RED

		print(f"    {strain_color}{strain_interp['assessment']}{C.END} — {strain_interp['meaning']}")
		print(f"    {C.DIM}Total: {strain_interp['total']:.1f} | Per-bond avg: {strain_interp['per_bond_average']:.2f}{C.END}")

		# Interaction energy statistics
		if state.bond_scores:
			mean_score = sum(state.bond_scores) / len(state.bond_scores)
			max_score = max(state.bond_scores)
			min_score = min(state.bond_scores)
			print(f"\n  {C.BOLD}Interaction Energy:{C.END}")
			print(f"    Mean: {mean_score:.1f} | Range: [{min_score:.1f}, {max_score:.1f}]")
			print(f"    {C.DIM}(total force magnitude exchanged per bond){C.END}")

		# Dominant residues (conformational influencers)
		winners = {}
		for br in state.battle_results:
			w = br['winner']
			if w:
				winners[w] = winners.get(w, 0) + 1

		if winners:
			top_winners = sorted(winners.items(), key=lambda x: x[1], reverse=True)[:5]
			print(f"\n  {C.BOLD}Dominant Residues:{C.END}  {C.DIM}(conformational influencers){C.END}")
			for aa, wins in top_winners:
				aa_obj = self.registry.get(aa)
				name = aa_obj.name
				types_str = '/'.join(t.name[:4] for t in aa_obj.types[:2])
				print(f"    {C.CYAN}{aa}{C.END} ({name}): {wins} bonds dominated  {C.DIM}[{types_str}]{C.END}")

		# Quick interpretation guide
		print(f"\n  {C.DIM}{'─' * 56}{C.END}")
		print(f"  {C.DIM}Dominant = dictates local backbone geometry{C.END}")
		print(f"  {C.DIM}Strain = conformational conflict between neighbors{C.END}")
		print(f"  {C.DIM}Use 'explain' command for full terminology guide{C.END}")

	def cmd_explain(self, args: str = ''):
		"""explain battle→chemistry concept mapping"""
		if not args:
			# show overview
			print(f"""
{C.BOLD}BATTLE → CHEMISTRY TRANSLATION{C.END}
{'═' * 55}

  Evomon simulates {C.CYAN}protein folding{C.END} through {C.MAGENTA}turn-based battles{C.END}.
  Each "battle" represents pairwise amino acid interactions
  as the protein chain finds its equilibrium conformation.

{C.BOLD}KEY CONCEPT MAPPINGS:{C.END}

  {C.MAGENTA}Battle{C.END} → {C.CYAN}Pairwise interaction resolution{C.END}
    Two adjacent residues "negotiate" their conformational
    preferences through competing molecular forces.

  {C.MAGENTA}Winner{C.END} → {C.CYAN}Dominant residue{C.END}
    The residue whose properties dictate local backbone
    geometry. Large/rigid residues tend to dominate.

  {C.MAGENTA}Damage{C.END} → {C.CYAN}Interaction energy magnitude{C.END}
    Force of molecular interactions exchanged. High damage
    means strong forces at play (favorable or unfavorable).

  {C.MAGENTA}Strain{C.END} → {C.CYAN}Conformational strain energy{C.END}
    Accumulated stress from competing preferences.
    Low strain = compatible. High strain = conflict.

  {C.MAGENTA}Turns{C.END} → {C.CYAN}Equilibration cycles{C.END}
    Iterations to reach conformational equilibrium.
    Quick = compatible pair. Long = contested space.

{C.DIM}Use 'explain <term>' for detailed explanations.
Use 'glossary' to see all terms.{C.END}
""")
		else:
			# explain specific term
			term = args.strip().lower()
			entry = chemistry.explain_term(term)

			if not entry:
				# try partial match
				all_terms = chemistry.get_all_terms()
				matches = [t for t in all_terms if term in t]
				if matches:
					print(f"{C.YELLOW}Did you mean: {', '.join(matches)}?{C.END}")
				else:
					print(f"{C.RED}Unknown term: {term}{C.END}")
					print(f"{C.DIM}Use 'glossary' to see all terms.{C.END}")
				return

			print(f"""
{C.BOLD}{entry['term']}{C.END}
{'─' * 55}

{C.CYAN}Chemistry Equivalent:{C.END} {entry['chemistry']}

{C.DIM}{entry['explanation']}{C.END}
""")

	def cmd_glossary(self, args: str = ''):
		"""list all battle→chemistry terms"""
		print(f"\n{C.BOLD}EVOMON GLOSSARY{C.END}")
		print(f"{'─' * 55}")
		print(f"{C.DIM}Battle terms and their chemistry equivalents{C.END}\n")

		for term, entry in chemistry.GLOSSARY.items():
			display_term = term.replace('_', ' ').title()
			print(f"  {C.MAGENTA}{display_term:<20}{C.END} → {C.CYAN}{entry['chemistry']}{C.END}")

		print(f"\n{C.DIM}Use 'explain <term>' for detailed explanation.{C.END}")

	# topic index for numeric selection
	_topic_index: List[str] = []

	def cmd_learn(self, args: str = ''):
		"""explore biochemistry concepts"""
		if not args:
			# list all topics by category with numeric indices
			print(f"\n{C.BOLD}BIOCHEMISTRY TOPICS{C.END}")
			print(f"{'═' * 65}")
			print(f"{C.DIM}In-depth explanations of protein chemistry concepts{C.END}\n")

			# build ordered list and categories
			categories = {}
			self._topic_index = []  # reset index

			for name, concept in references.CONCEPTS.items():
				cat = concept.category
				if cat not in categories:
					categories[cat] = []
				self._topic_index.append(name)
				idx = len(self._topic_index)
				categories[cat].append((idx, name, concept.brief[:45] + '...'))

			for cat, topics in categories.items():
				print(f"  {C.CYAN}{cat}:{C.END}")
				for idx, name, brief in topics:
					display_name = name.replace('_', ' ').title()
					print(f"    {C.YELLOW}{idx:>2}{C.END}. {C.GREEN}{display_name:<22}{C.END} {C.DIM}{brief}{C.END}")
				print()

			print(f"{C.DIM}Use 'learn <#>' or 'learn <name>' (e.g., learn 1, learn hydrophobicity){C.END}")
		else:
			# show specific concept - by number or name
			arg = args.strip()

			# check if it's a number
			if arg.isdigit():
				idx = int(arg)
				if not self._topic_index:
					# rebuild index if needed
					self._topic_index = list(references.CONCEPTS.keys())
				if 1 <= idx <= len(self._topic_index):
					topic = self._topic_index[idx - 1]
				else:
					print(f"{C.RED}Invalid topic number: {idx}{C.END}")
					print(f"{C.DIM}Use 'learn' to see available topics (1-{len(self._topic_index)}){C.END}")
					return
			else:
				topic = arg.lower().replace(' ', '_').replace('-', '_')

			concept = references.get_concept(topic)

			if not concept:
				# try partial match
				all_topics = list(references.CONCEPTS.keys())
				matches = [t for t in all_topics if topic in t]
				if matches:
					print(f"{C.YELLOW}Did you mean: {', '.join(matches)}?{C.END}")
				else:
					print(f"{C.RED}Unknown topic: {topic}{C.END}")
					print(f"{C.DIM}Use 'learn' to see all topics.{C.END}")
				return

			print(f"\n{C.BOLD}{'═' * 60}{C.END}")
			print(f"{C.BOLD}{concept.name}{C.END}  {C.DIM}[{concept.category}]{C.END}")
			print(f"{'═' * 60}")

			print(f"\n{C.CYAN}Summary:{C.END}")
			print(f"  {concept.brief}")

			print(f"\n{C.CYAN}Full Explanation:{C.END}")
			# word wrap the detailed text
			words = concept.detailed.split()
			line = "  "
			for word in words:
				if len(line) + len(word) + 1 > 70:
					print(line)
					line = "  " + word
				else:
					line += " " + word if line != "  " else word
			if line.strip():
				print(line)

			# Style EVOMON with bold+italic
			evomon_styled = f"{C.BOLD}{C.ITALIC}EVOMON{C.END}"
			evomon_text = concept.evomon_mapping.replace('EVOMON', evomon_styled)

			print(f"\n{C.CYAN}{evomon_styled} Connection:{C.END}")
			words = evomon_text.split()
			line = "  "
			for word in words:
				if len(line) + len(word) + 1 > 70:
					print(line)
					line = "  " + word
				else:
					line += " " + word if line != "  " else word
			if line.strip():
				print(line)

			if concept.see_also:
				related = ', '.join(concept.see_also)
				print(f"\n{C.DIM}See also: {related}{C.END}")

			if concept.citations:
				cites = ', '.join(concept.citations)
				print(f"{C.DIM}References: {cites}{C.END}")

			# Display URIs for authoritative sources
			if hasattr(concept, 'uris') and concept.uris:
				print(f"\n{C.CYAN}Authoritative Sources:{C.END}")
				for uri in concept.uris:
					print(f"  {C.BLUE}{uri}{C.END}")

	def cmd_stat(self, args: str = ''):
		"""show provenance for stat derivation"""
		if not args:
			print(f"\n{C.BOLD}STAT PROVENANCE{C.END}")
			print(f"{'─' * 55}")
			print(f"{C.DIM}How each stat is derived from AAindex properties{C.END}\n")

			for stat, prop in references.AAINDEX_MAPPINGS.items():
				print(f"  {C.GREEN}{stat.upper():<8}{C.END} ← {C.CYAN}{prop.name}{C.END}")
				print(f"           {C.DIM}AAindex: {prop.index_id}{C.END}")
			print(f"\n{C.DIM}Use 'stat <name>' for full details (e.g., stat defense){C.END}")
		else:
			stat = args.strip().lower()
			info = references.format_provenance_for_stat(stat)
			print(f"\n{info}")

	def cmd_refs(self, args: str = ''):
		"""show academic references"""
		print(f"\n{C.BOLD}ACADEMIC REFERENCES{C.END}")
		print(f"{'═' * 70}")
		print(f"{C.DIM}Sources for physiochemical data and biochemistry concepts{C.END}\n")

		for key, cite in references.CITATIONS.items():
			print(f"  {C.CYAN}[{key}]{C.END}")
			# wrap the citation
			text = cite.format_apa()
			words = text.split()
			line = "    "
			for word in words:
				if len(line) + len(word) + 1 > 68:
					print(line)
					line = "    " + word
				else:
					line += " " + word if line != "    " else word
			if line.strip():
				print(line)
			print()

	def cmd_rationale(self, args: str = ''):
		"""explain type effectiveness rationale"""
		parts = args.upper().split()
		if len(parts) != 2:
			print(f"{C.YELLOW}usage: rationale <TYPE1> <TYPE2>{C.END}")
			print(f"{C.DIM}example: rationale POSITIVE NEGATIVE{C.END}")
			print(f"\n{C.DIM}Types: HYDROPHOBIC, POLAR, POSITIVE, NEGATIVE, AROMATIC, TINY, RIGID, FLEXIBLE{C.END}")
			return

		type1, type2 = parts
		info = references.get_type_rationale(type1, type2)

		if not info:
			print(f"{C.YELLOW}No specific interaction defined for {type1} vs {type2}{C.END}")
			print(f"{C.DIM}Default multiplier: 1.0 (neutral){C.END}")
			return

		print(f"\n{C.BOLD}{type1} vs {type2}{C.END}")
		print(f"{'─' * 55}")
		print(f"  Multiplier: {C.CYAN}{info['multiplier']}x{C.END}")
		print(f"\n{C.BOLD}Rationale:{C.END}")

		words = info['rationale'].split()
		line = "  "
		for word in words:
			if len(line) + len(word) + 1 > 55:
				print(line)
				line = "  " + word
			else:
				line += " " + word if line != "  " else word
		if line.strip():
			print(line)

		print(f"\n{C.DIM}Biochemistry: {info['biochemistry']}{C.END}")

	def cmd_clear(self, args: str = ''):
		os.system('clear' if os.name != 'nt' else 'cls')
		self.banner()

	def run(self):
		"""main loop"""
		if not sys.stdout.isatty():
			C.disable()

		self.banner()

		result = self.registry.load()
		print(f"{C.GREEN}✓{C.END} loaded {result['amino_acids']} amino acids, "
		      f"{result['abilities']} abilities, {result['moves']} moves")
		print(f"{C.GREEN}✓{C.END} environment: {self.environment.name}")
		print(f"\n{C.DIM}type 'help' for commands{C.END}")

		while True:
			line = self.prompt()
			if not line:
				continue

			parts = line.split(maxsplit=1)
			cmd = parts[0].lower().replace('-', '_')
			args = parts[1] if len(parts) > 1 else ''

			if cmd in ('quit', 'exit', 'q'):
				print(f"\n{C.DIM}goodbye.{C.END}\n")
				break

			# handle hyphenated commands
			if cmd == 'watch_seq':
				cmd = 'evaluate'  # for now, same behavior

			handler = getattr(self, f'cmd_{cmd}', None)
			if handler:
				try:
					handler(args)
				except Exception as e:
					print(f"{C.RED}error: {e}{C.END}")
					if self.verbose:
						import traceback
						traceback.print_exc()
			else:
				print(f"{C.YELLOW}unknown command: {cmd}{C.END}")


def main():
	cli = EvomonCLI()
	sys.exit(cli.run())


if __name__ == '__main__':
	main()
