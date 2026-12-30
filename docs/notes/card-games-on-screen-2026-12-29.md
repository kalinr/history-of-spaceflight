# The four card games on a screen (Kalin, 2026-12-29)

Programs came first (`programs-on-screen-2026-12-29.md`). Then Kalin: "Programs works really well actually. [...] Can you go ahead and build out the
next three games to the same level of quality as this first one?"

- `/card-game/two-directions/play/`, `/card-game/launch-schedule/play/`, `/card-game/programs/play/` (one to six players), `/card-game/telemetry/play/` (two to six).
- **Not prominent until he has tested them:** each is linked by one line on its own rules page, with a noindex tag and out of the sitemap. When he's done with one, set
  `testing: false` under its `screen` in `games.yaml`, and ask where it should be linked.
- **Scoring may be redesigned later** (Kalin). It is as printed for now.

## Hidden hands
Kalin: "Hide it by default and have a show button that shows it for 6 seconds when clicked. I'm not sure. What do you think?" Other pass-and-play games cover the hands
between turns and have the next player tap to go on (Ticket to Ride, Fluxx), or show a secret only while it's held down. What was built is his idea with one change:

- **Face down by default,** also after a reload.
- **On your turn** a button shows your cards and **they stay up until you pass the screen on**. Six seconds is too short to think with nine cards.
- **When you draw,** your new cards are outlined and the hand covers itself after six seconds, or when you press "Pass to Ben".
- **At any other time, Peek** by your name shows your hand for six seconds. The paper rules let you look at your own cards whenever you like, and you need to for the talk between turns.
- One hand at a time: a peek covers whatever was showing.
- The rest is manners. These are cooperative games, so nobody gains by looking.
- **Telemetry is the other way around:** you may see everyone's cards but your own. On your turn the others look away while you see theirs; they're covered again as soon as you've made
  your move. A peek lasts ten seconds, because there are more cards to look at. Your own stay face down for the whole game.
- Alone, and once a game is over, nothing is hidden. Programs hides nothing at all, as printed.

## What the screen adds, and what it doesn't
- It deals, draws, counts, keeps what's thrown away, and lights up where a picked card can go. It doesn't say which move is good.
- **Undo** works until something new has been seen: a drawn card, or anything said in Telemetry.
- **Two Directions:** if a first card leaves no room for a second, but another first card would have, the player is told and can take it back. (The printed rule: "If you can play two cards, you have
  to.") Otherwise the game is over. A player with no cards left counts as having had a turn, as in the playtest.
- **Launch Schedule:** tapping an empty spot says what number it needs.
- **Telemetry:** what a card has been told stays on its back, where the printed game has you tilt and slide cards to remember. Pick it up to see what it's been told it *isn't*. The printed
  "first game" with every card face up is the practice round on the form. The best score is kept in that browser.
- **Colors:** Two Directions and Launch Schedule go by the number from 1 to 100, so their cards show only that, on a color that runs from blue (oldest) to orange (newest). A grid in order looks like a
  sunset. Programs and Telemetry keep the suits' colors.

## Files
- `web/static/card-game-table.js`: the table all four share (form, saving, hands and who may see them, picking up, the bar, undo, dragging, sliding, dialogs). Its first comment lists what a game has to provide.
- `web/static/card-game-<game>.js`: what only that game has. `card-game-<game>-rules.js`: its rules, with nothing about the screen.
- `web/static/card-game-play.css`; words under `screen` in `games.yaml`; `play_page` in `scripts/card_game.py`; `web/templates/card_game_play.html`.
- Names typed for one game are there for the next.

## Tested
- **The rules** (`scripts/card_game_playtest/*_screen_check.js`): the rules pages' own examples and pictures; every rule and refusal; thousands of random games; and thousands of the earlier playtests' games replayed
  move by move, all with the same ending and score.
- **The screens:** 24 whole games of the new three and ten of Programs, played by clicking, at laptop and phone size. After every step the table was compared with the game, and every card that should be hidden was checked: not drawn,
  not named to a screen reader, not named in the bar. Also peeks running out, reloads mid-turn, dragging, undo, stand-downs, being stuck, edit mode, and 1,200 screens at ten window sizes with nothing cut off.
- **Programs** was moved onto the shared table and compared with the version Kalin liked: the same 48 pictures.
- Chrome only, by script. Not Safari, Firefox or a real phone, tablet or TV, and no people.
