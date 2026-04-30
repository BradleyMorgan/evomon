"""evomon.engine: battle system

turn-based battle engine for amino acid bond battles.
"""

import random
from typing import List, Optional, Tuple, Callable
from dataclasses import dataclass, field

from .schema import (
	AminoAcid, AminoType, Stats, Ability, Move, BattleState,
	Environment, ProteinState, BattleResult, StatusEffect,
	Modifier, TriggerType
)
from .registry import get_registry, get_type_multiplier


@dataclass
class TurnAction:
	"""an action taken during a turn"""
	actor: AminoAcid
	action_type: str          # 'move', 'ability', 'pass'
	move: Optional[Move] = None
	ability: Optional[Ability] = None
	target: Optional[AminoAcid] = None


@dataclass
class TurnResult:
	"""result of a single turn"""
	actor_code: str
	action: str
	damage_dealt: float = 0.0
	damage_taken: float = 0.0
	effects_applied: List[str] = field(default_factory=list)
	message: str = ''
	is_critical: bool = False
	is_miss: bool = False


class BattleEngine:
	"""manages turn-based amino acid battles"""

	# configuration
	MAX_TURNS = 20
	ENERGY_REGEN = 15
	LOW_HP_THRESHOLD = 0.25
	CRITICAL_CHANCE = 0.1
	CRITICAL_MULTIPLIER = 1.5

	def __init__(self, environment: Environment = None):
		self.environment = environment or Environment()
		self.registry = get_registry()
		self.turn_log: List[str] = []
		self.callbacks: List[Callable] = []

	def log(self, message: str):
		"""add message to turn log"""
		self.turn_log.append(message)
		for callback in self.callbacks:
			callback(message)

	def on_log(self, callback: Callable):
		"""register callback for log messages"""
		self.callbacks.append(callback)

	def battle(self, aa1_code: str, aa2_code: str,
	           position: int = 0) -> BattleResult:
		"""execute a full battle between two amino acids"""
		self.turn_log = []

		# get fresh copies
		aa1 = self.registry.get_fresh(aa1_code)
		aa2 = self.registry.get_fresh(aa2_code)

		if not aa1 or not aa2:
			return BattleResult(
				position=position,
				aa1_code=aa1_code,
				aa2_code=aa2_code,
				winner='',
				loser='',
				is_draw=True,
				turn_log=['Invalid amino acid codes']
			)

		self.log(f"═══ BATTLE START: {aa1.name} vs {aa2.name} ═══")
		self.log(f"{aa1.code}: HP={aa1.state.current_hp:.0f} | {aa2.code}: HP={aa2.state.current_hp:.0f}")

		# apply position-based abilities
		self._apply_position_abilities(aa1, position)
		self._apply_position_abilities(aa2, position + 1)

		# apply environment effects
		self._apply_environment_effects(aa1)
		self._apply_environment_effects(aa2)

		# battle loop
		turn = 0
		while turn < self.MAX_TURNS:
			turn += 1
			self.log(f"\n─── Turn {turn} ───")

			# determine turn order by speed
			first, second = self._determine_order(aa1, aa2)

			# first attacker's turn
			if first.state.is_alive():
				self._execute_turn(first, second, turn)

			# check if battle over
			if not second.state.is_alive():
				break

			# second attacker's turn
			if second.state.is_alive():
				self._execute_turn(second, first, turn)

			# check if battle over
			if not first.state.is_alive():
				break

			# end of turn processing
			self._end_of_turn(aa1)
			self._end_of_turn(aa2)

			# status update
			self.log(f"Status: {aa1.code}={aa1.state.current_hp:.0f}hp | {aa2.code}={aa2.state.current_hp:.0f}hp")

		# determine winner
		return self._resolve_battle(aa1, aa2, position, turn)

	def _determine_order(self, aa1: AminoAcid, aa2: AminoAcid) -> Tuple[AminoAcid, AminoAcid]:
		"""determine who goes first based on speed"""
		speed1 = aa1.get_stat('speed')
		speed2 = aa2.get_stat('speed')

		# add some randomness
		speed1 += random.uniform(-2, 2)
		speed2 += random.uniform(-2, 2)

		if speed1 >= speed2:
			return aa1, aa2
		return aa2, aa1

	def _execute_turn(self, actor: AminoAcid, target: AminoAcid, turn: int):
		"""execute a single turn for one amino acid"""
		# check for status effects preventing action
		if actor.state.status == StatusEffect.DENATURED:
			self.log(f"  {actor.code} is denatured and cannot act!")
			return

		# trigger start-of-turn abilities
		self._trigger_abilities(actor, target, TriggerType.ON_TURN_START)

		# select action (AI: choose best move)
		move = self._select_move(actor, target)

		if not move:
			self.log(f"  {actor.code} has no energy and passes!")
			return

		# check energy
		if actor.state.current_energy < move.energy_cost:
			self.log(f"  {actor.code} lacks energy for {move.name}!")
			# use basic tackle instead
			move = self.registry.moves.get('tackle')

		# spend energy
		actor.state.current_energy -= move.energy_cost

		# accuracy check
		if random.random() > move.accuracy:
			self.log(f"  {actor.code} uses {move.name}... but misses!")
			return

		# calculate damage
		damage, is_crit = self._calculate_damage(actor, target, move)

		# trigger on-attack abilities
		damage = self._trigger_abilities(actor, target, TriggerType.ON_ATTACK,
		                                  context={'damage': damage, 'move': move})

		# trigger on-defend abilities
		damage = self._trigger_abilities(target, actor, TriggerType.ON_DEFEND,
		                                  context={'damage': damage, 'move': move})

		# apply damage
		actual_damage = min(damage, target.state.current_hp)
		target.state.current_hp -= actual_damage
		target.state.damage_taken += actual_damage
		actor.state.damage_dealt += actual_damage

		# log result
		crit_text = " CRITICAL!" if is_crit else ""
		self.log(f"  {actor.code} uses {move.name}!{crit_text} → {actual_damage:.1f} damage to {target.code}")

		# check for type effectiveness message
		mult = get_type_multiplier(actor.types, target.types)
		if mult > 1.2:
			self.log(f"    It's super effective! (x{mult:.1f})")
		elif mult < 0.8:
			self.log(f"    It's not very effective... (x{mult:.1f})")

		# apply move effects
		self._apply_move_effects(move, actor, target)

		# trigger on-damage abilities
		if actual_damage > 0:
			self._trigger_abilities(target, actor, TriggerType.ON_DAMAGE_TAKEN,
			                        context={'damage': actual_damage})

			# low HP trigger
			if target.state.current_hp / target.base_stats.hp < self.LOW_HP_THRESHOLD:
				self._trigger_abilities(target, actor, TriggerType.ON_LOW_HP)

		# trigger on-attack end abilities
		self._trigger_abilities(actor, target, TriggerType.ON_DAMAGE_DEALT,
		                        context={'damage': actual_damage})

	def _select_move(self, actor: AminoAcid, target: AminoAcid) -> Optional[Move]:
		"""AI: select best move for situation"""
		available_moves = []

		for move in actor.moves:
			if actor.state.current_energy >= move.energy_cost:
				# calculate expected damage
				expected_dmg = self._estimate_damage(actor, target, move)
				available_moves.append((move, expected_dmg))

		if not available_moves:
			return None

		# sort by expected damage, pick best
		available_moves.sort(key=lambda x: x[1], reverse=True)

		# some randomness in selection (top 2)
		if len(available_moves) > 1 and random.random() < 0.3:
			return available_moves[1][0]

		return available_moves[0][0]

	def _estimate_damage(self, actor: AminoAcid, target: AminoAcid, move: Move) -> float:
		"""estimate damage for move selection"""
		attack = actor.get_stat(move.attack_stat)
		defense = target.get_stat(move.defense_stat)
		type_mult = get_type_multiplier([move.move_type], target.types)
		return (move.power * (attack / max(defense, 1)) * type_mult)

	def _calculate_damage(self, actor: AminoAcid, target: AminoAcid,
	                      move: Move) -> Tuple[float, bool]:
		"""calculate actual damage dealt"""
		# base damage formula
		attack = actor.get_stat(move.attack_stat)
		defense = target.get_stat(move.defense_stat)

		base_damage = move.power * (attack / max(defense, 1))

		# type effectiveness
		type_mult = get_type_multiplier([move.move_type], target.types)
		base_damage *= type_mult

		# attacker type bonus
		if move.move_type in actor.types:
			base_damage *= 1.2  # STAB (same type attack bonus)

		# critical hit
		is_crit = random.random() < self.CRITICAL_CHANCE
		if is_crit:
			base_damage *= self.CRITICAL_MULTIPLIER

		# environment modifiers
		if move.move_type in self.environment.type_boosts:
			base_damage *= self.environment.type_boosts[move.move_type]
		if move.move_type in self.environment.type_nerfs:
			base_damage *= self.environment.type_nerfs[move.move_type]

		# randomness (±10%)
		base_damage *= random.uniform(0.9, 1.1)

		return max(0, base_damage), is_crit

	def _apply_move_effects(self, move: Move, actor: AminoAcid, target: AminoAcid):
		"""apply additional move effects"""
		effects = move.effects

		if 'defense_boost' in effects:
			mod = Modifier(
				name=f"{move.name} boost",
				stat='defense',
				value=effects['defense_boost'],
				is_multiplier=True,
				duration=effects.get('duration', 1)
			)
			actor.state.modifiers.append(mod)
			self.log(f"    {actor.code}'s defense rose!")

		if 'apply_debuff' in effects:
			debuff = effects['apply_debuff']
			mod = Modifier(
				name=f"{move.name} debuff",
				stat=debuff['stat'],
				value=debuff['value'],
				duration=debuff.get('duration', 2)
			)
			target.state.modifiers.append(mod)
			self.log(f"    {target.code}'s {debuff['stat']} fell!")

	def _trigger_abilities(self, actor: AminoAcid, target: AminoAcid,
	                       trigger: TriggerType, context: dict = None) -> float:
		"""trigger abilities of specified type, return modified damage if applicable"""
		context = context or {}
		damage = context.get('damage', 0)

		for ability in actor.abilities:
			if ability.trigger != trigger:
				continue

			# check cooldown
			cd = actor.state.ability_cooldowns.get(ability.id, 0)
			if cd > 0:
				continue

			# check uses
			if ability.uses_per_battle == 0:
				continue

			# check trigger chance
			if random.random() > ability.trigger_chance:
				continue

			# check energy
			if actor.state.current_energy < ability.energy_cost:
				continue

			# activate!
			self.log(f"    ★ {actor.code}'s {ability.name} activates!")

			# spend energy
			actor.state.current_energy -= ability.energy_cost

			# set cooldown
			if ability.cooldown > 0:
				actor.state.ability_cooldowns[ability.id] = ability.cooldown

			# decrement uses
			if ability.uses_per_battle > 0:
				ability.uses_remaining -= 1
				if ability.uses_remaining <= 0:
					ability.uses_per_battle = 0

			# process effects
			effects = ability.effects

			if 'bonus_damage_vs' in effects:
				for t in effects['bonus_damage_vs']:
					if t in target.types:
						damage *= effects.get('bonus_multiplier', 1.5)
						self.log(f"      Bonus damage vs {t.name}!")

			if 'evasion_boost' in effects and trigger == TriggerType.ON_DEFEND:
				if random.random() < effects['evasion_boost']:
					self.log(f"      {actor.code} evades!")
					damage = 0

			if 'defense_boost' in effects and trigger == TriggerType.ON_DEFEND:
				damage *= (1 / effects['defense_boost'])

			if 'restore_hp' in effects:
				heal = effects['restore_hp']
				actor.state.current_hp = min(actor.base_stats.hp,
				                             actor.state.current_hp + heal)
				self.log(f"      {actor.code} restores {heal} HP!")

			if 'restore_energy' in effects:
				actor.state.current_energy = min(100,
				                                 actor.state.current_energy + effects['restore_energy'])

			if 'stat_boost' in effects:
				for stat, val in effects['stat_boost'].items():
					mod = Modifier(name=ability.name, stat=stat, value=val, duration=3)
					actor.state.modifiers.append(mod)

		return damage

	def _apply_position_abilities(self, aa: AminoAcid, position: int):
		"""apply abilities that trigger based on chain position"""
		for ability in aa.abilities:
			if ability.trigger != TriggerType.ON_CHAIN_POSITION:
				continue

			target_pos = ability.effects.get('position')
			if target_pos is not None and target_pos == position:
				self.log(f"  {aa.code}'s {ability.name} activates (position {position})!")
				if 'stat_boost' in ability.effects:
					for stat, val in ability.effects['stat_boost'].items():
						mod = Modifier(name=ability.name, stat=stat, value=val, duration=-1)
						aa.state.modifiers.append(mod)

	def _apply_environment_effects(self, aa: AminoAcid):
		"""apply environmental modifiers"""
		for mod in self.environment.global_modifiers:
			aa.state.modifiers.append(mod)

		# pH effects on charged amino acids
		if self.environment.ph < 6.0:
			if AminoType.NEGATIVE in aa.types:
				aa.state.modifiers.append(
					Modifier(name='Low pH', stat='attack', value=-3, duration=-1)
				)
		elif self.environment.ph > 8.0:
			if AminoType.POSITIVE in aa.types:
				aa.state.modifiers.append(
					Modifier(name='High pH', stat='attack', value=-3, duration=-1)
				)

	def _end_of_turn(self, aa: AminoAcid):
		"""end of turn processing"""
		# energy regeneration
		aa.state.current_energy = min(100, aa.state.current_energy + self.ENERGY_REGEN)

		# tick modifiers
		aa.state.tick_modifiers()

		# tick cooldowns
		for ability_id in list(aa.state.ability_cooldowns.keys()):
			aa.state.ability_cooldowns[ability_id] -= 1
			if aa.state.ability_cooldowns[ability_id] <= 0:
				del aa.state.ability_cooldowns[ability_id]

		# increment turns
		aa.state.turns_active += 1

	def _resolve_battle(self, aa1: AminoAcid, aa2: AminoAcid,
	                    position: int, turns: int) -> BattleResult:
		"""determine battle outcome"""
		# determine winner
		if not aa1.state.is_alive() and not aa2.state.is_alive():
			winner, loser = '', ''
			is_draw = True
			self.log(f"\n═══ DRAW! Both are KO'd ═══")
		elif not aa2.state.is_alive():
			winner, loser = aa1.code, aa2.code
			is_draw = False
			self.log(f"\n═══ {aa1.name} WINS! ═══")
		elif not aa1.state.is_alive():
			winner, loser = aa2.code, aa1.code
			is_draw = False
			self.log(f"\n═══ {aa2.name} WINS! ═══")
		else:
			# timeout - winner by HP percentage
			hp1_pct = aa1.state.current_hp / aa1.base_stats.hp
			hp2_pct = aa2.state.current_hp / aa2.base_stats.hp
			if hp1_pct > hp2_pct:
				winner, loser = aa1.code, aa2.code
				is_draw = False
				self.log(f"\n═══ TIME! {aa1.name} wins by HP ═══")
			elif hp2_pct > hp1_pct:
				winner, loser = aa2.code, aa1.code
				is_draw = False
				self.log(f"\n═══ TIME! {aa2.name} wins by HP ═══")
			else:
				winner, loser = '', ''
				is_draw = True
				self.log(f"\n═══ DRAW! Evenly matched ═══")

		# calculate effects on protein
		total_damage = aa1.state.damage_dealt + aa2.state.damage_dealt
		strain = total_damage / 20  # high damage = more strain
		stability = -strain if is_draw else (-strain / 2 if winner else -strain)

		return BattleResult(
			position=position,
			aa1_code=aa1.code,
			aa2_code=aa2.code,
			winner=winner,
			loser=loser,
			is_draw=is_draw,
			aa1_damage_dealt=aa1.state.damage_dealt,
			aa2_damage_dealt=aa2.state.damage_dealt,
			aa1_final_hp=aa1.state.current_hp,
			aa2_final_hp=aa2.state.current_hp,
			total_turns=turns,
			strain_added=strain,
			stability_change=stability,
			turn_log=self.turn_log.copy()
		)


class SequenceEvaluator:
	"""evaluates protein sequences through bond battles"""

	def __init__(self, environment: Environment = None):
		self.environment = environment or Environment()
		self.protein_state = ProteinState()
		self.engine = BattleEngine(self.environment)

	def evaluate(self, sequence: str, verbose: bool = False) -> dict:
		"""evaluate sequence through sequential bond battles"""
		sequence = ''.join(c.upper() for c in sequence if c.upper() in 'ARNDCQEGHILKMFPSTWYV')

		if len(sequence) < 2:
			return {'success': False, 'error': 'Sequence too short'}

		self.protein_state = ProteinState()
		results = []

		for i in range(len(sequence) - 1):
			aa1 = sequence[i]
			aa2 = sequence[i + 1]

			# run battle
			result = self.engine.battle(aa1, aa2, position=i)
			results.append(result)

			# update protein state
			self.protein_state.chain.append(aa1)
			self.protein_state.total_strain += result.strain_added
			self.protein_state.stability_score += result.stability_change
			self.protein_state.bond_scores.append(
				result.aa1_damage_dealt + result.aa2_damage_dealt
			)
			self.protein_state.battle_results.append({
				'position': i,
				'pair': f"{aa1}-{aa2}",
				'winner': result.winner,
				'turns': result.total_turns,
				'strain': result.strain_added
			})
			self.protein_state.battles_fought += 1

			if verbose:
				print(f"\nBattle {i+1}/{len(sequence)-1}: {aa1} vs {aa2}")
				print(f"  Winner: {result.winner or 'Draw'}")
				print(f"  Turns: {result.total_turns}")

		# add final amino acid
		self.protein_state.chain.append(sequence[-1])

		return {
			'success': True,
			'sequence': sequence,
			'length': len(sequence),
			'battles': len(results),
			'protein_state': self.protein_state,
			'results': results,
			'summary': {
				'total_strain': self.protein_state.total_strain,
				'final_stability': self.protein_state.stability_score,
				'mean_bond_score': sum(self.protein_state.bond_scores) / len(self.protein_state.bond_scores) if self.protein_state.bond_scores else 0,
			}
		}
