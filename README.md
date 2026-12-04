# Tiny Checkers — 4 KB checkers engine

[![tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/rezandhik/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/rezandhik/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

Entry for make.fun `tiny-checkers-01-run-20261201`: the strongest checkers
engine (8x8 English draughts) in at most 4,096 bytes of Python.

Bounty page: https://make.fun/bounty/tiny-checkers-01-run-20261201

## How it plays

`main.py` is the whole engine (standard library only). It talks to the
env at `MAKEFUN_ENV_URL` (`/game`, `/move`, `/resign`) and plays up to
24 games against the house ladder. Inside: bitboard move generation
(compulsory captures, multi-jumps, crowning ends the move), alpha-beta
search with a transposition table, capture-only quiescence, killer and
history move ordering, and a material + piece-square evaluation. The
search runs to a fixed node budget per move — never to a clock — so
every trial replays move for move.

## Run it

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 main.py
```
