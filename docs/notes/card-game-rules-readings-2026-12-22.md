# The card game's rules, read cold (2026-12-22)

*(Kalin, 2026-12-22: "I found the instructions a little hard to follow. Can you read through them as if you were a 12 year old or a drunk person and give feedback, then iterate on the wording and test again. Do that a couple times.")*

Claude read all four rules pages as those two readers, rewrote them, and did it again: three
readings, two rewrites and a last round of small fixes. The readers are imagined. Nobody has
been handed these pages yet, so a real first-timer is still the test that counts.

## Reading 1: the pages as first built

| Where the reader got stuck | What changed |
|---|---|
| Every card has two numbers, and three pages never said which one to use | "Reading a card", near the top of every page, shows a card and says which number counts |
| Examples like "29 Apollo 11", which is also Moon 8, next to Apollo 8, which is Moon 7 | Examples talk in the number the game plays with ("play 67, then 57"), and the cards that matter have no digits in their names |
| "Climb" and "fall" sound like the height of the pile | "The numbers go up", "the numbers go down" |
| Nobody said you may skip numbers, or why you'd rather not | "Small steps are good. Big steps hurt." |
| "Get all five suits flying": spacesuits? | Suits are explained by hearts and spades, with a key of the five symbols; "flying" is gone |
| Theme words with no plain meaning (scrub, archive, telemetry, launch window) | The plain words sit beside each: "Scrub: throw a card away". Launch windows are now "spots" |
| "Do one of these three things" was numbered 1, 2, 3, like steps | Pick-one turns are lettered A, B, C; do-them-all turns keep numbers |
| Winning and losing came near the bottom | "The short version" at the top: the goal, a turn, how you win and lose |
| Launch Schedule's fit rule was one long sentence about four directions | Look left, up, right and down, with a picture of one spot worked out |
| Launch Schedule sent readers to Two Directions for the talking rule | Each page stands alone |
| Telemetry put cards "back in the box" | There is no box: "put the others away" |

## Reading 2: after the first rewrite

- "Top left" and "right end" mean nothing to someone across the table. Launch Schedule now
  marks its corners with two scraps of paper, **low** and **high**; Telemetry's rows have a low
  end and a high end; Programs says which end of the line is farthest from the budget pile.
- "Numbers in a row" on a page about rows of cards. Now "in number order with none skipped".
- The pictures never said which symbol is which suit. Added the key.
- Two Directions' score table listed 0 for a loss. Now "a win is 0".
- The spot in "Why swap?" was only checked in two of its four directions.

## Reading 3: small things

- "The next number" missed the low end of a program: "the very next number up or down".
- Where a used debris token goes was vague in both games that have them.
- On phones "At a glance" came before the explanation. It now follows the rules there.

## Filled in along the way

The rules play the same, and the simulators' numbers still hold. These are table details:
- Launch Schedule marks a closed row by turning the memorial card sideways, like Two Directions,
  instead of with a spare token that looked like debris.
- The youngest player goes first in Launch Schedule, Programs and Telemetry, which didn't say.
- Answered on the pages now: where the first card goes in Launch Schedule, and that a memorial
  card lost in Telemetry causes no stand-down.

## For the next edit

Write for a 12-year-old who has never seen the deck. The rules for that are in the comments at
the top of `data/card-game/games.yaml`. Across the four pages, sentences of
more than 22 words went from 22 to 3.
