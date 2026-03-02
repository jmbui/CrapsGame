# Architecture

This project separates the core game logic from the user interface. The rules engine is designed to be reused in other contexts (e.g., web UI or automated simulations).

## Modules

- `src/crapsgame/die.py`
  - `Die`: single die with configurable sides.

- `src/crapsgame/player.py`
  - `Player`: stores player name and bank balance, with methods to place bets and receive payouts.

- `src/crapsgame/board.py`
  - `Board`: rules engine for craps. Manages line bets, odds, come/don't come, place bets, and field bets.
  - Tracks the current phase (come-out vs. point) and the point number.

- `src/crapsgame/game.py`
  - `CrapsGame`: convenience wrapper that wires a `Player` to a `Board`.

- `src/crapsgame/cli.py`
  - CLI for interactive play. Shows available commands each turn and validates input.

- `play.py`
  - Entry point for running the game with the `src/` layout.

## Flow

1. Player places a line bet.
2. Board processes the come-out roll or point phase roll.
3. If a point is established, optional odds and other bets are allowed.
4. Bets are settled as rolls occur; the line bet ends the round.

## Extensibility

To add new bet types (e.g., hardways, horn, any seven), extend the `BetType` enum and add resolution logic in `Board`.
