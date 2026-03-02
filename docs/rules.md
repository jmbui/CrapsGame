# Craps Rules Implemented

This project implements a simplified but faithful set of craps rules focused on common wagers.

## Line Bets

### Pass Line

- Come-out roll wins on 7 or 11.
- Come-out roll loses on 2, 3, or 12.
- Any other number establishes the point.
- After the point is set, rolling the point wins, rolling 7 loses.

### Don't Pass

- Come-out roll wins on 2 or 3.
- Come-out roll loses on 7 or 11.
- Come-out roll pushes on 12.
- Any other number establishes the point.
- After the point is set, rolling 7 wins, rolling the point loses.

## Odds Bets

### Pass / Come Odds

- Odds may be placed once a point is established.
- Payouts:
  - 4 or 10: 2 to 1
  - 5 or 9: 3 to 2
  - 6 or 8: 6 to 5

### Don't Pass / Don't Come Odds

- Odds may be placed once a point is established.
- Payouts:
  - 4 or 10: 1 to 2
  - 5 or 9: 2 to 3
  - 6 or 8: 5 to 6

## Come / Don't Come

Come and don't come bets are resolved like pass/don't pass bets, but after the point is established.

- On the next roll, a 7 or 11 wins for come, loses for don't come.
- A 2, 3, or 12 loses for come; 12 pushes for don't come.
- Any other number moves the bet to that point.
- Once on a point, the bet wins or loses in the same way as line bets.

## Place Bets

Place bets are allowed on 4, 5, 6, 8, 9, or 10.

- Win if that number is rolled before a 7.
- Payouts:
  - 4 or 10: 9 to 5
  - 5 or 9: 7 to 5
  - 6 or 8: 7 to 6

## Field Bets

Field bets are one-roll bets that win on 2, 3, 4, 9, 10, 11, or 12.

- 2 pays 2 to 1.
- 12 pays 3 to 1.
- 3, 4, 9, 10, 11 pay even money.
- 5, 6, 7, 8 lose.
