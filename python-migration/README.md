# RAPTOR Python Migration

Python implementation of the RAPTOR Reliability Block Diagram (RBD) Simulation Framework.

## Overview

This is a Python port of the RAPTOR reliability analysis tool, originally developed in Modula-2 by ARINC Engineering Services. RAPTOR is used for aerospace/defense reliability engineering applications.

## Core Capabilities

- Reliability Block Diagram (RBD) modeling and simulation
- Failure Effects Analysis (FEA)
- Weak link analysis
- Cost analysis capabilities
- Phase-based mission analysis
- Availability plotting and reporting

## Installation

```bash
cd python-migration
pip install -e ".[dev]"
```

## Usage

```bash
# Load and simulate an RBD file
raptor load model.rbd
raptor simulate --stop-criteria 1000

# Run analysis
raptor analyze cost
raptor analyze weak-link
raptor analyze capacity

# Export results
raptor export output.rbd
raptor report summary
```

## Project Structure

```
python-migration/
├── raptor/
│   ├── models/      # Core data models (Node, Block, Link, etc.)
│   ├── engine/      # Simulation engine and state management
│   ├── io/          # File I/O (RBD file reader/writer)
│   ├── analysis/    # Cost, weak link, capacity analysis
│   ├── config/      # Configuration management
│   └── cli/         # Command-line interface
├── tests/           # Unit and integration tests
└── docs/            # Documentation and business rules
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
ruff check .

# Run type checking
mypy raptor
```

## License

See LICENSE file in the parent directory.
