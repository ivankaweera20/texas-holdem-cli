# Texas Hold'em Terminal Poker

A command-line Texas Hold'em poker game built for CICS 110, featuring persistent player profiles, full multi-street betting rounds, and CPU opponents.

## Features
- Complete hand flow across preflop, flop, turn, and river betting rounds
- Multiple CPU opponents with probability-based decision making
- Persistent player profiles (create, log in, delete) stored locally between sessions
- Stats tracking across sessions: hands played, win rate, raise/fold frequency, biggest pot won
- Input validation on every player action, with retry loops for invalid input
- Built-in test suite using assert statements

## How to run
```bash
python texas_holdem.py
```
No external dependencies — built entirely with Python's standard library (`random`, `json`, `os`).

## Technical notes
- Object-oriented design with a `Player` class to track per-player state (chips, hand, fold status)
- File I/O and JSON serialization for persistent stats across sessions
- Dictionary-based data modeling for player stats and profile lookups
- List comprehensions for deck construction and hand scoring
- Defensive input handling with custom validation loops
- Basic automated testing using assert statements, runnable from the main menu

## Known simplifications
- Hand evaluation uses high-card scoring only (no detection of pairs, straights, flushes, etc.) — a natural next step
- CPU decision-making is probability-based rather than strategic
- No side pots for all-in situations with uneven chip stacks

## Possible next steps
- Full poker hand ranking (pairs through straight flush)
- Side pot handling for all-in scenarios
- Web or GUI front end

---
Built for CICS 110, UMass Amherst
