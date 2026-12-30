# Card game playtests

Simulators for the four games on [/card-game/](https://kalinflash.com/spaceflight/card-game/)
*(Kalin, 2026-12-22: "double check that the four will legitimately work as games")*. Each
one plays a game thousands of times with computer players that follow the rules exactly, so
a rule can be checked before anyone prints a card: can the game be won, can it be lost, does
it ever jam, and what do the hand sizes and limits do to the odds.

They show that a game works. They can't show that it's fun. No people have played these
games yet.

## Running them

They need Node (any recent version) and the deck as JSON, which the site's own data writes:

    python3 scripts/card_game.py --export-deck build/card-game-deck.json
    node scripts/card_game_playtest/two_directions.js  [games per line, default 4000]
    node scripts/card_game_playtest/launch_schedule.js [default 600]
    node scripts/card_game_playtest/programs.js        [default 2000]
    node scripts/card_game_playtest/telemetry.js       [default 400]

The `*_screen_check.js` files are different: each checks that a game on a screen
(`/card-game/<game>/play/`) keeps the printed rules, by the rules page's own examples, rule by
rule, with random games, and by replaying that game's playtest move by move. How they work and
how to run them is at the top of `screen_check.js`.

Each takes under 20 seconds at its default. The shuffles are seeded, so the same deck gives
the same numbers. `DECK=path/to/deck.json` points at another deck.

**Rerun them after changing a rule, a hand size or a limit**, and after a deck change that
moves memorial cards or changes how suits are spread, then update the "How this game was
checked" tables in `data/card-game/games.yaml`. A swap of one card for another of the same
suit and about the same date won't move the numbers.

## What the computer players do

Sensible, unimaginative play. Where the real game allows talk, the bots get a crude version
of it or none, so a table of people should do at least as well.

| Game | The bots | What they can't do |
|---|---|---|
| Two Directions | Play the cheapest card first, play pairs ten apart as a jump, hold a memorial card for last, and avoid a pile a teammate "asked" them to leave alone | Plan more than one card ahead |
| Launch Schedule | Score every move by how hard it leaves the rest of the grid to fill (for each empty window, how many unseen cards still fit), look one step ahead when rescheduling, scrub the least useful card | Talk at all |
| Programs | Take the proposal worth most to the team, leave a card a teammate can use at once, hand off a card that sits next to a neighbour in another hand | Take a memorial card just to end a stand-down |
| Telemetry | Launch what they know is safe, take a risk when the odds are good, choose the telemetry that makes a teammate's best card safe, archive the card least likely to matter | Use conventions ("a hint about your newest card means play it"), which is how people get good at this kind of game |

## Results, 2026-12-22 (deck version 1)

### Two Directions

```
Two Directions: 3000 games per line

standard
  1 player, hand 11                all 100 played  42.4%   9 or fewer left  85.2%   mean left   4.2   turns 41
  2 players, hand 9                all 100 played  50.8%   9 or fewer left  95.4%   mean left   2.1   turns 47
  3 players, hand 8                all 100 played  42.3%   9 or fewer left  95.5%   mean left   2.5   turns 50
  4 players, hand 8                all 100 played  45.4%   9 or fewer left  97.0%   mean left   2.0   turns 54
  5 players, hand 8                all 100 played  42.2%   9 or fewer left  96.4%   mean left   2.4   turns 57
  6 players, hand 8                all 100 played  37.3%   9 or fewer left  95.2%   mean left   2.7   turns 60

harder (one card fewer)
  1 player, hand 10                all 100 played  22.0%   9 or fewer left  67.0%   mean left   8.3   turns 40
  2 players, hand 8                all 100 played  25.7%   9 or fewer left  80.1%   mean left   5.8   turns 45
  3 players, hand 7                all 100 played  18.9%   9 or fewer left  78.1%   mean left   6.3   turns 48
  4 players, hand 7                all 100 played  24.4%   9 or fewer left  88.4%   mean left   4.3   turns 52
  5 players, hand 7                all 100 played  25.0%   9 or fewer left  89.0%   mean left   4.1   turns 55
  6 players, hand 7                all 100 played  23.3%   9 or fewer left  88.2%   mean left   4.3   turns 57

hardest (two fewer)
  1 player, hand 9                 all 100 played   7.1%   9 or fewer left  36.9%   mean left  15.5   turns 37
  2 players, hand 7                all 100 played   6.9%   9 or fewer left  45.7%   mean left  14.0   turns 41
  3 players, hand 6                all 100 played   2.8%   9 or fewer left  34.8%   mean left  17.5   turns 40
  4 players, hand 6                all 100 played   7.5%   9 or fewer left  55.2%   mean left  11.3   turns 46
  5 players, hand 6                all 100 played   7.9%   9 or fewer left  61.3%   mean left   9.4   turns 50
  6 players, hand 6                all 100 played   8.7%   9 or fewer left  63.7%   mean left   8.7   turns 52

what the rules are worth (4 players, standard hand)
  as written                       all 100 played  45.4%   9 or fewer left  97.0%   mean left   2.0   turns 54
  no memorial rule                 all 100 played  48.5%   9 or fewer left  98.1%   mean left   1.8   turns 52
  stand-down, still two cards      all 100 played  40.9%   9 or fewer left  96.1%   mean left   2.4   turns 52
  no ten-jump                      all 100 played   0.1%   9 or fewer left  29.6%   mean left  13.7   turns 46
  no table talk                    all 100 played  35.3%   9 or fewer left  94.7%   mean left   2.9   turns 53
```

The game this one comes from (Steffen Benndorf's *The Game*) uses hands of 8, 7 and 6 and
has no memorial rule. The stand-down makes play harder, so the hands here are bigger, and
the turn after a memorial card needs only one card.

### Launch Schedule

```
Launch Schedule: 500 games per line

standard (the fifth debris ends it)
  1 player, hand 3                 win  49.8%   debris when won 2.4   turns 30   reschedules 3.3
  2 players, hand 3                win  63.6%   debris when won 2.0   turns 30   reschedules 3.1
  3 players, hand 2                win  48.8%   debris when won 2.5   turns 30   reschedules 3.6
  4 players, hand 2                win  48.4%   debris when won 2.4   turns 30   reschedules 3.5
  5 players, hand 2                win  51.2%   debris when won 2.4   turns 30   reschedules 3.5
  6 players, hand 2                win  55.0%   debris when won 2.3   turns 30   reschedules 3.3

easier (the seventh)
  1 player, hand 3                 win  63.2%   debris when won 3.5   turns 32   reschedules 3.3
  2 players, hand 3                win  75.4%   debris when won 2.8   turns 31   reschedules 3.2
  3 players, hand 2                win  61.2%   debris when won 3.5   turns 32   reschedules 3.6
  4 players, hand 2                win  68.8%   debris when won 3.6   turns 32   reschedules 3.6
  5 players, hand 2                win  68.2%   debris when won 3.4   turns 32   reschedules 3.5
  6 players, hand 2                win  72.2%   debris when won 3.3   turns 32   reschedules 3.5

harder (the third)
  1 player, hand 3                 win  32.6%   debris when won 1.2   turns 27   reschedules 3.2
  2 players, hand 3                win  50.4%   debris when won 1.1   turns 28   reschedules 3.0
  3 players, hand 2                win  35.0%   debris when won 1.4   turns 28   reschedules 3.6
  4 players, hand 2                win  37.4%   debris when won 1.3   turns 28   reschedules 3.6
  5 players, hand 2                win  38.8%   debris when won 1.3   turns 28   reschedules 3.6
  6 players, hand 2                win  42.2%   debris when won 1.2   turns 28   reschedules 3.4

what rescheduling is worth (standard)
  1p, no rescheduling              win   5.4%   debris when won 2.6   turns 23   reschedules 0.0
  4p, no rescheduling              win  10.6%   debris when won 2.8   turns 24   reschedules 0.0
```

The first sketch had no rescheduling: 5 to 11 percent wins, most games dying with four or
five windows that nothing drawn would fit. Swapping a card into the grid and taking the old
one back fixed it.

### Programs

```
Programs: 2000 games per line

standard (programs of five)
  1 player                         win  47.4%   budget left when won   6   turns 43   hand-offs 0.0
  2 players                        win  54.0%   budget left when won   6   turns 42   hand-offs 0.8
  3 players                        win  56.9%   budget left when won   6   turns 41   hand-offs 1.7
  4 players                        win  66.3%   budget left when won   6   turns 39   hand-offs 2.7
  5 players                        win  59.9%   budget left when won   7   turns 38   hand-offs 3.7
  6 players                        win  62.6%   budget left when won   6   turns 36   hand-offs 4.5

first game (programs of four)
  1 player                         win  81.9%   budget left when won  11   turns 40   hand-offs 0.0
  2 players                        win  87.2%   budget left when won  11   turns 39   hand-offs 0.6
  3 players                        win  85.7%   budget left when won  11   turns 38   hand-offs 1.5
  4 players                        win  89.5%   budget left when won  11   turns 36   hand-offs 2.4
  5 players                        win  86.3%   budget left when won  12   turns 34   hand-offs 3.4
  6 players                        win  87.7%   budget left when won  11   turns 33   hand-offs 4.2

hard (programs of six)
  1 player                         win  13.7%   budget left when won   4   turns 45   hand-offs 0.0
  2 players                        win  15.3%   budget left when won   3   turns 44   hand-offs 1.2
  3 players                        win  17.9%   budget left when won   4   turns 43   hand-offs 2.3
  4 players                        win  25.6%   budget left when won   3   turns 41   hand-offs 3.4
  5 players                        win  20.2%   budget left when won   4   turns 39   hand-offs 4.4
  6 players                        win  24.8%   budget left when won   3   turns 38   hand-offs 5.3

what the rules are worth (4 players, programs of five)
  as written                       win  66.3%   budget left when won   6   turns 39   hand-offs 2.7
  no hand-offs                     win  52.5%   budget left when won   5   turns 40   hand-offs 0.0
  no stand-downs                   win  71.0%   budget left when won   6   turns 39   hand-offs 2.6
  a whole run of three to start    win  15.9%   budget left when won   5   turns 41   hand-offs 4.7
```

The first sketch needed a whole run of three from one hand to start a program (the last
line). Starting with two neighbours and letting anyone add to either end is what the rules
now say.

### Telemetry

```
Telemetry: 400 games per line

as written (50 cards for 2-4 players, 60 for 5-6)
  2 players                        score mean  19.2   middle 80% 16-23   best 28   turns 62   per game: telemetry 22, archived 22, launched 20, lost 0.3   ended on debris 0.0%
  3 players                        score mean  19.9   middle 80% 17-23   best 26   turns 58   per game: telemetry 22, archived 17, launched 20, lost 0.3   ended on debris 0.0%
  4 players                        score mean  19.7   middle 80% 17-23   best 26   turns 57   per game: telemetry 22, archived 17, launched 20, lost 0.3   ended on debris 0.0%
  5 players                        score mean  21.7   middle 80% 19-25   best 28   turns 69   per game: telemetry 27, archived 21, launched 22, lost 0.3   ended on debris 0.0%
  6 players                        score mean  21.6   middle 80% 18-24   best 29   turns 63   per game: telemetry 24, archived 18, launched 22, lost 0.3   ended on debris 0.0%

more or fewer comms tokens (4 players)
  6 tokens                         score mean  19.2   middle 80% 16-22   best 25   turns 56   per game: telemetry 20, archived 17, launched 20, lost 0.3   ended on debris 0.0%
  8 tokens                         score mean  19.7   middle 80% 17-23   best 26   turns 57   per game: telemetry 22, archived 17, launched 20, lost 0.3   ended on debris 0.0%
  10 tokens                        score mean  19.9   middle 80% 17-23   best 26   turns 59   per game: telemetry 23, archived 16, launched 20, lost 0.2   ended on debris 0.0%

if everyone could see every card (the ceiling)
  2 players                        score mean  35.5   middle 80% 32-39
  4 players                        score mean  33.9   middle 80% 31-36
  6 players                        score mean  37.0   middle 80% 34-40

rows that grow only to the right (not used: too few cards get home)
  2 players                        score mean  12.7   middle 80% 9-16   best 19   turns 71   per game: telemetry 30, archived 28, launched 13, lost 0.2   ended on debris 0.0%
  4 players                        score mean  13.2   middle 80% 10-17   best 22   turns 63   per game: telemetry 28, archived 23, launched 13, lost 0.2   ended on debris 0.0%
```

The first sketch grew rows only to the right (the last block): about 13 cards launched out
of 50. Rows that grow at both ends put the bots near 20 and a see-everything team near 35.
