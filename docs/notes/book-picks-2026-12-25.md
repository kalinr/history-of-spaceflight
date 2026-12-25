# Which events go in the print book (2026-12-25)

Kalin: about 150 pages, and "I'm good with the rest of your picks for now." The music video and the
highlights calendar follow the book. The page plan is `data/book.yaml`; `python3 scripts/book_plan.py`
prints it with page numbers and checks it.

- **133 events on 135 pages**, plus 15 for the front, credits and index. It was 165 events: 31 came in
  (tier 4 to 6) and 63 went out (6 to 4). Every one of them keeps its web page.
- Kalin put Disney's "Man in Space" and *Cosmos* back. Nothing else was cut to fit them: Huygens,
  Apollo 12 and the booster catch went from two pages to one, and two future events now share a page.
- **The test:** Did it change what came next, or how people see themselves? Would you retell it to a
  friend? Does it have a picture worth a full page? Two strong answers, or one extraordinary one.
  "First" isn't enough by itself (96 of the old 165 were tagged as firsts).
- **Page order** is by date, but a two-page spread has to start on a left-hand page, so a few neighbors
  trade places (the N1 after Apollo 11, the last shuttle landing after Curiosity). Events that share a
  page can be a few years apart.
- **`also`** in the plan lists events that deserve a line on another event's page. Suggestions, not rules.
- **Printing** (KDP color, 8.25 x 11 in, rates from a third-party calculator, so check them on KDP):
  about $13.00 a copy in paperback and $17.65 in hardcover. Amazon keeps 40 percent of the list price,
  so the lowest prices it would allow are about $21.67 and $29.42.
- **Known gap:** nothing in the book covers space debris. Kessler's 1978 warning would be the one to add.
- **Pictures:** 9 events need a bigger one for their size (`book_plan.py --pictures`). The first count, 15,
  measured wide pictures as if they had to fill a tall page.
  Added the same evening for the book: the Dutch couple watching for Sputnik, Baikonur's memorial and
  Site 41 for Nedelin, the Telstar test on a TV screen, astronomers seeing the first Shoemaker-Levy 9
  impact, a bigger scan of the Hubble Deep Field, and Hayabusa's reentry (turned on, caption fixed).
  Still small: Gagarin, Tereshkova and Star Trek (people photos, Kalin's to add), and a little short of
  the mark: the Deep Field and the space station's first crew.

Kalin chose on a page with every event, its suggested size and a reason:
https://claude.ai/artifact/BWHCdZ4ZnNL9mYD85BuPZH. It shows the suggestion, not the final plan.

## Every web event, with the reason

These are Claude's reasons. "Was" is whether it was in the book before.

| Event | Was | Now | Why |
|---|---|---|---|
| `1865-verne-from-the-earth-to-the-moon` | web | shares a page | The story that got the real pioneers started. Shares a page with the man who did the math. |
| `1903-tsiolkovsky-rocket-equation` | web | shares a page | A schoolteacher proves with a pencil that people could leave Earth. Everything rests on it. |
| `1923-oberth-rocket-into-interplanetary-space` | web | web | A rejected thesis is a good story, but Tsiolkovsky and Goddard already carry this chapter. |
| `1926-03-16-goddard-first-liquid-rocket` | web | shares a page | Two and a half seconds and a cabbage patch. The most human start the book could have. |
| `1929-10-15-frau-im-mond-countdown` | web | shares a page | Every countdown since comes from a movie. Almost everyone will retell this one. |
| `1933-08-17-gird-09` | web | web | Korolev's matches are fun, but Goddard tells the same story of a homemade first rocket. |
| `1938-06-27-korolev-arrested` | web | web | Told on the page about his death in 1966, where the Gulag explains the secrecy. |
| `1944-06-20-mw-18014-first-object-in-space` | web | 1 page | The first object in space was a weapon built partly by prisoners. The book isn't honest without it. |
| `1945-05-02-von-braun-surrenders` | web | web | Fold into the V-2 page as its last line: where the engineers went next. |
| `1946-10-24-first-photo-of-earth-from-space` | book | 1 page | The first time anyone saw the curve of the Earth from space. The book's main theme starts here. |
| `1947-02-20-fruit-flies` | web | web | A true first, but Laika holds a reader far better. |
| `1949-02-24-bumper-5` | web | web | An altitude record. Staging matters, but it's one for enthusiasts. |
| `1949-06-14-albert-ii` | book | web | Laika carries what the animals paid. Close call, because he was the first monkey and he died. |
| `1950-07-24-first-launch-cape-canaveral` | web | web | A nice picture of a wooden shed, but the place matters more than this launch does. |
| `1951-07-22-dezik-and-tsygan` | book | web | The first dogs home alive, and one became a family pet. Laika is the dog page. Close call. |
| `1955-03-09-disney-man-in-space` | book | 1 page | Kalin's call. "Following our script," von Braun said during Apollo 8. It shows how the public came to believe in this. |
| `1957-10-04-sputnik-1` | book | 2 pages | The day it all began. |
| `1957-11-03-sputnik-2-laika` | book | 1 page | Nobody forgets Laika, or that the truth stayed hidden for 45 years. |
| `1957-12-06-vanguard-tv3-explodes` | web | web | Newspapers had a field day with it. Worth a line on Explorer 1's page. |
| `1958-01-31-explorer-1` | book | shares a page | JPL had quietly built a spare "just in case." America's answer to Sputnik. |
| `1958-03-17-vanguard-1` | book | web | The oldest object in orbit is a good fact, not a page. |
| `1958-07-29-nasa-created` | book | web | Hugely important, but it's a signing. The Mercury Seven page can say NASA was six months old. |
| `1958-12-19-score-eisenhower-christmas-message` | book | web | A Christmas wish as the first human voice from space. The story is lovely but the pictures are small. Close call. |
| `1959-01-02-luna-1` | book | web | Luna 2 and Luna 3 are the stronger half of the same year. |
| `1959-04-09-mercury-seven` | book | 1 page | Seven raised hands, and Glenn raised both. The first faces of the American program. |
| `1959-05-28-able-and-baker` | web | web | Ham and Félicette take the animals' page. |
| `1959-08-14-explorer-6-first-photo-from-orbit` | web | web | A historic first, but the picture is a blurry patch. |
| `1959-09-13-luna-2-impacts-moon` | book | shares a page | The first human-made thing on another world, and Khrushchev brought Eisenhower a souvenir. |
| `1959-10-07-luna-3-far-side` | book | shares a page | The far side, photographed on film taken from an American spy balloon. |
| `1960-04-01-tiros-1` | book | shares a page | Weather forecasts from space start here. It touches every reader's life. |
| `1960-04-13-transit-1b` | book | web | Fold into the GPS page: Sputnik's beeps gave them the idea. |
| `1960-08-11-discoverer-13-corona` | book | web | Spy film caught in midair by a plane, with only one small picture. Close call. |
| `1960-08-12-echo-1` | web | web | A giant silver balloon with great pictures. Close call, but Telstar did more. |
| `1960-08-19-belka-and-strelka` | book | web | The Kennedys got a puppy. Laika is the dog page, but this is the happy version. Close call. |
| `1960-10-24-nedelin-disaster` | book | shares a page | More than 90 dead, and families told to lie. The page can stay nearly wordless and dark. |
| `1961-01-31-ham` | web | shares a page | Called No. 65 until he came home alive, in case the public grew attached. |
| `1961-02-22-hector-the-rat` | book | web | Félicette is the French animal people will remember. |
| `1961-03-23-valentin-bondarenko` | web | shares a page | The other death the Soviets hid, 20 days before Gagarin. The two belong together. |
| `1961-04-12-gagarin-vostok-1` | book | 2 pages | The first human in space, and a farm field with a frightened woman and a girl. |
| `1961-05-05-shepard-freedom-7` | book | shares a page | Fifteen minutes in space, then 20 days later a promise of the Moon. |
| `1961-05-25-kennedy-moon-goal` | book | shares a page | The bet was made on one 15-minute flight. It only makes sense beside Shepard. |
| `1961-07-21-grissom-liberty-bell-7` | web | web | A sunk capsule, but Grissom has a bigger place on the Apollo 1 page. |
| `1961-08-06-titov-vostok-2` | web | web | Sleeping with floating arms is charming, but Gagarin and Glenn hold these pages. |
| `1961-11-29-enos-orbit` | web | web | Ham's page covers the chimpanzees. |
| `1961-12-12-oscar-1` | book | web | A satellite built in basements for under $70. Close call. |
| `1962-02-20-glenn-friendship-7` | book | 1 page | "If she says they're good." This is Katherine Johnson's page as much as Glenn's. |
| `1962-04-26-ariel-1` | web | web | Crippled by a nuclear test in space, which few people know. Close call. |
| `1962-07-10-telstar` | book | shares a page | The first live television across the ocean. Stands in for Syncom 3 and Early Bird too. |
| `1962-07-17-mercury-13-hearing` | book | 1 page | They passed the tests and were turned away. It sets up Wally Funk, 59 years later. |
| `1962-08-31-communications-satellite-act` | web | web | A law with no scene in it. |
| `1962-09-12-kennedy-rice-speech` | book | 1 page | "We choose to go to the Moon." The clearest answer to why. |
| `1962-09-29-alouette-1` | book | web | A first for one more country, though the team's story is a good web page. |
| `1962-12-14-mariner-2-venus` | book | web | The first visit to another planet. Venera 9 has the pictures. Close call. |
| `1963-06-16-tereshkova-vostok-6` | book | 1 page | The first woman in space, then no other for 19 years. |
| `1963-07-19-x15-walker-space` | web | web | Great for airplane fans, but suborbital records don't change the story. |
| `1963-10-18-felicette` | web | shares a page | A stray cat who came home, and what was done to her afterward. The hard truth beside Ham. |
| `1964-07-31-ranger-7` | web | web | The lucky peanuts can go on the Curiosity spread, since JPL still passes them around. |
| `1964-10-10-syncom-3-tokyo-olympics` | book | web | Fold into Telstar: the Tokyo Olympics as the moment live TV went global. |
| `1964-10-12-voskhod-1` | web | web | Three men with no spacesuits is a scary detail. Leonov's page can carry it. |
| `1964-10-31-theodore-freeman` | web | web | The training deaths stay on the web, all of them named there. |
| `1965-03-18-leonov-first-spacewalk` | book | 2 pages | He bled air from his suit to get back in, and told no one. One of the best stories here. |
| `1965-03-23-gemini-3` | web | web | The smuggled sandwich. Close call, on fun alone. |
| `1965-04-06-early-bird` | book | web | Fold into Telstar. |
| `1965-06-03-ed-white-first-american-spacewalk` | web | 2 pages | Still one of the most beautiful sets of photographs ever taken in space. |
| `1965-07-14-mariner-4-mars` | book | 1 page | Engineers colored Mars by hand because they couldn't wait for the computer. |
| `1965-11-26-asterix` | web | web | A satellite that never sent a signal. Fun, but a first for one more country. |
| `1965-12-15-gemini-6a-7-rendezvous` | web | web | Gemini 8 is the Gemini page. |
| `1966-01-14-korolev-dies` | web | 1 page | The man behind Sputnik and Gagarin was a secret until his obituary. |
| `1966-02-03-luna-9` | book | shares a page | A borrowed newspaper fax machine scooped Moscow on the first photos from the Moon. |
| `1966-02-22-kosmos-110` | web | web | Laika is the dog page. |
| `1966-02-28-see-and-bassett` | web | web | The training deaths stay on the web, all of them named there. |
| `1966-03-01-venera-3` | web | web | It arrived dead. Venera 9 is the Venus page. |
| `1966-03-16-gemini-8-first-docking` | web | 1 page | First docking, then a deadly spin. How Armstrong showed who he was. |
| `1966-04-03-luna-10` | book | web | The anthem prank is very funny. It could be a line beside Luna 9. |
| `1966-06-02-surveyor-1` | web | web | Appears in Apollo 12's story, through its sibling Surveyor 3. |
| `1966-08-23-lunar-orbiter-1-earth-from-moon` | web | shares a page | The first view of Earth from the Moon, two weeks before Star Trek. |
| `1966-09-08-star-trek-premieres` | book | shares a page | Dr. King told Nichelle Nichols she couldn't quit. She later helped recruit real astronauts. |
| `1967-01-27-outer-space-treaty` | web | web | It keeps nuclear weapons out of orbit, but it's a document with thin pictures. Close call. |
| `1967-01-27-apollo-1-fire` | book | 1 page | The three deaths that remade Apollo. |
| `1967-04-24-soyuz-1-komarov` | book | 1 page | He flew a ship that wasn't ready. |
| `1967-10-05-cc-williams` | web | web | The training deaths stay on the web, all of them named there. |
| `1967-10-18-venera-4` | web | web | Venera 9 is the Venus page. |
| `1967-11-09-apollo-4` | book | web | Superb Saturn V pictures. They can be used on the Apollo spreads instead. Close call. |
| `1967-11-10-ats-3-whole-earth` | web | web | Blue Marble does this better. |
| `1967-11-15-michael-adams-x15` | web | web | Killed on a flight to space, and mostly forgotten. Close call. |
| `1967-11-29-wresat` | web | web | A first for one more country. |
| `1967-12-08-robert-lawrence` | web | web | Belongs with Ed Dwight's page, which can name him. |
| `1968-03-27-gagarin-dies` | web | web | One closing line on the Gagarin spread. |
| `1968-09-18-zond-5` | web | web | Two tortoises beat everyone to the Moon. It could be a line on the Apollo 8 spread. |
| `1968-10-11-apollo-7` | book | web | Apollo 1 and Apollo 8 tell the story on either side of it. |
| `1968-12-24-apollo-8-earthrise` | book | 2 pages | Earthrise. If the book has a center, this is it. |
| `1969-01-16-soyuz-4-5` | web | web | Volynov's terrifying return is worth reading on the web. |
| `1969-05-22-apollo-10` | web | web | The rehearsal, just before the real thing. |
| `1969-07-03-n1-explodes-on-pad` | web | 1 page | Why the Soviets never got there: their Moon rocket fell back on its pad 17 days before Apollo 11. |
| `1969-07-20-apollo-11-moon-landing` | book | 2 pages | Has to be here, and has to be big. |
| `1969-11-19-apollo-12` | book | 1 page | Lightning, one obscure switch and a very calm young controller. The panoramas are huge. |
| `1970-02-11-ohsumi` | web | web | Four failures before success is a good story, but Hayabusa stands for Japan. |
| `1970-04-13-apollo-13` | book | 2 pages | The best survival story in the book. |
| `1970-04-24-dong-fang-hong-1` | book | shares a page | China's first satellite sang from orbit, and crowds came out to listen. |
| `1970-09-20-luna-16-sample-return` | book | web | Lunokhod is the more vivid Soviet robot of 1970. |
| `1970-11-17-lunokhod-1` | book | shares a page | The first rover on another world, driven for distance because it looked good in Pravda. |
| `1970-12-12-uhuru` | web | web | The name is the best part. One for the web. |
| `1970-12-15-venera-7` | web | web | Venera 9 is the Venus page. |
| `1971-02-05-apollo-14` | web | shares a page | Grounded for five years, then he hit golf balls on the Moon. |
| `1971-04-19-salyut-1` | book | shares a page | The first home in orbit, facing the page about the crew who lived there. |
| `1971-06-30-soyuz-11` | book | 1 page | They lived on the first station and died 30 minutes from home. |
| `1971-07-30-apollo-15` | web | 2 pages | A small figure and a plaque for the dead of both sides, left quietly on the Moon. |
| `1971-10-28-prospero-black-arrow` | web | web | Launched after its program was cancelled. Very funny, but small. |
| `1971-11-14-mariner-9` | web | web | Mariner 4 and Viking are the Mars pages for this era. |
| `1971-12-02-mars-3` | web | web | Seconds of signal. Viking is the landing people know. |
| `1972-03-02-pioneer-10-plaque` | web | web | The Golden Record is the same idea, and better. |
| `1972-07-23-landsat-1` | book | shares a page | Half a century of watching the land, and it started with a wildfire. |
| `1972-12-07-blue-marble` | book | 2 pages | The whole Earth in one photograph. |
| `1972-12-14-apollo-17-last-moonwalk` | book | 2 pages | The last people on the Moon, and a promise to come back. |
| `1973-05-25-skylab-2-rescue` | web | 1 page | They saved a space station with a parasol made partly from fishing rods. |
| `1973-12-04-pioneer-10-jupiter` | book | web | A sunrise on Jupiter. Voyager carries the outer planets. Close call. |
| `1974-03-29-mariner-10-mercury` | book | 1 page | Used one planet to throw itself at another, and the pictures are superb. |
| `1975-04-05-soyuz-18a-abort` | web | web | Twenty g, a snowy cliff and a snagged parachute. It would be in if the pictures were bigger. |
| `1975-04-19-aryabhata` | book | web | Chandrayaan-3 is India's full page. Close call: it was on the two-rupee note for decades. |
| `1975-05-30-esa-founded` | book | web | A signing. Philae and Huygens show what Europe did with it. |
| `1975-07-17-apollo-soyuz-handshake` | book | 1 page | Rivals shake hands in orbit. |
| `1975-10-22-venera-9` | web | 1 page | The first photograph from the surface of another planet. It worked for 53 minutes. |
| `1976-07-20-viking-1` | book | 1 page | The first picture from Mars was of its own foot. |
| `1977-08-20-voyager-golden-record` | book | 2 pages | A message in a bottle for anyone out there. |
| `1978-01-astronaut-class-of-1978` | book | 1 page | The picture of who gets to go changes in a single day. |
| `1978-01-22-progress-1` | web | web | Useful, but it's a cargo ship. |
| `1978-02-22-first-gps-satellite` | book | shares a page | The one everybody uses every day. It can tell how Sputnik's beeps started it. |
| `1978-03-02-vladimir-remek` | book | web | The first person from neither superpower, less than ten years after the tanks in Prague. Close call. |
| `1978-06-01-kessler-debris-warning` | web | web | Nothing in this version covers space debris. This is the page to add if you want one. |
| `1979-03-09-io-volcanoes` | web | 1 page | One engineer, alone on a quiet Friday, finds a volcano on another world. |
| `1979-07-11-skylab-falls` | web | web | Raining space station on Australia. It could close the Skylab page. |
| `1979-09-01-pioneer-11-saturn` | book | web | Voyager and Cassini cover Saturn. |
| `1979-12-24-ariane-1` | book | web | Europe's own way up, on Christmas Eve. Philae and Huygens show what Europe did next. |
| `1980-03-18-plesetsk-disaster` | web | web | 48 dead and nine years of silence. Nedelin's page can mention it. |
| `1980-07-18-rohini-slv3` | book | web | A first for one more country. India's strongest story is Chandrayaan-3. |
| `1980-07-23-pham-tuan` | web | web | The guest cosmonauts stay on the web. Rakesh Sharma stands for them. |
| `1980-09-18-tamayo-mendez` | web | web | From shining shoes to orbit, a lovely life story. Close call. |
| `1980-09-28-cosmos-premieres` | book | 1 page | Kalin's call. A porter refused Sagan's tip: "You gave me the universe." |
| `1980-11-12-voyager-1-saturn` | web | web | The Golden Record and Pale Blue Dot are its spreads. |
| `1981-03-19-columbia-technicians` | web | web | The first people the shuttle killed never left the ground. Could be named on Columbia's page. |
| `1981-04-12-sts-1` | book | 2 pages | A winged ship, a rocket never flown before, and two people on top of it. |
| `1982-03-01-venera-13` | web | web | Venera 9 is the Venus page. |
| `1982-08-19-savitskaya-second-woman` | web | web | Her spacewalk in 1984 is the better page. |
| `1982-09-09-conestoga-1` | web | web | A cattle ranch and 57 investors. Good web reading. |
| `1982-09-10-cospas-sarsat-first-rescue` | book | 1 page | A Soviet satellite helped save three men in Canada. |
| `1983-01-25-iras` | web | web | A quiet discovery that's hard to picture. |
| `1983-06-13-pioneer-10-beyond-neptune` | web | web | Voyager owns this theme. |
| `1983-06-18-sally-ride` | book | 1 page | She answered the silly questions, then ran the robot arm. |
| `1983-08-30-guion-bluford` | book | 1 page | Told to learn a trade. He got a doctorate and a night launch instead. |
| `1983-09-26-petrov-false-alarm` | web | 1 page | One man decided a satellite was wrong, and may have stopped a nuclear war. |
| `1983-09-26-soyuz-t-10-1-pad-abort` | web | web | Pulled off an exploding rocket with seconds to spare. Close call. |
| `1983-11-28-spacelab-1` | web | web | Hubble and the space station are stronger shuttle stories. |
| `1984-01-25-reagan-space-station` | book | web | A speech. The station itself gets a spread. |
| `1984-02-07-mccandless-mmu` | book | 2 pages | One person, alone against the black. Made for two pages. |
| `1984-03-01-landsat-5` | book | web | Landsat 1 covers it. |
| `1984-04-03-rakesh-sharma` | web | shares a page | Asked how India looked from space, he answered with a line every child knew. |
| `1984-04-11-solar-max-repair` | web | web | Hubble's repair is the bigger version. |
| `1984-07-25-savitskaya-spacewalk` | book | shares a page | The first woman to walk in space went out to weld. |
| `1984-08-30-sts-41d-charles-walker` | book | web | A company's experiment. Judith Resnik is on the Challenger spread. |
| `1984-11-14-satellite-salvage` | web | web | The "For Sale" sign is a great picture. Close call, on fun alone. |
| `1985-06-08-salyut-7-rescue` | web | 1 page | Two men in winter hats bring a frozen, dead station back to life. |
| `1985-06-17-sultan-bin-salman` | web | web | The first Arab and first Muslim in space. Muszaphar's page can say so. |
| `1985-09-11-ice-comet` | book | web | Philae is the comet page. |
| `1985-11-26-neri-vela` | web | web | The tortillas are a great detail. Good on the web. |
| `1986-01-24-voyager-2-uranus` | web | web | Neptune stands for Voyager 2's tour. |
| `1986-01-28-challenger` | book | 2 pages | The sample spread already shows how to do this one. |
| `1986-02-11-feynman-o-ring` | web | 1 page | A glass of ice water explains what killed seven people. |
| `1986-02-20-mir` | book | 1 page | It outlived the country that built it. |
| `1986-03-14-giotto-halley` | book | web | Rivals shared the way in to Halley's Comet. Close call. |
| `1987-09-16-ozone-montreal-protocol` | book | 1 page | Scientists saw a hole in the sky, and the world actually fixed it. Rare good news. |
| `1988-09-02-phobos-1-lost` | web | web | One missing letter. Mars Climate Orbiter tells the same joke better. |
| `1988-09-06-soyuz-tm-5-stranded` | web | web | Tense, but Soyuz already has several pages. |
| `1988-09-19-ofeq-1` | book | web | A first for one more country. |
| `1988-09-29-sts-26` | web | web | The return after Challenger. One line on that spread. |
| `1988-11-15-buran` | web | web | Flew once, perfectly, and then its roof fell in. The first one I'd add back. |
| `1988-12-21-titov-manarov-year` | web | web | Polyakov beat it, and even he is a close call. |
| `1989-08-25-voyager-2-neptune` | book | 1 page | The end of the grand tour, and still our only visit. |
| `1990-01-24-hiten` | web | web | Clever, but one for enthusiasts. |
| `1990-02-14-pale-blue-dot` | book | 2 pages | The smallest picture in the book gets the most black space. |
| `1990-04-24-hubble-launch` | book | web | Fold into the repair page: a national joke makes a better first act than a page. |
| `1990-08-10-magellan-venus` | web | web | The Venus maps are beautiful, but the story is thin. |
| `1990-12-02-akiyama` | web | web | The reporter's bought seat. Close call. |
| `1991-05-18-helen-sharman` | web | web | "Astronaut wanted. No experience necessary." Close call. |
| `1992-03-25-krikalev-returns` | web | 1 page | He left the Soviet Union and landed in a different country. The pictures need work. |
| `1992-04-23-cobe-ripples` | web | web | The Deep Field is the better picture of the same idea. |
| `1992-09-12-mae-jemison` | web | 1 page | "Hailing frequencies open." The page links back to Star Trek. |
| `1992-11-16-europe-america-500` | book | web | "More rockets than eggs." Krikalev's page tells the same moment. Close call. |
| `1993-12-02-hubble-repaired` | book | 2 pages | Astronauts give a telescope glasses, and the joke becomes a triumph. Tells the launch too. |
| `1994-07-16-shoemaker-levy-9` | book | 1 page | The world watched a planet get hit. Can also tell how Gene Shoemaker's ashes reached the Moon. |
| `1995-02-03-sts63-collins-pilot` | web | web | Eight of the Mercury 13 watched her take the pilot's seat. Could be a line on Wally Funk's page. |
| `1995-03-22-polyakov-437-days` | web | web | 437 days, then he walked to the chair. Close call. |
| `1995-06-29-shuttle-mir-docking` | book | web | Another handshake. Mir's page can end on it. |
| `1995-10-06-51-pegasi-b` | book | 1 page | The first planet found around a star like ours. Thousands have followed. |
| `1995-12-07-galileo-jupiter` | web | web | A huge mission with no single scene that sticks. Close call. |
| `1996-01-15-hubble-deep-field` | book | 2 pages | Ten days staring at nothing, and thousands of galaxies. |
| `1996-02-15-xichang-long-march-crash` | web | web | A village hit by a rocket and a death toll still argued over. It would need careful wording. Close call. |
| `1996-05-18-x-prize` | web | web | Fold into SpaceShipOne. |
| `1996-08-07-alh84001` | web | web | Signs of life from Mars, maybe. Close call. |
| `1997-02-24-mir-fire` | web | web | Fire with one escape ship cut off. Could go on Mir's page. |
| `1997-06-25-mir-collision` | web | web | Mir's page has room for only so much bad luck. |
| `1997-07-04-mars-pathfinder` | book | 1 page | A lander in airbags, and rocks named Yogi and Barnacle Bill. |
| `1998-06-25-soho-lost-and-found` | web | web | A good rescue, but Salyut 7 is the better one. |
| `1998-10-29-john-glenn-sts95` | web | web | Back at 77. Wally Funk and Shatner cover flying late in life. |
| `1998-11-20-zarya` | book | web | Built in Moscow, paid for by America. Fold into the station spread as its opening. |
| `1998-12-04-unity-sts88` | web | web | Fold into the station spread. |
| `1999-05-17-seti-at-home` | web | web | You may well have run it yourself. Close call. |
| `1999-07-23-chandra-collins` | web | web | The first woman to command a shuttle. Could be a line on Wally Funk's page with the 1995 flight. |
| `1999-07-31-shoemaker-ashes-moon` | web | web | Fold into Shoemaker-Levy 9, since it's the same Shoemaker. |
| `1999-09-23-mars-climate-orbiter` | web | shares a page | Lost to pounds and newtons. The mistake everyone remembers. |
| `2000-02-11-srtm` | web | web | Better maps, but no scene. |
| `2000-09-08-blue-origin-founded` | book | web | The 1982 quote is good, but a founding isn't an event yet. Close call. |
| `2000-11-02-expedition-1` | book | 2 pages | Someone has lived off the Earth every day since. The whole station gets this spread. |
| `2001-02-12-near-shoemaker-eros` | book | shares a page | Landed on an asteroid it was never built to land on, and kept talking. |
| `2001-03-23-mir-deorbited` | web | web | Mir's page can end with this. |
| `2001-04-28-dennis-tito` | book | web | The first tourist. Inspiration4 and Shatner cover paying your way. Close call. |
| `2002-03-14-spacex-founded` | book | web | Fold into Falcon 1: a greenhouse for Mars, and rockets priced too high. |
| `2002-04-25-mark-shuttleworth` | web | web | Good on the web, like the other ticket holders. |
| `2002-11-23-john-herrington` | web | web | A flag, a flute and an eagle feather. Close call. |
| `2003-02-01-columbia` | book | 2 pages | Both shuttle crews get the same space. |
| `2003-08-22-alcantara-vls` | web | web | Brazil's worst day in space. 21 people. Close call. |
| `2003-10-15-yang-liwei` | book | 1 page | China's first astronaut wouldn't let his wife off setting the alarm clock. |
| `2003-12-25-beagle-2` | web | web | Found after twelve years. Sweet, but small. |
| `2004-01-03-spirit-lands` | book | web | Fold into Opportunity, since the twins are one story. |
| `2004-01-24-opportunity-lands` | book | 2 pages | Ninety days became nearly fifteen years, and the panorama is enormous. |
| `2004-06-30-cassini-saturn` | book | web | The Day the Earth Smiled and the Grand Finale are the better Cassini pages. |
| `2004-10-04-spaceshipone` | book | 1 page | Private people reach space. Can also name Michael Alsbury, who died in its successor. |
| `2005-01-14-huygens-titan` | book | 1 page | A landing on Titan, among pebbles made of ice. The pictures are enormous. |
| `2005-07-04-deep-impact` | book | web | DART is the page where we hit something on purpose. |
| `2005-07-26-return-to-flight` | web | web | Fold into the Columbia spread as its last line. |
| `2006-01-15-stardust-returns` | web | web | Hayabusa covers samples. |
| `2006-01-19-new-horizons-pluto` | book | web | Fold into the 2015 flyby, ashes included. |
| `2006-06-rocket-lab-founded` | book | web | A founding. Good web story. |
| `2006-07-12-genesis-i` | book | web | One for enthusiasts. |
| `2006-09-18-anousheh-ansari` | web | web | She left Iran at 16 and got her childhood wish. Close call. |
| `2007-01-11-china-asat-test` | web | web | The debris stories stay on the web for now. |
| `2007-07-26-scaled-composites-explosion` | web | web | Three workers, named on the web. SpaceShipOne's page could name them too. |
| `2007-08-08-barbara-morgan` | web | shares a page | Christa McAuliffe's backup waited 21 years and taught the lesson. |
| `2007-10-10-muszaphar-shukor` | web | shares a page | How do you face Mecca at 27,000 km an hour? They worked it out. |
| `2008-02-11-columbus-lab` | book | web | The station spread covers the partners. |
| `2008-06-19-phoenix-ice` | web | web | Water on the Moon is the ice story. |
| `2008-09-27-shenzhou-7-spacewalk` | web | web | Yang Liwei is China's human page. |
| `2008-09-28-falcon-1-orbit` | book | 1 page | Three failures and nearly no money. The founding and NASA's rescue contract fit here. |
| `2008-12-23-crs-contract` | book | web | A contract. Fold into Falcon 1 as the ending. |
| `2009-02-03-iran-omid` | web | web | A first for one more country. |
| `2009-02-10-iridium-cosmos-collision` | web | web | The first satellite crash. A second choice if you want a debris page. |
| `2009-03-06-kepler` | web | web | More planets than stars. It could be the last line of the 51 Pegasi page. |
| `2009-05-11-hubble-final-servicing` | book | web | The 1993 repair is the page. |
| `2009-05-20-iss-recycled-water` | web | web | Everyone would retell this one. Close call. |
| `2009-09-24-water-on-the-moon` | book | shares a page | India's first Moon mission helped find it, and it's why everyone is going back. |
| `2010-06-13-hayabusa-returns` | book | shares a page | Nearly everything on it broke, and it still made it home. |
| `2010-12-08-dragon-first-orbit` | web | web | The wheel of cheese belongs on Falcon 1's page. |
| `2011-07-21-last-shuttle-flight` | book | 1 page | They left a little flag for whoever came next. It waited nine years. |
| `2012-05-25-dragon-reaches-iss` | book | web | Fold into Falcon 1: this is what NASA's contract bought. |
| `2012-08-05-curiosity-lands` | book | 2 pages | Even its designers thought the landing looked crazy. |
| `2012-08-25-voyager-1-interstellar` | book | shares a page | The Golden Record leaves the Sun's bubble. |
| `2012-12-12-north-korea-satellite` | web | web | A first for one more country. |
| `2013-05-12-hadfield-space-oddity` | web | shares a page | His son rewrote the song so the astronaut lives. |
| `2013-07-19-day-the-earth-smiled` | web | 2 pages | A planet waves at a camera. It's in the editorial guide's list of great images, but not in the book. |
| `2013-12-14-change-3-yutu` | web | web | Chang'e 4 is the stronger landing. |
| `2014-09-24-mangalyaan` | web | shares a page | Mars on the first try, for $74 million. |
| `2014-10-31-spaceshiptwo-crash` | book | web | Michael Alsbury could be named on SpaceShipOne's page. Close call, because it's a death. |
| `2014-11-12-philae-comet-landing` | book | shares a page | It bounced, fell in a dark crack and did 80 percent of its work anyway. |
| `2015-07-14-new-horizons-pluto` | book | 2 pages | A world with a heart on it. |
| `2015-08-10-space-lettuce` | web | web | A small toast in orbit. Close call. |
| `2015-11-23-new-shepard-lands` | book | web | Falcon 9's landing is the one that changed things. |
| `2015-12-21-falcon-9-lands` | book | 1 page | The booster came back, and rockets stopped being something you throw away. |
| `2016-03-01-scott-kelly-year-in-space` | web | web | A year in space with a twin on the ground. Close call. |
| `2016-04-16-beam` | web | web | One for enthusiasts. |
| `2016-09-27-musk-mars-plan` | book | web | A plan. The Mars city page can use it. |
| `2017-03-30-falcon-9-reflight` | book | web | Fold into the first landing. |
| `2017-05-25-electron-first-launch` | book | web | One for enthusiasts. |
| `2017-09-15-cassini-grand-finale` | book | 2 pages | It dove into Saturn to protect moons that might hold life. |
| `2018-02-06-falcon-heavy` | book | 2 pages | A car in space and two boosters landing together. Hard to beat as a picture. |
| `2018-02-22-starlink` | web | web | It changed the night sky, but it's a slow change with no one scene. Close call. |
| `2018-05-11-bangabandhu-1` | web | web | People stayed up past 2 a.m. for it. Lovely on the web. |
| `2018-08-12-parker-solar-probe` | book | shares a page | Eugene Parker watched the probe with his name leave for the Sun. |
| `2018-10-11-soyuz-ms-10-abort` | web | web | A safe ending, and Soyuz already has several pages. |
| `2019-01-03-change-4-far-side` | book | shares a page | The first landing on the far side, 60 years after the first photo of it. |
| `2019-04-11-beresheet` | web | web | A selfie, then a crash. Good on the web. |
| `2019-10-18-all-woman-spacewalk` | web | web | The wrong-sized suits make the point. Close call. |
| `2020-05-30-crew-dragon-demo-2` | book | 1 page | The flag left by the last shuttle crew finally gets picked up. |
| `2020-12-06-hayabusa2-returns` | web | web | The first Hayabusa is the better story. |
| `2020-12-16-change-5` | web | web | Chang'e 4's far side landing is the China Moon page. |
| `2021-02-09-hope-mars` | web | web | From nothing to Mars in seven years. Close call. |
| `2021-02-18-perseverance-lands` | book | web | Fold into Ingenuity, which rode there under it. |
| `2021-04-19-ingenuity-first-flight` | book | 1 page | The first powered flight on another planet. |
| `2021-04-29-tiangong-tianhe` | book | shares a page | China builds its own station. |
| `2021-05-14-zhurong-mars` | book | shares a page | Orbiter, lander and rover, all on the first try. |
| `2021-07-20-wally-funk` | book | 1 page | Turned away in the 1960s, she flies at 82. It pays off the Mercury 13 page. |
| `2021-09-15-inspiration4` | book | shares a page | A childhood cancer survivor goes to orbit. |
| `2021-10-13-shatner` | book | shares a page | Captain Kirk came back shaken, and said so. |
| `2021-11-15-russia-asat-test` | web | web | The debris stories stay on the web for now. |
| `2021-12-25-jwst-launch` | book | web | Fold into the first pictures: the unfolding is their first paragraph. |
| `2022-06-21-nuri` | book | web | A first for one more country, though the engineer's nightmares are wonderful. |
| `2022-07-12-jwst-first-images` | book | 2 pages | Thousands of galaxies in a speck of sky. |
| `2022-09-26-dart` | book | 1 page | The first time people moved something in the sky on purpose. |
| `2022-11-16-artemis-i` | web | web | Artemis II is the page. |
| `2023-04-20-starship-first-flight` | book | web | Fold into the booster catch: 18 months from explosion to catch. |
| `2023-08-23-chandrayaan-3` | book | 1 page | India lands four years after its last try crashed. The control room is the picture. |
| `2023-09-24-osiris-rex-sample` | book | web | The chemistry of life in a rock that never had any. Close call. |
| `2024-01-19-slim-moon` | web | web | Landed perfectly, on its nose. Funny, but small. |
| `2024-02-22-odysseus-im-1` | web | web | Two tipped-over landers in a row. Both stay on the web. |
| `2024-05-19-ed-dwight` | web | shares a page | Passed over in the 1960s, he flew at 90. |
| `2024-06-05-starliner-crew-flight-test` | web | web | A big story at the time that may fade. Close call. |
| `2024-06-25-change-6-far-side-samples` | book | web | The first rocks from the far side. Close call. |
| `2024-09-12-polaris-dawn` | book | shares a page | A private spacewalk, higher than anyone since Apollo. |
| `2024-10-13-starship-booster-catch` | book | 1 page | A tower caught a rocket in midair. People who don't follow space stopped to watch. |
| `2024-10-14-europa-clipper` | web | web | A handwritten poem on its way to an ocean moon. Close call. |
| `2025-03-02-blue-ghost` | web | web | A sunset filmed from the Moon. Close to making it on the pictures. |
| `2025-04-01-fram2-polar-orbit` | web | web | A record only orbit fans will feel. |
| `2025-11-02-starcloud-1` | web | web | Too new to judge. |
| `2025-11-13-new-glenn-landing` | book | web | No picture that can be printed, and Falcon 9 covers it. |
| `2025-11-25-shenzhou-22-emergency-launch` | web | web | Too new to judge. |
| `2025-11-27-baikonur-pad-damage` | web | web | Too new to judge. |
| `2025-12-20-michaela-benthaus` | web | web | She left the wheelchair behind and floated. Close call. |
| `2026-04-01-artemis-ii` | book | 2 pages | People go back to the Moon, and farther than anyone before. |
| `2026-07-10-long-march-10b-net-catch` | web | web | Falcon 9 and the tower catch cover this. |
| `2026-08-30-roman-telescope` | web | web | Webb is the telescope page. |
| `2026-11-18-voyager-1-light-day` | web | web | So far away its signal takes a day. It could close the Golden Record spread. |
| `2026-11-21-bepicolombo-mercury` | web | web | Mariner 10 is the Mercury page. |
| `2026-11-25-hera-dimorphos` | web | web | Can close DART's page. |
| `2026-11-25-shenzhou-24-pakistan` | web | web | Too new to judge. |
| `2026-12-05-tianwen-2-kamooalewa` | web | web | Too new to judge. |
| `2026-12-22-starship-double-catch` | book | web | Three days old, with no picture that can be printed. Look again right before printing. |
| `future-starship-propellant-transfer` | web | web | You've kept near-term plans out of the book, since they'll date fast. |
| `future-haven-1` | web | web | Near-term plan: it would date the book. |
| `future-artemis-iii` | web | web | Near-term plan: it would date the book. |
| `future-gaganyaan-crewed` | web | web | Near-term plan: it would date the book. |
| `future-xuntian` | web | web | Near-term plan: it would date the book. |
| `future-change-7` | web | web | Near-term plan: it would date the book. |
| `future-plato` | web | web | Near-term plan: it would date the book. |
| `future-orbital-data-centers` | web | web | Near-term plan: it would date the book. |
| `future-uncrewed-moon-landings` | web | web | Near-term plan: it would date the book. |
| `future-artemis-iv` | web | web | Near-term plan. Artemis II's spread can point to it. |
| `future-sr-1-freedom` | web | web | Near-term plan: it would date the book. |
| `future-first-starship-to-mars` | web | web | Near-term plan: it would date the book. |
| `future-apophis-flyby` | web | web | A date readers can look forward to, 13 April 2029. The one near-term event I'd consider. |
| `future-psyche-arrives` | web | web | Near-term plan: it would date the book. |
| `future-moon-reactor` | web | web | Near-term plan: it would date the book. |
| `future-china-moonwalk` | web | web | Near-term plan: it would date the book. |
| `future-jupiter-ocean-moons` | web | web | Near-term plan: it would date the book. |
| `future-iss-deorbit` | web | web | Near-term plan: it would date the book. |
| `future-mmx-phobos-samples` | web | web | Near-term plan: it would date the book. |
| `future-tianwen-3` | web | web | Near-term plan: it would date the book. |
| `future-voyagers-fall-silent` | web | web | Would make a quiet, moving page near the end. Close call. |
| `future-dragonfly-titan` | web | web | Near-term plan: it would date the book. |
| `future-lisa` | web | web | Near-term plan: it would date the book. |
| `future-newathena` | web | web | Near-term plan: it would date the book. |
| `future-habitable-worlds-observatory` | web | web | Near-term plan: it would date the book. |
| `future-debris-cascade` | web | web | A warning rather than an event. The debris stories stay on the web for now. |
| `future-lunar-ice-fuel` | book | shares a page | The Moon as a gas station. Follows from the water found in 2009. |
| `future-asteroid-mining` | book | shares a page | Metal from an asteroid, and a ham operator named Peter who heard the first try. |
| `future-spin-gravity` | book | shares a page | The first step: gravity from spinning. |
| `future-space-solar-power` | web | web | Your rule sends only Someday and the far future to the book, and this one is hard to picture. |
| `future-mass-driver` | book | web | The least vivid of the Someday events. Easy to put back. |
| `future-first-child-born-off-earth` | book | shares a page | Nothing else in the future section is this human. |
| `future-mars-city` | book | shares a page | The dream most readers already have. Von Braun's slide rule plans fit here. |
| `future-oneill-cylinders` | book | shares a page | Whole cities, from a question put to college freshmen. |
| `future-space-elevator` | book | 1 page | A cable to orbit, first imagined by looking at the Eiffel Tower. |
| `future-solar-lens-telescope` | web | web | A wonderful idea that takes a paragraph of physics. |
| `future-interstellar-probe` | book | shares a page | The first thing we send to another star. |
| `future-terraforming-mars` | web | web | The Mars city page covers the dream. |
| `future-generation-ship` | book | shares a page | Goddard sealed this idea in an envelope for an optimist to open. |
| `future-star-lifting` | web | web | Too abstract for a reader who has just met the generation ship. |
| `future-life-outlives-the-sun` | book | 1 page | A billion years of warning, and what we might do with it. |
| `future-settling-the-galaxy` | book | 2 pages | The last spread. It should feel as big as Sputnik felt small. |
