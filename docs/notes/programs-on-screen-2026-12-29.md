# Programs on a screen (Kalin, 2026-12-29)

Kalin: "Can you build out digital versions of the four card games that allow multiple people to play the game on one screen. You can put them
live but just link to them from the card games. Don't make them prominent until I've tested. Actually start with just Programs and let me test that
first. It should work just like the one described in the paper instructions version."

**`/card-game/programs/play/`**: one to six players around one screen. One quiet link, at the end of "The short version" on the Programs rules page.
It isn't in the menu, on the card games' front page or in the sitemap, and it carries a noindex tag. **When Kalin has tested it:** set
`testing: false` under Programs' `screen` in `games.yaml`, which lists it for search engines and drops "still being tested" from the link; then ask him
where else it should be linked.

## The rules are the printed ones
- `web/static/card-game-programs-rules.js` is the rules page as code, with nothing about the screen in it. The page never decides anything itself.
- `scripts/card_game_playtest/programs_screen_check.js` checks it: the rules page's own example ("Three turns, card by card") move by move against
  its pictures in `games.yaml`; every rule and refusal on its own; thousands of random games; and the older playtest's games, which come from a separately
  written copy of the rules, replayed move by move (20,000 of them ended the same way, with the same score). **A changed rule changes in `games.yaml` and in this
  file, then run the check.**
- What the screen does for the players: shuffles and deals, refills the line, makes the budget cut (step 4), keeps "Thrown away" sorted by suit, joins programs that
  meet, counts. It doesn't point out good moves; it only shows where a card can go once someone has picked it up.
- Three things a table can't do or wouldn't need: **Undo**, only for what showed nobody a new card (putting down, giving, throwing out, until the budget cut);
  the game ends as soon as the next player couldn't replace the card they have to take, not after they take it; and the cards show only
  the suit number, since this game says to ignore the big one.

## The screen
- Everyone's hand is face up, as in the rules, so nothing is hidden or passed around. The player's turn has the orange frame.
- Tap a card to pick it up: the bar has its story and its buttons, and the places it can go turn orange. A second tap does the obvious thing (take,
  add, start); giving and throwing away always need their button. With a mouse, cards drag. With a finger they don't, because a drag has to stay a scroll.
- From 1000px wide the whole table fits the window, up to a TV. Below that it scrolls, with the bar at the bottom. On phones the hand that's playing sits right under the proposals.
- The game is kept in the browser (`localStorage`, `spaceflight-programs`), so a reload doesn't lose it. A game dealt from an older deck is dropped.
- Edit mode's tray would cover the bar, so while a game is on it moves to the end of the page.
- Files: `scripts/card_game.py` (`play_page`), `web/templates/card_game_play.html`, `web/static/card-game-programs.js` (the table), `card-game-play.css`; words in `games.yaml`, `screen`.

## Tested
Ten whole games played by clicking, at laptop and phone size, comparing the table with the saved game after every move; dragging, undo, reload, keyboard,
full screen, winning, losing, edit mode; eight window sizes from a 360px phone to a 1920px TV. In Chrome only: not Safari, Firefox, a real
phone, tablet or TV, and not by people.

## The other three games
Each gets its own rules file, checked against its own playtest the same way, and a table script; `play_page` already builds a page for any game with a `screen` block.
Two Directions and Telemetry need something Programs doesn't: hidden hands. On one screen that means passing it around, or covering the
other hands (in Telemetry it's your *own* hand you can't see). Ask Kalin before building those.
