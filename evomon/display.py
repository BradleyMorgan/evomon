"""evomon.display: battle visualization

ASCII art and formatted display for battles.
"""

import time
import sys
from typing import Optional
from .schema import AminoAcid, BattleResult, Environment


# terminal colors
class C:
	BOLD = '\033[1m'
	DIM = '\033[2m'
	ITALIC = '\033[3m'
	GREEN = '\033[92m'
	YELLOW = '\033[93m'
	BLUE = '\033[94m'
	MAGENTA = '\033[95m'
	CYAN = '\033[96m'
	RED = '\033[91m'
	WHITE = '\033[97m'
	BG_RED = '\033[41m'
	BG_GREEN = '\033[42m'
	BG_YELLOW = '\033[43m'
	BG_BLUE = '\033[44m'
	END = '\033[0m'

	@classmethod
	def disable(cls):
		for attr in dir(cls):
			if attr.isupper() and not attr.startswith('_'):
				setattr(cls, attr, '')


def hp_bar(current: float, maximum: float, width: int = 20,
           show_values: bool = True) -> str:
	"""create a colored HP bar"""
	if maximum <= 0:
		return f"{C.DIM}{'░' * width}{C.END}"

	ratio = max(0, min(1, current / maximum))
	filled = int(ratio * width)
	empty = width - filled

	# color based on HP percentage
	if ratio > 0.6:
		color = C.GREEN
	elif ratio > 0.3:
		color = C.YELLOW
	else:
		color = C.RED

	bar = f"{color}{'█' * filled}{C.DIM}{'░' * empty}{C.END}"

	if show_values:
		return f"{bar} {current:.0f}/{maximum:.0f}"
	return bar


def energy_bar(current: float, maximum: float = 100, width: int = 10) -> str:
	"""create an energy bar"""
	ratio = max(0, min(1, current / maximum))
	filled = int(ratio * width)
	empty = width - filled

	return f"{C.CYAN}{'▮' * filled}{C.DIM}{'▯' * empty}{C.END}"


def battle_card(aa: AminoAcid, side: str = 'left') -> list:
	"""generate ASCII battle card for amino acid"""
	# simple box art
	name = aa.name[:12].center(12)
	code = aa.code

	hp_pct = aa.state.current_hp / aa.base_stats.hp if aa.base_stats.hp > 0 else 0

	if hp_pct > 0.6:
		hp_color = C.GREEN
	elif hp_pct > 0.3:
		hp_color = C.YELLOW
	else:
		hp_color = C.RED

	types_str = '/'.join(t.name[:3] for t in aa.types[:2])

	lines = [
		f"┌{'─' * 14}┐",
		f"│ {C.BOLD}{code}{C.END}  {name[:10]:<10} │",
		f"│ {C.DIM}{types_str:<12}{C.END} │",
		f"├{'─' * 14}┤",
		f"│ HP {hp_bar(aa.state.current_hp, aa.base_stats.hp, 8, False)} │",
		f"│ {hp_color}{aa.state.current_hp:>5.0f}/{aa.base_stats.hp:<5.0f}{C.END} │",
		f"│ EN {energy_bar(aa.state.current_energy, 100, 8)} │",
		f"└{'─' * 14}┘",
	]

	return lines


def battle_screen(aa1: AminoAcid, aa2: AminoAcid,
                  message: str = '', turn: int = 0) -> str:
	"""generate full battle screen"""
	card1 = battle_card(aa1, 'left')
	card2 = battle_card(aa2, 'right')

	# combine cards side by side
	output = []
	output.append(f"\n{C.BOLD}{'═' * 50}{C.END}")
	output.append(f"{C.BOLD}  TURN {turn:>2}                              BOND BATTLE{C.END}")
	output.append(f"{C.BOLD}{'═' * 50}{C.END}\n")

	# side by side cards
	spacer = "      VS      "
	for i, (l1, l2) in enumerate(zip(card1, card2)):
		if i == 3:  # middle row
			output.append(f"  {l1}{C.RED}{C.BOLD}  ⚔  VS  ⚔  {C.END}{l2}")
		else:
			output.append(f"  {l1}              {l2}")

	output.append("")

	if message:
		# wrap message in box
		output.append(f"  ┌{'─' * 44}┐")
		# split long messages
		words = message.split()
		line = ""
		for word in words:
			if len(line) + len(word) + 1 > 42:
				output.append(f"  │ {line:<42} │")
				line = word
			else:
				line = f"{line} {word}".strip()
		if line:
			output.append(f"  │ {line:<42} │")
		output.append(f"  └{'─' * 44}┘")

	return '\n'.join(output)


def attack_animation(attacker: str, defender: str, move_name: str,
                     damage: float, is_crit: bool = False) -> list:
	"""generate attack animation frames"""
	frames = []

	# frame 1: wind up
	frames.append(f"  {attacker} prepares {move_name}...")

	# frame 2: attack
	if is_crit:
		frames.append(f"  {C.RED}{C.BOLD}★ CRITICAL HIT! ★{C.END}")
	frames.append(f"  {attacker} → {C.YELLOW}>>> {move_name.upper()} >>>{C.END} → {defender}")

	# frame 3: damage
	if damage > 0:
		frames.append(f"  {defender} takes {C.RED}{damage:.0f}{C.END} damage!")
	else:
		frames.append(f"  {C.CYAN}No damage!{C.END}")

	return frames


def type_effectiveness_message(multiplier: float) -> str:
	"""generate type effectiveness message"""
	if multiplier >= 1.5:
		return f"{C.GREEN}It's super effective! (x{multiplier:.1f}){C.END}"
	elif multiplier >= 1.2:
		return f"{C.GREEN}It's effective! (x{multiplier:.1f}){C.END}"
	elif multiplier <= 0.5:
		return f"{C.RED}It's barely effective... (x{multiplier:.1f}){C.END}"
	elif multiplier <= 0.8:
		return f"{C.YELLOW}It's not very effective... (x{multiplier:.1f}){C.END}"
	return ""


def ability_activation(aa_code: str, ability_name: str) -> str:
	"""generate ability activation message"""
	return f"  {C.MAGENTA}★ {aa_code}'s {ability_name} activates! ★{C.END}"


def status_effect_message(aa_code: str, effect: str) -> str:
	"""generate status effect message"""
	return f"  {C.YELLOW}{aa_code} is now {effect}!{C.END}"


def ko_message(aa: AminoAcid) -> str:
	"""generate KO message"""
	return f"""
  {C.RED}{'█' * 40}{C.END}
  {C.RED}█{C.END}{C.BOLD}     {aa.name} has been KNOCKED OUT!     {C.END}{C.RED}█{C.END}
  {C.RED}{'█' * 40}{C.END}
"""


def victory_screen(winner: AminoAcid, loser: AminoAcid,
                   turns: int, strain: float) -> str:
	"""generate victory screen"""
	return f"""
{C.BOLD}{'═' * 50}{C.END}
{C.GREEN}{C.BOLD}
   ██╗   ██╗██╗ ██████╗████████╗ ██████╗ ██████╗ ██╗   ██╗
   ██║   ██║██║██╔════╝╚══██╔══╝██╔═══██╗██╔══██╗╚██╗ ██╔╝
   ██║   ██║██║██║        ██║   ██║   ██║██████╔╝ ╚████╔╝
   ╚██╗ ██╔╝██║██║        ██║   ██║   ██║██╔══██╗  ╚██╔╝
    ╚████╔╝ ██║╚██████╗   ██║   ╚██████╔╝██║  ██║   ██║
     ╚═══╝  ╚═╝ ╚═════╝   ╚═╝    ╚═════╝ ╚═╝  ╚═╝   ╚═╝
{C.END}
{C.BOLD}{'═' * 50}{C.END}

  {C.CYAN}{winner.name}{C.END} defeats {C.RED}{loser.name}{C.END}!

  Battle lasted {turns} turns
  Bond strain: {strain:.1f}

{C.BOLD}{'═' * 50}{C.END}
"""


def draw_screen(aa1: AminoAcid, aa2: AminoAcid, turns: int) -> str:
	"""generate draw screen"""
	return f"""
{C.BOLD}{'═' * 50}{C.END}
{C.YELLOW}{C.BOLD}
         ██████╗ ██████╗  █████╗ ██╗    ██╗
         ██╔══██╗██╔══██╗██╔══██╗██║    ██║
         ██║  ██║██████╔╝███████║██║ █╗ ██║
         ██║  ██║██╔══██╗██╔══██║██║███╗██║
         ██████╔╝██║  ██║██║  ██║╚███╔███╔╝
         ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚══╝╚══╝
{C.END}
{C.BOLD}{'═' * 50}{C.END}

  {aa1.name} and {aa2.name} are evenly matched!

  Battle lasted {turns} turns

{C.BOLD}{'═' * 50}{C.END}
"""


def environment_display(env: Environment) -> str:
	"""display current environment"""
	temp_c = env.temperature - 273

	# environment-specific colors
	if 'thermal' in env.name.lower() or temp_c > 50:
		env_color = C.RED
	elif 'cold' in env.name.lower() or temp_c < 10:
		env_color = C.BLUE
	elif 'acid' in env.name.lower():
		env_color = C.YELLOW
	elif 'membrane' in env.name.lower():
		env_color = C.MAGENTA
	else:
		env_color = C.CYAN

	lines = [
		f"{env_color}┌{'─' * 48}┐{C.END}",
		f"{env_color}│{C.END} {C.BOLD}ENVIRONMENT: {env.name:<32}{C.END} {env_color}│{C.END}",
		f"{env_color}│{C.END} {C.DIM}{env.description[:46]:<46}{C.END} {env_color}│{C.END}",
		f"{env_color}│{C.END} pH: {env.ph:<5.1f}  Temp: {temp_c:>5.0f}°C  Solvent: {env.solvent:<8} {env_color}│{C.END}",
		f"{env_color}└{'─' * 48}┘{C.END}",
	]

	return '\n'.join(lines)


def sequence_progress_bar(current: int, total: int, width: int = 40) -> str:
	"""show progress through sequence evaluation"""
	ratio = current / total if total > 0 else 0
	filled = int(ratio * width)
	empty = width - filled

	percent = int(ratio * 100)

	return f"[{C.GREEN}{'█' * filled}{C.DIM}{'░' * empty}{C.END}] {percent}% ({current}/{total})"


def mini_battle_result(pos: int, aa1: str, aa2: str, winner: str,
                       strain: float) -> str:
	"""compact single-line battle result"""
	if winner:
		result_color = C.GREEN if winner == aa1 else C.CYAN
		result = f"{result_color}{winner} wins{C.END}"
	else:
		result = f"{C.YELLOW}Draw{C.END}"

	strain_color = C.GREEN if strain < 2 else (C.YELLOW if strain < 5 else C.RED)

	return f"  {pos:>3}. {aa1}-{aa2}  {result:<20}  strain: {strain_color}{strain:.1f}{C.END}"


# ═══════════════════════════════════════════════════════════════════════════
# TUI-STYLE SEQUENCE BATTLE DISPLAY
# ═══════════════════════════════════════════════════════════════════════════

# Known protein sequences database (sequence -> (name, accession))
# Includes fragments that can be matched
KNOWN_SEQUENCES = {
	# Full sequences
	'MVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTKTYFPHFDLSH': ('Hemoglobin α', 'P69905'),
	'MSKGEELFTGVVPILVELDGDVNGHKFSVSGEGEGDATYGKLTLKFICTTGKLPVPWPTL': ('GFP', 'P42212'),
	'MALWMRLLPLLALLALWGPDPAAAFVNQHLCGSHLVEALYLVCGERGFFYTPKT': ('Insulin', 'P01308'),
	'GPPGPPGPPGPPGPPGPPGPPGPPGPP': ('Collagen', 'P02452'),
	# Common fragments/motifs
	'MVLSPAD': ('Hemoglobin α (N-term)', 'P69905'),
	'MVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTKTYFPHFDLSHGSAQVKGHGKKVADALTNAVAHVDD': ('Hemoglobin α', 'P69905'),
	'MSKGEEL': ('GFP (N-term)', 'P42212'),
	'GPPGPP': ('Collagen motif', 'P02452'),
	'KRKRKDEDEKRKRKDEDE': ('Charged peptide', 'synthetic'),
	'AVILMFWAAVILMFWAAVIL': ('Hydrophobic stretch', 'synthetic'),
}


def lookup_sequence(seq: str) -> tuple:
	"""Look up a sequence in the known database.
	Returns (name, accession) or ('Unknown', None) if not found.
	"""
	seq = seq.upper()

	# exact match
	if seq in KNOWN_SEQUENCES:
		return KNOWN_SEQUENCES[seq]

	# check if sequence starts with a known fragment
	for known_seq, info in KNOWN_SEQUENCES.items():
		if seq.startswith(known_seq) or known_seq.startswith(seq):
			if len(seq) >= 6:  # minimum match length
				return info

	# check for substring matches (sequence is part of known)
	for known_seq, info in KNOWN_SEQUENCES.items():
		if len(seq) >= 10 and seq in known_seq:
			return (f"{info[0]} (fragment)", info[1])

	return ('Unknown', None)


class SequenceBattleTUI:
	"""Terminal UI for watching sequence battles (120-char width, bottom log panel)"""

	def __init__(self, sequence: str, env_name: str = "Cytoplasm", width: int = 120):
		self.sequence = sequence
		self.env_name = env_name
		self.width = max(120, width)
		self.current_bond = 0
		self.total_bonds = len(sequence) - 1

		# cumulative stats
		self.total_strain = 0.0
		self.total_stability = 0.0
		self.winners = {}

		# per-bond strain tracking for color-coded display
		self.bond_strains = []  # strain value for each bond

		# sequence identification
		self.seq_name, self.seq_accession = lookup_sequence(sequence)

		# battle log (bottom panel shows last N entries)
		self.log_entries = []
		self.max_log_lines = 6

	def record_bond(self, strain: float, winner: str = None):
		"""Record strain for the current bond"""
		self.bond_strains.append(strain)
		self.total_strain += strain
		if winner:
			self.winners[winner] = self.winners.get(winner, 0) + 1

	def add_log(self, message: str):
		"""add entry to battle log"""
		self.log_entries.append(message)
		# keep history for scrollback
		if len(self.log_entries) > 100:
			self.log_entries = self.log_entries[-100:]

	def get_visible_log(self) -> list:
		"""get log entries visible in panel"""
		return self.log_entries[-self.max_log_lines:]

	def chain_display(self) -> str:
		"""render the protein chain with current bond highlighted"""
		parts = []
		for i, aa in enumerate(self.sequence):
			if i == self.current_bond:
				# left side of current bond
				parts.append(f"{C.CYAN}{C.BOLD}[{aa}]{C.END}")
			elif i == self.current_bond + 1:
				# right side of current bond
				parts.append(f"{C.MAGENTA}{C.BOLD}[{aa}]{C.END}")
			elif i < self.current_bond:
				# completed
				parts.append(f"{C.DIM}{aa}{C.END}")
			else:
				# upcoming
				parts.append(f"{aa}")

			# add bond symbol between residues
			if i < len(self.sequence) - 1:
				if i == self.current_bond:
					parts.append(f"{C.YELLOW}═{C.END}")
				elif i < self.current_bond:
					parts.append(f"{C.DIM}─{C.END}")
				else:
					parts.append("─")

		return ''.join(parts)

	def mini_card(self, aa, side: str = 'left') -> list:
		"""compact card for TUI display - all lines exactly 25 visible chars"""
		name = aa.name[:12]
		code = aa.code

		hp_ratio = aa.state.current_hp / aa.base_stats.hp if aa.base_stats.hp > 0 else 0
		if hp_ratio > 0.6:
			hp_color = C.GREEN
		elif hp_ratio > 0.3:
			hp_color = C.YELLOW
		else:
			hp_color = C.RED

		# HP bar (12 chars visual width)
		hp_filled = int(hp_ratio * 12)
		hp_bar = f"{hp_color}{'█' * hp_filled}{'░' * (12 - hp_filled)}{C.END}"

		types_str = '/'.join(t.name[:4] for t in aa.types[:2])

		# key stats
		atk = aa.base_stats.attack
		defense = aa.base_stats.defense

		# All lines: │ + 23 content chars + │ = 25 visible
		lines = [
			f"┌───────────────────────┐",
			f"│ {C.BOLD}{code}{C.END}  {name:<18} │",
			f"│ {C.DIM}{types_str:<21}{C.END} │",
			f"│ HP {hp_bar}       │",
			f"│ {hp_color}{aa.state.current_hp:>5.0f} / {aa.base_stats.hp:<5.0f}{C.END}         │",
			f"│ {C.DIM}ATK:{atk:>4.0f} DEF:{defense:>5.0f}{C.END}    │",
			f"└───────────────────────┘",
		]
		return lines

	def _strip_ansi(self, text: str) -> str:
		"""remove ANSI codes for length calculation"""
		import re
		return re.sub(r'\033\[[0-9;]*m', '', text)

	def _pad_line(self, text: str, width: int) -> str:
		"""pad line to width accounting for ANSI codes"""
		visible_len = len(self._strip_ansi(text))
		padding = max(0, width - visible_len)
		return text + ' ' * padding

	def render(self, aa1, aa2, turn: int = 0, message: str = "") -> str:
		"""render full TUI screen with bottom log panel"""
		lines = []
		inner_width = self.width - 2  # inside the box

		# ═══ TOP BAR ═══
		seq_preview = self.sequence[:30] + ('...' if len(self.sequence) > 30 else '')
		header = f" SEQUENCE: {seq_preview}  │  ENV: {self.env_name}  │  Bond {self.current_bond + 1}/{self.total_bonds}"
		lines.append(f"{C.CYAN}╔{'═' * inner_width}╗{C.END}")
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(C.BOLD + header + C.END, inner_width)}{C.CYAN}║{C.END}")
		lines.append(f"{C.CYAN}╠{'═' * inner_width}╣{C.END}")

		# ═══ ARENA (full width) ═══
		card1 = self.mini_card(aa1, 'left')
		card2 = self.mini_card(aa2, 'right')

		# VS banner centered
		vs_text = f"{C.RED}⚔{C.END}  {C.BOLD}BOND {self.current_bond + 1}{C.END}  {C.RED}⚔{C.END}"

		# empty row
		lines.append(f"{C.CYAN}║{C.END}{' ' * inner_width}{C.CYAN}║{C.END}")

		# cards side by side with gap
		# Layout: margin(1) + card(25) + gap + card(25) + margin(1) = inner_width(118)
		card_width = 25  # visual width of card
		margin = 1
		gap_width = inner_width - (card_width * 2) - (margin * 2)  # = 118 - 50 - 2 = 66

		for i in range(len(card1)):
			left_card = card1[i]
			right_card = card2[i]

			if i == 3:  # middle row - add VS text centered in gap
				# VS text centered: gap = 1 space + padded_text + 1 space
				center_padded = self._pad_line(vs_text, gap_width - 2)
				row = f" {left_card} {center_padded} {right_card}"
			else:
				row = f" {left_card}{' ' * gap_width}{right_card}"

			lines.append(f"{C.CYAN}║{C.END}{self._pad_line(row, inner_width)}{C.CYAN}║{C.END}")

		# turn + message row
		turn_msg = f"{C.YELLOW}Turn {turn}{C.END}" if turn > 0 else ""
		msg_text = message[:inner_width - 20] if message else ""
		status_line = f"  {turn_msg}    {C.DIM}{msg_text}{C.END}" if turn_msg or msg_text else ""
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(status_line, inner_width)}{C.CYAN}║{C.END}")

		# ═══ CHAIN + STATS BAR ═══
		lines.append(f"{C.CYAN}╠{'═' * inner_width}╣{C.END}")

		chain_str = self.chain_display()
		strain_color = C.GREEN if self.total_strain / max(1, self.current_bond) < 3 else (C.YELLOW if self.total_strain / max(1, self.current_bond) < 6 else C.RED)
		stats = f"Strain: {strain_color}{self.total_strain:.1f}{C.END}  Stability: {self.total_stability:+.1f}  │  Progress: {self.current_bond}/{self.total_bonds}"
		chain_line = f" CHAIN: {chain_str}    {stats}"
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(chain_line, inner_width)}{C.CYAN}║{C.END}")

		# ═══ BATTLE LOG (bottom panel, full width) ═══
		lines.append(f"{C.CYAN}╠{'═' * inner_width}╣{C.END}")
		lines.append(f"{C.CYAN}║{C.END} {C.BOLD}BATTLE LOG{C.END}{' ' * (inner_width - 11)}{C.CYAN}║{C.END}")
		lines.append(f"{C.CYAN}║{C.END}{C.DIM}{'─' * inner_width}{C.END}{C.CYAN}║{C.END}")

		log = self.get_visible_log()
		for i in range(self.max_log_lines):
			if i < len(log):
				log_text = log[i][:inner_width - 2]
				lines.append(f"{C.CYAN}║{C.END} {self._pad_line(log_text, inner_width - 1)}{C.CYAN}║{C.END}")
			else:
				lines.append(f"{C.CYAN}║{C.END}{' ' * inner_width}{C.CYAN}║{C.END}")

		lines.append(f"{C.CYAN}╚{'═' * inner_width}╝{C.END}")

		return '\n'.join(lines)

	def _color_coded_sequence(self) -> str:
		"""Render sequence with color-coded bonds based on strain values"""
		if not self.bond_strains:
			return self.sequence

		parts = []
		for i, aa in enumerate(self.sequence):
			if i < len(self.bond_strains):
				# color based on strain of bond AFTER this residue
				strain = self.bond_strains[i]
				if strain >= 5:
					# high strain - bold red
					parts.append(f"{C.BOLD}{C.RED}{aa}{C.END}")
				elif strain >= 3:
					# moderate strain - yellow
					parts.append(f"{C.YELLOW}{aa}{C.END}")
				elif strain >= 2:
					# mild strain - dim
					parts.append(f"{C.DIM}{aa}{C.END}")
				else:
					# low strain - green
					parts.append(f"{C.GREEN}{aa}{C.END}")
			else:
				# last residue (no bond after)
				if i > 0 and i - 1 < len(self.bond_strains):
					# color based on preceding bond
					strain = self.bond_strains[i - 1]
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

	def render_summary(self) -> str:
		"""render final summary screen (120-char width)"""
		lines = []
		inner_width = self.width - 2

		lines.append(f"\n{C.CYAN}╔{'═' * inner_width}╗{C.END}")
		lines.append(f"{C.CYAN}║{C.END}{C.BOLD}{C.GREEN}  SEQUENCE BATTLE COMPLETE{C.END}{' ' * (inner_width - 26)}{C.CYAN}║{C.END}")
		lines.append(f"{C.CYAN}╠{'═' * inner_width}╣{C.END}")

		# Sequence identification
		if self.seq_accession:
			id_line = f"  {C.BOLD}{self.seq_name}{C.END}  │  Accession: {C.CYAN}{self.seq_accession}{C.END}"
		else:
			id_line = f"  {C.DIM}{self.seq_name}{C.END}"
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(id_line, inner_width)}{C.CYAN}║{C.END}")

		# Color-coded sequence with legend
		lines.append(f"{C.CYAN}║{C.END}{' ' * inner_width}{C.CYAN}║{C.END}")
		seq_colored = self._color_coded_sequence()
		# truncate if too long (accounting for ANSI codes)
		seq_line = f"  {seq_colored}"
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(seq_line, inner_width)}{C.CYAN}║{C.END}")

		# strain legend
		legend = f"  {C.DIM}Legend:{C.END} {C.GREEN}■{C.END} low  {C.DIM}■{C.END} mild  {C.YELLOW}■{C.END} moderate  {C.BOLD}{C.RED}■{C.END} high strain"
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(legend, inner_width)}{C.CYAN}║{C.END}")

		lines.append(f"{C.CYAN}║{C.END}{' ' * inner_width}{C.CYAN}║{C.END}")
		bonds_line = f"  Bonds evaluated: {self.total_bonds}"
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(bonds_line, inner_width)}{C.CYAN}║{C.END}")

		# strain assessment
		avg_strain = self.total_strain / self.total_bonds if self.total_bonds > 0 else 0
		if avg_strain < 2:
			assess = f"{C.GREEN}Excellent{C.END}"
			assess_plain = "Excellent"
		elif avg_strain < 4:
			assess = f"{C.CYAN}Good{C.END}"
			assess_plain = "Good"
		elif avg_strain < 6:
			assess = f"{C.YELLOW}Moderate{C.END}"
			assess_plain = "Moderate"
		else:
			assess = f"{C.RED}Poor{C.END}"
			assess_plain = "Poor"

		qual_line = f"  {C.BOLD}Conformational Quality:{C.END} {assess}"
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(qual_line, inner_width)}{C.CYAN}║{C.END}")

		stats_line = f"    Total strain: {self.total_strain:.1f}    │    Average per bond: {avg_strain:.2f}    │    Stability delta: {self.total_stability:+.1f}"
		lines.append(f"{C.CYAN}║{C.END}{self._pad_line(stats_line, inner_width)}{C.CYAN}║{C.END}")
		lines.append(f"{C.CYAN}║{C.END}{' ' * inner_width}{C.CYAN}║{C.END}")

		# dominant residues - show more in wider format
		if self.winners:
			top = sorted(self.winners.items(), key=lambda x: x[1], reverse=True)[:8]
			dom_header = f"  {C.BOLD}Dominant Residues:{C.END}"
			lines.append(f"{C.CYAN}║{C.END}{self._pad_line(dom_header, inner_width)}{C.CYAN}║{C.END}")

			# show in two columns
			max_wins = max(w for _, w in top)
			for i in range(0, len(top), 2):
				left = top[i]
				bar1 = '█' * left[1] + '░' * (max_wins - left[1])
				col1 = f"    {left[0]}: {C.CYAN}{bar1}{C.END} ({left[1]})"

				if i + 1 < len(top):
					right = top[i + 1]
					bar2 = '█' * right[1] + '░' * (max_wins - right[1])
					col2 = f"    {right[0]}: {C.CYAN}{bar2}{C.END} ({right[1]})"
				else:
					col2 = ""

				row = self._pad_line(col1, 55) + col2
				lines.append(f"{C.CYAN}║{C.END}{self._pad_line(row, inner_width)}{C.CYAN}║{C.END}")

		lines.append(f"{C.CYAN}╚{'═' * inner_width}╝{C.END}\n")
		return '\n'.join(lines)


def clear_screen():
	"""clear terminal screen"""
	import os
	os.system('clear' if os.name != 'nt' else 'cls')


def move_cursor_up(lines: int):
	"""move cursor up N lines"""
	sys.stdout.write(f'\033[{lines}A')
	sys.stdout.flush()
