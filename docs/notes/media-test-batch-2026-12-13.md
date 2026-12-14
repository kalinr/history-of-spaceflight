# Phase 2 test batch: findings (13 Dec 2026)

Eight events, picked to cover different eras, agencies and kinds of story. Candidates are in each event's `media` list; Kalin picks on the review page.

| Event | Found | Wanted | People : hardware | Book-size stills | What's hard |
|---|---|---|---|---|---|
| Sputnik 1 | 5 | 2 | 3 : 3 | 3 | Satellite photos are replicas; no free people photo from Oct 1957 yet |
| Gagarin | 6 | 5 | 5 : 5 | 2 | Soviet-era copyright; real capsule only at 1024 px; no free launch film |
| Mercury 13 hearing | 0 | 6 | 5 : 0 | 0 | All people; the hearing record is the only other image |
| Apollo 8 | 10 | 3 | 6 : 1 | 7 | Nothing: all NASA, public domain, plus a 4K Earthrise video |
| Challenger | 9 | 5 | 6 : 5 | 6 | Two items show the loss itself; Kalin to decide where they belong |
| Yang Liwei | 4 | 4 | 3 : 3 | 0 | Free photos of Yang only as 1280×720 video frames; Xinhua/CMSA need permission |
| Hayabusa | 6 | 4 | 3 : 1 | 1 | JAXA images restricted (no cropping; publications need an application) |
| Falcon 9 lands | 4 | 4 | 3 : 5 | 4 | SpaceX's CC0 photos are all hardware; people shots are webcast or news |

## What each source gave

- **NASA Image and Video Library:** the best source by far for NASA events: public domain, originals at 3,000–8,000 px, and good team and crowd shots (Mission Control, recovery crews, the Ellington crowd, the Day of Remembrance). Older items don't list their size, so `media_lookup.py` reads it from the first bytes of the original file. Its video search is thin for historical footage; Commons often has the same NASA films.
- **NASA Scientific Visualization Studio:** 4K reconstructions (Earthrise). Its host isn't open to the workspace, so sizes come from the SVS page.
- **Wikimedia Commons:** the only free source for Soviet, Chinese and Japanese events, and for museum photos. Licenses vary per file (CC BY-SA from museum visitors, CC0 from SpaceX's Flickr in 2015, CC BY 3.0 for China News Service video frames, PD for NASA and US government files). The API throttles this workspace hard (each search costs about 30 seconds), and the thumbnail server refuses scripts that ask for uncached sizes, so the review export asks for the common 330 px size first.
- **JAXA:** its site terms allow non-commercial use with credit, but forbid cropping and alteration, and publications (the book) need an application through JAXA Digital Archives. Photos of people need JAXA's permission. Recorded as `restricted`.
- **SpaceX:** its Flickr photos from December 2015 were released as CC0 (Commons recorded this at upload; SpaceX later moved to other licenses). Webcast footage needs permission.
- **China:** Xinhua and the China Manned Space Agency need permission. China News Service puts some video on YouTube under CC BY 3.0, and Commons has frames from it (small).
- **Soviet era:** Commons' RIA Novosti donation (CC BY-SA 3.0) is the best bet for people and crowds. Russian newsreel footage (Net-Film) is likely restricted.

## Process notes for the decade batches

- A spec of about 10 lines per event (ref, subject, caption, note) plus `media_add.py` fills in every URL, size, credit and license from the APIs, so nothing is copied by hand.
- Search NASA first, then Commons with one batched query per idea. Look at thumbnails of anything uncertain before proposing it (several Commons files turned out to be different from their titles suggest).
- Crowds and teams are worth hunting for on purpose: they're how most events meet the "people as much as machines" rule without photos of named people.
- Captions are first drafts, in our own words; they'll be polished with the web text in Phase 3.
