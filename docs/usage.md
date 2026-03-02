# Usage

## Playing the Game

Run the CLI from the project root:

```bash
uv run python play.py
```

### Commands

- `bet`: Place a bet.
- `roll`: Roll the dice.
- `quit`: Exit the game.

The CLI always shows available options at each prompt.

## Placing Bets

1. Start with a line bet (pass line or don't pass).
2. Once a point is established, you can add odds bets, come/don't come bets, place bets, and field bets.

### Notes

- You must place a line bet before rolling.
- All wagers are deducted from your balance immediately.
- Winnings are credited based on standard craps payouts.

## Running Tests

```bash
uv run python -m unittest discover -s tests
```
