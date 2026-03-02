# CrapsGame Overview

CrapsGame is a Python project that models and plays the casino dice game of craps. The project provides a reusable rules engine, a player/bank account model, and a simple command-line interface.

## Features

- Dice, player, and board domain objects.
- Full line bet rules (pass line, don't pass) with come-out and point phases.
- Odds bets for pass/don't pass and come/don't come.
- Come and don't come bets, including travel to points.
- Place bets on 4/5/6/8/9/10.
- Field bets with bonus payouts on 2 and 12.
- CLI for interactive play.
- Unit tests covering core rule paths.

## Project Layout

- `src/crapsgame/`: Game engine and CLI.
- `tests/`: Unit tests.
- `docs/`: Project documentation.

## Quick Start

1. Run the game:

   ```bash
   uv run python play.py
   ```

2. Run tests:

   ```bash
   uv run python -m unittest discover -s tests
   ```
