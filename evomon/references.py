"""evomon.references: authoritative sources and educational content

Provides provenance for all metrics, properties, and calculations.
Documents AAindex sources and biochemistry concepts for validation.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


# ═══════════════════════════════════════════════════════════════════════════
# PRIMARY DATA SOURCES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Citation:
	"""Academic citation for a data source"""
	key: str
	authors: str
	title: str
	journal: str
	year: int
	volume: str = ''
	pages: str = ''
	doi: str = ''
	url: str = ''

	def format_apa(self) -> str:
		"""Format as APA citation"""
		base = f"{self.authors} ({self.year}). {self.title}. {self.journal}"
		if self.volume:
			base += f", {self.volume}"
		if self.pages:
			base += f", {self.pages}"
		base += "."
		if self.doi:
			base += f" https://doi.org/{self.doi}"
		return base

	def format_short(self) -> str:
		"""Short format for inline reference"""
		first_author = self.authors.split(',')[0].split(' ')[-1]
		return f"{first_author} et al., {self.year}"


# Primary citations
CITATIONS = {
	'aaindex': Citation(
		key='aaindex',
		authors='Kawashima, S., Pokarowski, P., Pokarowska, M., Kolinski, A., Katayama, T., & Kanehisa, M.',
		title='AAindex: amino acid index database, progress report 2008',
		journal='Nucleic Acids Research',
		year=2008,
		volume='36(Database issue)',
		pages='D218-D223',
		doi='10.1093/nar/gkm998',
		url='https://www.genome.jp/aaindex/',
	),
	'aaindex_original': Citation(
		key='aaindex_original',
		authors='Nakai, K., Kidera, A., & Kanehisa, M.',
		title='Cluster analysis of amino acid indices for prediction of protein structure and function',
		journal='Protein Engineering',
		year=1988,
		volume='2(2)',
		pages='93-100',
		doi='10.1093/protein/2.2.93',
	),
	'kyte_doolittle': Citation(
		key='kyte_doolittle',
		authors='Kyte, J., & Doolittle, R. F.',
		title='A simple method for displaying the hydropathic character of a protein',
		journal='Journal of Molecular Biology',
		year=1982,
		volume='157(1)',
		pages='105-132',
		doi='10.1016/0022-2836(82)90515-0',
	),
	'zimmerman': Citation(
		key='zimmerman',
		authors='Zimmerman, J. M., Eliezer, N., & Simha, R.',
		title='The characterization of amino acid sequences in proteins by statistical methods',
		journal='Journal of Theoretical Biology',
		year=1968,
		volume='21(2)',
		pages='170-201',
		doi='10.1016/0022-5193(68)90069-6',
	),
	'levitt': Citation(
		key='levitt',
		authors='Levitt, M.',
		title='Conformational preferences of amino acids in globular proteins',
		journal='Biochemistry',
		year=1978,
		volume='17(20)',
		pages='4277-4285',
		doi='10.1021/bi00613a026',
	),
	'ramachandran': Citation(
		key='ramachandran',
		authors='Ramachandran, G. N., Ramakrishnan, C., & Sasisekharan, V.',
		title='Stereochemistry of polypeptide chain configurations',
		journal='Journal of Molecular Biology',
		year=1963,
		volume='7(1)',
		pages='95-99',
		doi='10.1016/S0022-2836(63)80023-6',
	),
	'anfisen': Citation(
		key='anfisen',
		authors='Anfinsen, C. B.',
		title='Principles that govern the folding of protein chains',
		journal='Science',
		year=1973,
		volume='181(4096)',
		pages='223-230',
		doi='10.1126/science.181.4096.223',
	),
}


# ═══════════════════════════════════════════════════════════════════════════
# AAINDEX PROPERTY MAPPINGS
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class AAIndexProperty:
	"""An AAindex property used in Evomon stat derivation"""
	index_id: str
	name: str
	description: str
	evomon_stat: str
	scaling_method: str
	citation_key: str
	values: Dict[str, float] = field(default_factory=dict)
	notes: str = ''


# Properties used for stat derivation
AAINDEX_MAPPINGS = {
	'hp': AAIndexProperty(
		index_id='ZIMJ680104',
		name='Molecular Volume',
		description=(
			'Molecular volume of amino acid side chains in cubic angstroms (Å³). '
			'Larger residues have more "mass" and can absorb more conformational '
			'stress before being dominated by neighbors.'
		),
		evomon_stat='HP (Health Points)',
		scaling_method='Linear scaling: HP = volume × 0.5 + 10, min=20',
		citation_key='zimmerman',
		values={
			'A': 88.6, 'R': 173.4, 'N': 114.1, 'D': 111.1, 'C': 108.5,
			'Q': 143.8, 'E': 138.4, 'G': 60.1, 'H': 153.2, 'I': 166.7,
			'L': 166.7, 'K': 168.6, 'M': 162.9, 'F': 189.9, 'P': 122.7,
			'S': 89.0, 'T': 116.1, 'W': 227.8, 'Y': 193.6, 'V': 140.0,
		},
		notes='Glycine has explicit floor of 20 HP despite smallest volume',
	),
	'defense': AAIndexProperty(
		index_id='KYTJ820101',
		name='Hydropathicity Index',
		description=(
			'The Kyte-Doolittle hydropathy scale measures amino acid hydrophobicity. '
			'Positive values indicate hydrophobic residues that prefer protein interior '
			'(defensive, buried position). Negative values indicate hydrophilic residues '
			'that prefer aqueous interface (exposed, reactive).'
		),
		evomon_stat='DEF (Defense)',
		scaling_method='Linear scaling: DEF = (hydropathy + 4.5) × 3, min=1',
		citation_key='kyte_doolittle',
		values={
			'A': 1.8, 'R': -4.5, 'N': -3.5, 'D': -3.5, 'C': 2.5,
			'Q': -3.5, 'E': -3.5, 'G': -0.4, 'H': -3.2, 'I': 4.5,
			'L': 3.8, 'K': -3.9, 'M': 1.9, 'F': 2.8, 'P': -1.6,
			'S': -0.8, 'T': -0.7, 'W': -0.9, 'Y': -1.3, 'V': 4.2,
		},
		notes='Most hydrophobic (Ile, Val, Leu) have highest defense',
	),
	'attack': AAIndexProperty(
		index_id='GRAR740102',
		name='Polarity',
		description=(
			'Grantham polarity scale measures the side chain polarity based on '
			'atomic composition and structure. Higher polarity indicates more '
			'reactive, chemically active residues capable of forming hydrogen bonds '
			'and participating in catalysis.'
		),
		evomon_stat='ATK (Attack)',
		scaling_method='Linear scaling: ATK = polarity × 0.8 + 2, min=3',
		citation_key='aaindex_original',
		values={
			'A': 8.1, 'R': 10.5, 'N': 11.6, 'D': 13.0, 'C': 5.5,
			'Q': 10.5, 'E': 12.3, 'G': 9.0, 'H': 10.4, 'I': 5.2,
			'L': 4.9, 'K': 11.3, 'M': 5.3, 'F': 5.8, 'P': 8.0,
			'S': 9.2, 'T': 8.6, 'W': 5.4, 'Y': 6.2, 'V': 5.9,
		},
		notes='Charged residues (D, E, K, R) have highest attack due to reactivity',
	),
	'speed': AAIndexProperty(
		index_id='LEVJ780101',
		name='Beta-turn Propensity',
		description=(
			'Levitt conformational preference for beta-turns. Higher values indicate '
			'residues frequently found in turns and loops—flexible regions that allow '
			'rapid conformational changes. Lower values indicate helix/sheet preference—'
			'more rigid, slower to reorient.'
		),
		evomon_stat='SPD (Speed)',
		scaling_method='Linear scaling: SPD = propensity × 8 + 2, min=1',
		citation_key='levitt',
		values={
			'A': 0.66, 'R': 0.95, 'N': 1.56, 'D': 1.46, 'C': 1.19,
			'Q': 0.98, 'E': 0.74, 'G': 1.56, 'H': 0.95, 'I': 0.47,
			'L': 0.59, 'K': 1.01, 'M': 0.60, 'F': 0.60, 'P': 1.52,
			'S': 1.43, 'T': 0.96, 'W': 0.96, 'Y': 1.14, 'V': 0.50,
		},
		notes='Glycine has highest speed due to extreme flexibility (no side chain)',
	),
	'charge': AAIndexProperty(
		index_id='ZIMJ680103',
		name='Isoelectric Point',
		description=(
			'The pH at which the amino acid has zero net charge. Deviation from '
			'neutral pH 7 indicates permanent charge: basic residues (pI > 7) are '
			'positively charged at physiological pH, acidic residues (pI < 7) are '
			'negatively charged.'
		),
		evomon_stat='CHG (Charge)',
		scaling_method='CHG = (pI - 6.0) × 2 for basic, (pI - 6.0) × 1.5 for acidic',
		citation_key='zimmerman',
		values={
			'A': 6.0, 'R': 10.8, 'N': 5.4, 'D': 2.8, 'C': 5.1,
			'Q': 5.7, 'E': 3.2, 'G': 6.0, 'H': 7.6, 'I': 6.0,
			'L': 6.0, 'K': 9.7, 'M': 5.7, 'F': 5.5, 'P': 6.3,
			'S': 5.7, 'T': 5.6, 'W': 5.9, 'Y': 5.7, 'V': 6.0,
		},
		notes='Only R, K, H (basic) and D, E (acidic) have significant charge',
	),
}


# ═══════════════════════════════════════════════════════════════════════════
# EDUCATIONAL CONTENT: BIOCHEMISTRY CONCEPTS
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Concept:
	"""An educational biochemistry concept"""
	name: str
	category: str
	brief: str           # 1-2 sentence summary
	detailed: str        # full explanation
	evomon_mapping: str  # how it maps to game mechanics
	see_also: List[str] = field(default_factory=list)
	citations: List[str] = field(default_factory=list)
	uris: List[str] = field(default_factory=list)  # authoritative external URIs


CONCEPTS = {
	# === PROTEIN STRUCTURE ===
	'peptide_bond': Concept(
		name='Peptide Bond',
		category='Protein Structure',
		brief=(
			'The covalent bond linking amino acids in proteins. Forms between '
			'the carboxyl group of one amino acid and the amino group of the next.'
		),
		detailed=(
			'Peptide bonds form through a condensation reaction, releasing water. '
			'The bond has partial double-bond character due to resonance, making it '
			'planar and restricting rotation. This planarity constrains protein '
			'backbone geometry to specific allowed regions (Ramachandran plot). '
			'The peptide bond itself is extremely stable—proteins are not easily '
			'broken apart once formed.'
		),
		evomon_mapping=(
			'In EVOMON, the peptide bond is implicit—every adjacent pair of amino '
			'acids IS bonded. The "battle" simulates how their side chains interact '
			'GIVEN that the backbone bond exists. Peptide bonds do not break during '
			'battles; we are modeling side chain conformational competition.'
		),
		see_also=['phi_psi_angles', 'backbone', 'ramachandran'],
		citations=['ramachandran'],
		uris=[
			'https://www.ncbi.nlm.nih.gov/books/NBK22364/',
			'https://pdb101.rcsb.org/learn/guide-to-understanding-pdb-data/primary-structures',
		],
	),
	'phi_psi_angles': Concept(
		name='Phi (φ) and Psi (ψ) Angles',
		category='Protein Structure',
		brief=(
			'The two dihedral angles that define backbone conformation. φ rotates '
			'around N-Cα bond; ψ rotates around Cα-C bond.'
		),
		detailed=(
			'Each amino acid residue (except terminal ones) has two rotatable bonds '
			'in the backbone. The phi angle (φ) is the rotation around the N-Cα bond; '
			'the psi angle (ψ) is around the Cα-C bond. These angles determine local '
			'backbone shape. Not all combinations are allowed—steric clashes between '
			'atoms restrict accessible conformations. Glycine has the most freedom '
			'(no side chain), while Proline is most restricted (cyclic side chain '
			'constrains φ to ~-60°).'
		),
		evomon_mapping=(
			'When a residue "wins" a battle in EVOMON, it means that residue\'s preferred '
			'φ/ψ angles dominate the local backbone geometry. Proline always wins '
			'because it physically locks the backbone. Glycine often loses because '
			'it can adapt to any geometry the neighbor prefers.'
		),
		see_also=['ramachandran', 'secondary_structure'],
		citations=['ramachandran', 'levitt'],
		uris=[
			'https://proteopedia.org/wiki/index.php/Ramachandran_plot',
			'https://pdb101.rcsb.org/learn/guide-to-understanding-pdb-data/dealing-with-coordinates',
		],
	),
	'ramachandran': Concept(
		name='Ramachandran Plot',
		category='Protein Structure',
		brief=(
			'A plot of φ vs ψ angles showing allowed backbone conformations. '
			'Most residues cluster in specific regions (α-helix, β-sheet).'
		),
		detailed=(
			'G.N. Ramachandran showed that steric clashes restrict backbone angles '
			'to specific allowed regions. The main clusters are: α-helix region '
			'(φ ≈ -60°, ψ ≈ -45°), β-sheet region (φ ≈ -120°, ψ ≈ +120°), and '
			'left-handed helix region (positive φ, usually only Glycine). Each '
			'amino acid type has its own allowed regions based on side chain size. '
			'Proline has the most restricted plot; Glycine has the largest allowed region.'
		),
		evomon_mapping=(
			'The Ramachandran plot explains why some EVOMON amino acid pairs have high strain '
			'(their preferred regions don\'t overlap) while others equilibrate quickly '
			'(similar preferences). Battle "turns" represent iterations through '
			'conformational space searching for compatible φ/ψ combinations.'
		),
		see_also=['phi_psi_angles', 'conformational_strain'],
		citations=['ramachandran'],
		uris=[
			'https://proteopedia.org/wiki/index.php/Ramachandran_plot',
			'https://www.ncbi.nlm.nih.gov/pmc/articles/PMC1186895/',
		],
	),
	'secondary_structure': Concept(
		name='Secondary Structure',
		category='Protein Structure',
		brief=(
			'Local folding patterns stabilized by backbone hydrogen bonds: '
			'α-helices, β-sheets, turns, and loops.'
		),
		detailed=(
			'Secondary structure arises from hydrogen bonds between backbone C=O '
			'and N-H groups. α-helices form when residues i and i+4 hydrogen bond, '
			'creating a right-handed spiral (3.6 residues per turn). β-sheets form '
			'when distant backbone segments align side-by-side. Turns connect '
			'secondary elements and often contain Glycine (flexible) or Proline '
			'(kink-inducing). Different amino acids have strong preferences for '
			'different secondary structures.'
		),
		evomon_mapping=(
			'EVOMON types partially reflect secondary structure preferences: '
			'RIGID (Proline) breaks helices and induces turns. FLEXIBLE (Glycine) '
			'adapts to any secondary structure. The "structure_break" ability '
			'models Proline\'s helix-breaking effect.'
		),
		see_also=['alpha_helix', 'beta_sheet'],
		citations=['levitt', 'ramachandran'],
		uris=[
			'https://pdb101.rcsb.org/learn/guide-to-understanding-pdb-data/protein-secondary-structures',
			'https://www.ncbi.nlm.nih.gov/books/NBK22580/',
		],
	),

	# === AMINO ACID PROPERTIES ===
	'hydrophobicity': Concept(
		name='Hydrophobicity',
		category='Amino Acid Properties',
		brief=(
			'The tendency of a molecule to avoid water. Hydrophobic amino acids '
			'cluster in protein interiors; hydrophilic ones prefer the surface.'
		),
		detailed=(
			'Hydrophobicity is driven by entropy—water molecules must order around '
			'nonpolar surfaces, which is thermodynamically unfavorable. Hydrophobic '
			'residues (Leu, Ile, Val, Phe, Trp, Met, Ala) avoid water by burying in '
			'protein cores or membrane interiors. This "hydrophobic effect" is the '
			'primary driving force for protein folding. The Kyte-Doolittle scale '
			'quantifies hydrophobicity from +4.5 (most hydrophobic, Ile) to -4.5 '
			'(most hydrophilic, Arg).'
		),
		evomon_mapping=(
			'In EVOMON, hydrophobicity → DEFENSE stat. Buried, hydrophobic residues are '
			'"defended" from the aqueous environment. In membrane environments, '
			'HYDROPHOBIC types get damage bonuses (they\'re in their element). '
			'In aqueous cytoplasm, they\'re neutral.'
		),
		see_also=['hydrophobic_effect', 'protein_folding'],
		citations=['kyte_doolittle', 'anfisen'],
		uris=[
			'https://www.genome.jp/entry/aaindex:KYTJ820101',
			'https://www.ncbi.nlm.nih.gov/books/NBK22582/',
		],
	),
	'polarity': Concept(
		name='Polarity',
		category='Amino Acid Properties',
		brief=(
			'Uneven charge distribution creating partial positive/negative regions. '
			'Polar residues form hydrogen bonds and interact electrostatically.'
		),
		detailed=(
			'Polarity arises from electronegativity differences between atoms. '
			'Polar amino acids have electronegative atoms (O, N) in their side chains '
			'that create partial charges. These can form hydrogen bonds (O-H...O, N-H...O) '
			'and participate in catalysis. Serine, Threonine, Asparagine, Glutamine, '
			'Tyrosine, and Cysteine are polar uncharged. Polar residues are often found '
			'at active sites where they participate in chemical reactions.'
		),
		evomon_mapping=(
			'In EVOMON, polarity → ATTACK stat. Polar residues are "reactive"—they can form '
			'and break bonds, participate in catalysis, and affect neighbors. '
			'The "Polar Strike" move represents hydrogen bonding attempts.'
		),
		see_also=['hydrogen_bond', 'charge'],
		citations=['aaindex_original'],
		uris=[
			'https://www.genome.jp/aaindex/',
			'https://www.ncbi.nlm.nih.gov/books/NBK22572/',
		],
	),
	'charge': Concept(
		name='Amino Acid Charge',
		category='Amino Acid Properties',
		brief=(
			'Net electrical charge at physiological pH (~7.4). Positive: Lys, Arg, His. '
			'Negative: Asp, Glu. Others are neutral.'
		),
		detailed=(
			'Charge depends on side chain pKa relative to environmental pH. At pH 7.4: '
			'Lysine (pKa 10.5) and Arginine (pKa 12.5) are fully protonated (+1). '
			'Histidine (pKa 6.0) is partially charged (~10% protonated). '
			'Aspartate (pKa 3.9) and Glutamate (pKa 4.3) are fully deprotonated (-1). '
			'Salt bridges form between oppositely charged residues (Lys-Asp, Arg-Glu), '
			'providing ~1-5 kcal/mol stabilization depending on environment.'
		),
		evomon_mapping=(
			'In EVOMON, charge → CHG stat and type effectiveness. POSITIVE vs NEGATIVE has '
			'1.8x multiplier (strong attraction = strong interaction). Same-charge '
			'types have 0.5x multiplier (electrostatic repulsion). pH environment '
			'affects charged residues: acidic pH weakens NEGATIVE types (protonated), '
			'basic pH weakens POSITIVE types (deprotonated).'
		),
		see_also=['salt_bridge', 'isoelectric_point', 'ph_effects'],
		citations=['zimmerman'],
		uris=[
			'https://www.genome.jp/entry/aaindex:ZIMJ680103',
			'https://www.ncbi.nlm.nih.gov/books/NBK22567/',
		],
	),
	'aromaticity': Concept(
		name='Aromaticity',
		category='Amino Acid Properties',
		brief=(
			'Planar ring systems with delocalized π electrons. Found in Phe, Tyr, Trp, '
			'and His. Enable π-stacking and cation-π interactions.'
		),
		detailed=(
			'Aromatic rings contain conjugated double bonds with electrons delocalized '
			'across the ring. This creates: (1) π-stacking—face-to-face or edge-to-face '
			'interactions between rings (~1-3 kcal/mol each), (2) cation-π interactions—'
			'positive charges attracted to the electron-rich π cloud (~1-5 kcal/mol), '
			'(3) UV absorption—Trp absorbs at 280nm (used for protein quantification). '
			'Tryptophan has the largest aromatic system (indole); phenylalanine has '
			'a simple benzene ring; tyrosine adds a hydroxyl (can hydrogen bond).'
		),
		evomon_mapping=(
			'In EVOMON, AROMATIC type with 1.4x self-multiplier models π-stacking. "Ring Slam" '
			'move represents aromatic interactions. "Pi Stack" ability gives defense '
			'vs other aromatics. POSITIVE vs AROMATIC has 1.2x (cation-π). '
			'UV Absorption ability on Trp restores HP/energy.'
		),
		see_also=['pi_stacking', 'cation_pi'],
		citations=['levitt'],
		uris=[
			'https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2782586/',
			'https://pdb101.rcsb.org/learn/guide-to-understanding-pdb-data/small-molecule-ligands',
		],
	),

	# === PROTEIN STABILITY ===
	'protein_folding': Concept(
		name='Protein Folding',
		category='Protein Stability',
		brief=(
			'The process by which a linear amino acid chain adopts its functional '
			'3D structure. Driven by the hydrophobic effect and intramolecular interactions.'
		),
		detailed=(
			'Anfinsen\'s dogma states that the amino acid sequence determines native '
			'structure—the sequence contains all information needed for folding. '
			'Folding is thermodynamically driven: the native state has lowest free '
			'energy (ΔG < 0). Key forces include: (1) hydrophobic effect (burial of '
			'nonpolar residues), (2) hydrogen bonding (backbone and side chain), '
			'(3) van der Waals forces (close packing), (4) electrostatics (salt bridges), '
			'(5) disulfide bonds (covalent crosslinks). Misfolded proteins can aggregate, '
			'causing diseases like Alzheimer\'s and Parkinson\'s.'
		),
		evomon_mapping=(
			'The entire EVOMON simulation models folding favorability. Cumulative '
			'stability score estimates ΔG of folding. Positive = favorable folding. '
			'Negative = aggregation-prone. The "battle" metaphor represents pairwise '
			'interactions summing to overall stability.'
		),
		see_also=['thermodynamic_stability', 'conformational_strain'],
		citations=['anfisen'],
		uris=[
			'https://www.ncbi.nlm.nih.gov/books/NBK26830/',
			'https://pdb101.rcsb.org/learn/guide-to-understanding-pdb-data/protein-structure',
		],
	),
	'conformational_strain': Concept(
		name='Conformational Strain',
		category='Protein Stability',
		brief=(
			'Energetic penalty when atoms are forced into unfavorable arrangements. '
			'Includes bond angle strain, steric clashes, and torsional strain.'
		),
		detailed=(
			'Strain occurs when: (1) bond angles deviate from ideal geometry '
			'(sp3 = 109.5°), (2) atoms approach closer than van der Waals radii '
			'(steric clashes), (3) dihedral angles adopt eclipsed conformations. '
			'In proteins, strain often localizes at turns and loops where the backbone '
			'must change direction. Some strain is tolerable if compensated by '
			'favorable interactions elsewhere. Excessive strain destabilizes the '
			'protein or prevents proper folding.'
		),
		evomon_mapping=(
			'"Strain" in EVOMON accumulates when adjacent residues have conflicting '
			'conformational preferences. High strain = unfavorable interaction. '
			'Per-bond strain averages below 3 suggest compatible pairs; above 6 '
			'indicates significant conformational conflict.'
		),
		see_also=['phi_psi_angles', 'steric_clash'],
		citations=['ramachandran'],
		uris=[
			'https://proteopedia.org/wiki/index.php/Steric_clashes',
			'https://www.ncbi.nlm.nih.gov/pmc/articles/PMC1186895/',
		],
	),
	'disulfide_bond': Concept(
		name='Disulfide Bond',
		category='Protein Stability',
		brief=(
			'Covalent bond between two cysteine residues (Cys-S-S-Cys). Provides '
			'significant structural stability (~2-5 kcal/mol).'
		),
		detailed=(
			'Disulfide bonds form through oxidation of two cysteine thiol groups '
			'(-SH + HS- → -S-S-). They require an oxidizing environment (endoplasmic '
			'reticulum, extracellular space). Disulfides constrain protein topology—'
			'they must form between residues that can approach to ~2Å. Breaking them '
			'(by reduction) often unfolds proteins. Many secreted and extracellular '
			'proteins rely on disulfides for stability (antibodies, insulin, keratin).'
		),
		evomon_mapping=(
			'The EVOMON "Disulfide Link" ability models Cys-Cys crosslinks. Can only activate '
			'vs another Cysteine. Provides stability bonus but costs energy. '
			'In "oxidizing" environment, disulfide formation is enhanced; '
			'in "reducing" environment, existing bonds can break.'
		),
		see_also=['cysteine', 'oxidizing_environment'],
		citations=['anfisen'],
		uris=[
			'https://www.uniprot.org/help/disulfid',
			'https://www.ncbi.nlm.nih.gov/books/NBK22529/',
		],
	),

	# === ENVIRONMENTAL EFFECTS ===
	'ph_effects': Concept(
		name='pH Effects on Proteins',
		category='Environmental Factors',
		brief=(
			'pH determines protonation state of ionizable groups. Extreme pH can '
			'denature proteins by disrupting charge-based interactions.'
		),
		detailed=(
			'At low pH (acidic): carboxyl groups protonate (Asp, Glu lose charge), '
			'histidine gains positive charge. At high pH (basic): amino groups '
			'deprotonate (Lys, Arg lose charge), tyrosine/cysteine ionize. '
			'pH affects: (1) enzyme activity (optimal pH for catalysis), '
			'(2) protein solubility (isoelectric precipitation), (3) stability '
			'(salt bridges disrupted at extreme pH). Physiological pH is ~7.4, '
			'but lysosomes are pH 4.5, stomach is pH 1-2.'
		),
		evomon_mapping=(
			'In EVOMON, environment pH modifies charged residue effectiveness. Acidic (pH 4.5) '
			'weakens NEGATIVE types, boosts POSITIVE (Histidine charged). Basic (pH 9) '
			'weakens POSITIVE, boosts NEGATIVE. "pH Shift" ability models Histidine\'s '
			'proton shuttle capability.'
		),
		see_also=['charge', 'histidine', 'isoelectric_point'],
		citations=['zimmerman'],
		uris=[
			'https://www.ncbi.nlm.nih.gov/books/NBK22594/',
			'https://www.genome.jp/entry/aaindex:ZIMJ680103',
		],
	),
	'temperature_effects': Concept(
		name='Temperature Effects on Proteins',
		category='Environmental Factors',
		brief=(
			'Temperature affects protein dynamics and stability. High temperature '
			'causes denaturation; low temperature reduces flexibility.'
		),
		detailed=(
			'Temperature determines conformational dynamics. At higher T: increased '
			'motion can overcome activation barriers but also disrupts weak interactions '
			'(H-bonds, hydrophobic contacts). Most mesophilic proteins denature above '
			'50-60°C. Thermophilic proteins (from hot springs organisms) have enhanced '
			'hydrophobic cores and more salt bridges. At low T: reduced dynamics can '
			'impair function, but some proteins remain stable (cryoprotected).'
		),
		evomon_mapping=(
			'In EVOMON, "Thermal" environment (77°C) applies damage-over-time and boosts RIGID '
			'types (Pro is thermostable). "Cold" environment (4°C) slows everyone '
			'(speed debuff) but FLEXIBLE types adapt better.'
		),
		see_also=['protein_folding', 'denaturation'],
		citations=['anfisen'],
		uris=[
			'https://www.ncbi.nlm.nih.gov/books/NBK21154/',
			'https://pdb101.rcsb.org/learn/structural-biology-highlights/thermostable-proteins',
		],
	),
	'membrane_environment': Concept(
		name='Membrane Environment',
		category='Environmental Factors',
		brief=(
			'Lipid bilayers provide hydrophobic interior where nonpolar residues '
			'are favored. Integral membrane proteins have hydrophobic transmembrane domains.'
		),
		detailed=(
			'Cell membranes are lipid bilayers with ~30Å hydrophobic core. Membrane '
			'proteins must match this: transmembrane helices have ~20 hydrophobic '
			'residues. Charged/polar residues in membrane interiors are energetically '
			'very costly (~10-20 kcal/mol penalty). Aromatic residues (Trp, Tyr) often '
			'position at membrane interfaces (amphipathic anchoring). The "positive-inside '
			'rule" notes that basic residues preferentially face the cytoplasm.'
		),
		evomon_mapping=(
			'In EVOMON, "Membrane" environment strongly boosts HYDROPHOBIC types (+40%) and '
			'penalizes POLAR/CHARGED types (-30 to -40%). Aromatic residues also '
			'get bonuses. This models the thermodynamic reality of membrane protein '
			'energetics.'
		),
		see_also=['hydrophobicity', 'aromaticity'],
		citations=['kyte_doolittle'],
		uris=[
			'https://opm.phar.umich.edu/',
			'https://www.ncbi.nlm.nih.gov/books/NBK26871/',
		],
	),
}


# ═══════════════════════════════════════════════════════════════════════════
# TYPE EFFECTIVENESS RATIONALE
# ═══════════════════════════════════════════════════════════════════════════

TYPE_EFFECTIVENESS_RATIONALE = {
	('POLAR', 'HYDROPHOBIC'): {
		'multiplier': 1.5,
		'rationale': (
			'Water molecules compete with hydrophobic surfaces. Polar residues '
			'can "invade" hydrophobic clusters by introducing water, disrupting '
			'van der Waals packing.'
		),
		'biochemistry': 'Hydration shell disruption',
	},
	('HYDROPHOBIC', 'POLAR'): {
		'multiplier': 0.7,
		'rationale': (
			'Hydrophobic residues are repelled from polar/aqueous interfaces. '
			'They cannot effectively interact with hydrated polar groups.'
		),
		'biochemistry': 'Hydrophobic exclusion from aqueous phase',
	},
	('HYDROPHOBIC', 'HYDROPHOBIC'): {
		'multiplier': 1.2,
		'rationale': (
			'Like attracts like—hydrophobic residues cluster together to '
			'minimize water exposure. Strong van der Waals contacts form.'
		),
		'biochemistry': 'Hydrophobic effect / van der Waals clustering',
	},
	('HYDROPHOBIC', 'AROMATIC'): {
		'multiplier': 1.3,
		'rationale': (
			'Aromatic rings are hydrophobic and can form CH-π interactions with '
			'aliphatic chains. Favorable packing in protein cores.'
		),
		'biochemistry': 'CH-π interactions',
	},
	('POSITIVE', 'NEGATIVE'): {
		'multiplier': 1.8,
		'rationale': (
			'Opposite charges attract strongly (Coulomb\'s law). Salt bridges '
			'between Lys/Arg and Asp/Glu are among the strongest interactions '
			'in proteins (~1-5 kcal/mol in low dielectric).'
		),
		'biochemistry': 'Electrostatic attraction / salt bridge',
	},
	('POSITIVE', 'POSITIVE'): {
		'multiplier': 0.5,
		'rationale': (
			'Like charges repel (Coulomb\'s law). Adjacent positive charges '
			'destabilize structure unless screened by anions or water.'
		),
		'biochemistry': 'Electrostatic repulsion',
	},
	('NEGATIVE', 'NEGATIVE'): {
		'multiplier': 0.5,
		'rationale': (
			'Like charges repel. Carboxyl groups repel each other unless '
			'bridged by divalent cations (Ca²⁺, Mg²⁺).'
		),
		'biochemistry': 'Electrostatic repulsion',
	},
	('POSITIVE', 'AROMATIC'): {
		'multiplier': 1.2,
		'rationale': (
			'Cation-π interaction: positive charges are attracted to the '
			'electron-rich π cloud of aromatic rings. Common in enzyme active sites.'
		),
		'biochemistry': 'Cation-π interaction',
	},
	('AROMATIC', 'AROMATIC'): {
		'multiplier': 1.4,
		'rationale': (
			'π-π stacking: aromatic rings stack face-to-face or edge-to-face. '
			'Stabilizes protein structure and common in DNA binding.'
		),
		'biochemistry': 'π-π stacking',
	},
	('TINY', 'RIGID'): {
		'multiplier': 1.3,
		'rationale': (
			'Small residues (Gly, Ala, Ser) can fit into tight spaces around '
			'rigid residues. Glycine\'s flexibility allows accommodation.'
		),
		'biochemistry': 'Steric complementarity',
	},
	('RIGID', 'FLEXIBLE'): {
		'multiplier': 0.8,
		'rationale': (
			'Proline\'s rigid ring restricts backbone movement. Glycine\'s '
			'extreme flexibility means it simply adapts—no direct conflict.'
		),
		'biochemistry': 'Conformational complementarity',
	},
}


# ═══════════════════════════════════════════════════════════════════════════
# LOOKUP FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def get_citation(key: str) -> Optional[Citation]:
	"""Get citation by key"""
	return CITATIONS.get(key)


def get_concept(name: str) -> Optional[Concept]:
	"""Get concept by name (case-insensitive)"""
	name_lower = name.lower().replace(' ', '_').replace('-', '_')
	return CONCEPTS.get(name_lower)


def get_property_info(stat: str) -> Optional[AAIndexProperty]:
	"""Get AAindex property info for a stat"""
	return AAINDEX_MAPPINGS.get(stat.lower())


def list_concepts(category: str = None) -> List[str]:
	"""List all concepts, optionally filtered by category"""
	if category:
		return [k for k, v in CONCEPTS.items() if v.category.lower() == category.lower()]
	return list(CONCEPTS.keys())


def list_citations() -> List[str]:
	"""List all citation keys"""
	return list(CITATIONS.keys())


def get_type_rationale(type1: str, type2: str) -> Optional[dict]:
	"""Get rationale for type effectiveness"""
	key = (type1.upper(), type2.upper())
	return TYPE_EFFECTIVENESS_RATIONALE.get(key)


def format_provenance_for_stat(stat: str) -> str:
	"""Format complete provenance information for a stat"""
	prop = AAINDEX_MAPPINGS.get(stat.lower())
	if not prop:
		return f"Unknown stat: {stat}"

	citation = CITATIONS.get(prop.citation_key, None)
	cite_str = citation.format_short() if citation else "Unknown source"

	lines = [
		f"═══ {prop.evomon_stat} ═══",
		f"",
		f"AAindex ID: {prop.index_id}",
		f"Property: {prop.name}",
		f"",
		f"Description:",
		f"  {prop.description}",
		f"",
		f"Scaling: {prop.scaling_method}",
		f"",
		f"Source: {cite_str}",
	]

	if prop.notes:
		lines.extend([f"", f"Note: {prop.notes}"])

	return '\n'.join(lines)


def format_all_citations() -> str:
	"""Format all citations in APA style"""
	lines = ["═══ REFERENCES ═══", ""]
	for key, cite in sorted(CITATIONS.items()):
		lines.append(f"[{key}]")
		lines.append(f"  {cite.format_apa()}")
		lines.append("")
	return '\n'.join(lines)
