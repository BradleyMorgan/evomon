# EVOMON

**Pokemon-style battles for amino acid interactions**

EVOMON models amino acid interactions as turn-based battles, making protein chemistry intuitive and engaging for learning and exploration. Each amino acid is represented as a "card" with stats derived from real physiochemical properties (AAindex database), and battles simulate the conformational negotiations that occur during protein folding.



https://github.com/user-attachments/assets/4d223c92-6149-41ab-bc12-e65466749e35



## Features

- **20 Amino Acid Cards** - Each with unique stats, types, abilities, and moves derived from biochemical data
- **Turn-Based Battle System** - Simulates pairwise residue interactions with type effectiveness
- **Sequence Evaluation** - Analyze full protein sequences bond-by-bond
- **Animated TUI Mode** - Watch battles unfold with a terminal UI (120-char width)
- **Multiple Environments** - Cytoplasm, membrane, extracellular, and more affect battle dynamics
- **Educational Deep-Dives** - Learn about hydrophobicity, charge interactions, and other concepts
- **Colored Molecular Structures** - ASCII art with element-based coloring

## Installation

```bash
# Clone the repository
git clone https://github.com/BradleyMorgan/evomon.git
cd evomon

# Install in development mode
pip install -e .

# Or run directly
python -m evomon
```

## Quick Start

```bash
# Start the interactive CLI
python -m evomon

# Available commands:
evomon> help              # Show all commands
evomon> card W            # View Tryptophan's card
evomon> battle W G        # Pairwise battle
evomon> battle MVLSPAD    # Sequence battle
evomon> watch MVLSPAD     # Animated TUI sequence battle
evomon> learn             # Educational topics
```

## Demo

```bash
# Run the automated demo (great for screen recordings)
python -m evomon.demo

# Options:
python -m evomon.demo --fast       # Quick preview
python -m evomon.demo --list       # List sections
python -m evomon.demo -s 2 4       # Run specific sections
```

**Note:** Demo requires 120-character terminal width for proper TUI display.

## Stats & Chemistry Mapping

| Stat | Derived From | Chemistry Basis |
|------|--------------|-----------------|
| HP | Molecular weight + volume | Larger residues have more "presence" |
| ATK | Reactivity indices | Chemical reactivity potential |
| DEF | Hydrophobicity (Kyte-Doolittle) | Hydrophobic = harder to displace |
| SPD | Flexibility (B-factors) | More flexible = faster conformational changes |
| CHG | Net charge at pH 7 | Electrostatic interactions |

## Type System

Amino acids have types (HYDROPHOBIC, POLAR, POSITIVE, NEGATIVE, AROMATIC, etc.) that affect battle effectiveness:

- **POLAR** is strong against **HYDROPHOBIC** (water disrupts hydrophobic packing)
- **POSITIVE** is strong against **NEGATIVE** (electrostatic attraction)
- **AROMATIC** resists **AROMATIC** (pi-stacking stabilization)

## Project Structure

```
evomon/
├── __init__.py      # Package initialization
├── cli.py           # Interactive command-line interface
├── schema.py        # Core data structures (AminoAcid, BattleResult, etc.)
├── engine.py        # Battle simulation engine
├── registry.py      # Amino acid database with AAindex-derived stats
├── display.py       # Terminal UI and display formatting
├── chemistry.py     # Chemistry interpretation layer
├── environments.py  # Battle environment definitions
├── structures.py    # ASCII molecular structure representations
├── references.py    # Educational content and citations
├── finery.py        # Visual styling (colors, icons, formatting)
└── demo.py          # Automated demonstration script
```

## Requirements

- Python 3.10+
- Terminal with Unicode support
- 120-character width for TUI mode (recommended)

## References

EVOMON uses data from:
- [AAindex](https://www.genome.jp/aaindex/) - Amino acid physiochemical property database
- Kyte-Doolittle hydrophobicity scale
- Standard biochemistry references (see `refs` command)

## Author

**Bradley Morgan** ([@BradleyMorgan](https://github.com/BradleyMorgan))

## Acknowledgements

Development assisted by [Claude](https://www.anthropic.com/claude) (Anthropic).

## License

MIT License - See LICENSE file for details.

## Contributing

Contributions welcome! Please feel free to submit issues and pull requests.
