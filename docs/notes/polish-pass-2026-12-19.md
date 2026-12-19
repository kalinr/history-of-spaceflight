# Wording polish pass, 2026-12-19

*(Kalin, 2026-12-19: "do a pass on all the text you've written in the events and look for any potential problems with clarity, sentence structure, clunky writing ... to make it clearer and maybe punchier ... definitely don't remove any pieces of info.")*

Every title, teaser, "What they wanted", "What went wrong", "Why it mattered" and moment on the 364 events at tier 2 and up was read. **222 pieces changed on 167 events** (86 moments, 82 goals, 44 teasers, 7 causes, 2 titles, 1 meaning). They went in as a Claude batch in the current edit round (`data/edits/batches/2026-12-19-221350-claude.json`), so `?edit` → "What changed" on any page shows each one beside the old text.

## What changed, and the rules used

- **Run-on sentences split**, mostly in goals and causes: long chains joined by semicolons or "and ... and" became two or three sentences (one idea per sentence, VISION, "Voice"). No facts were cut; a script compared every edit's numbers, names and quotations with the old text.
- **Unclear references fixed**: an "it" or "they" that could mean two things (Félicette's numbered cats, Ed White's glove and the hatch, Luna 1's signal), a "because" stranded far from its clause (Leonov's airlock), a sensor "attached with alcohol-soaked cotton" (Bondarenko).
- **Losses keep the names** (VISION, "Teasers"): eight loss teasers that didn't name the dead now do: Bondarenko, Freeman, See and Bassett, Apollo 1, Komarov, C. C. Williams, Michael Adams, Robert Lawrence; Korolev's death too. SpaceShipTwo's cause now names Michael Alsbury.
- **Full names in moments and goals** where a surname alone could leave a reader guessing, since they can appear on their own (Guier and Weiffenbach, Mattingly, Rukavishnikov, Khrunov and Yeliseyev, Crippen, Pinky Nelson, Ferguson, Somanath, Ada Limón, Reid Wiseman and others).
- **Small wording slips**: Laika "flew" her spacecraft (now rode it); Grissom's "the ending nearly didn't"; Glenn, Wally Funk and Ed Dwight as "the oldest person yet to fly", which can read as "hasn't flown yet"; Scott Kelly's title mixing "returns" and "served".
- **House style, applied everywhere**: quotations in double quotes (45 moments used single ones), "percent" instead of % (six places), "U.S." instead of "US" (six). Now in VISION, "Voice".
- **One moment moved a detail** to where it belongs: the Marshal Krylov's 50-mph winds and 40-foot waves went from the gifts moment into the recovery moment (Europe-America 500).

Not touched: Kalin's own wording from this round (Verne, Tsiolkovsky), the Goddard teaser rewritten earlier today, quotes' text (people's own words), `notes`, sources.

## Worth a look (not changed)

1. **The same text twice on one page.** A moment repeats the goal or cause: Pale Blue Dot (Sagan's 1981 request), Hubble Deep Field (Williams's discretionary time), Alcântara (too many people on the tower), Amos-6 (the helium bottles), Inspiration4 ($250 million), Chang'e 6 (the foreign instruments), Starliner (five thrusters), Parker Solar Probe (Parker's 1958 prediction). Some "Why it mattered" sections retell a neighboring event instead: Skylab 2's is the launch story (and its cause is word for word Skylab's launch cause), Pioneer 10 at Jupiter retells the asteroid belt, the second N1 retells the first, Voyager 1's interstellar crossing retells Voyager 2's. Pairs kept at tier 2 after the tier audit's merges also repeat each other in the text timeline (Columbus and Kibo share two moments; COTS and the CRS contract share the Shotwell moment). *Suggestion: drop the repeat wherever the fact stays on the same page.*
2. **Long goals and causes.** About 45 run past VISION's 1–4 sentences, most at 110–145 words (Helen Sharman, Phạm Tuân, Tamayo Méndez, Soyuz TM-5's cause, Ofeq 1, the SOHO and Gagarin causes...). Splitting run-ons made a few read as five sentences without adding words. Getting them shorter means cutting facts or moving the overflow into the `summary` paragraphs. *Suggestion: leave them until the `summary` decision.*
3. **Facts that look off** (from memory, to check against sources; in open-questions): Vanguard 1's "4 pounds" (NSSDCA gives 1.47 kg, about 3.2 lb); Space Services "run by" David Hannah on Conestoga's page but by Deke Slayton on the Launch Act's (Hannah founded and chaired it; Slayton was its president); the Mercury Seven's LIFE deal was the astronauts' own contract, approved by NASA, not NASA's.
