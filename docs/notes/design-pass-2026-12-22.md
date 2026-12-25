# Visual design pass, 2026-12-22

Kalin: "Let's do a visual design pass on this. What can we do to make things look better without
making anything less understandable or usable?"

**The idea:** the design was always meant to be "the blue of the atmosphere's thin edge seen from
orbit", but it was built as a wide slab of flat blue. Now the top of every page is black space, the
atmosphere is a thin curved edge (one CSS gradient, no image), and reading happens on the ground
below it. Type, accent color, wording, links and page structure are unchanged.

**Looks**
- Cover: Earthrise fills the right two thirds and fades into the same black as the header.
- Event pages, threads, teachers, card game and the rest: black header ending in the horizon.
- Threads page: a picture beside each thread (`thread_pictures` in `web/site.yaml`; Claude's picks).
- Earlier and Later at the bottom of an event page show that event's picture.

**Easier to use**
- Timeline: book events (tier 6) get a larger picture and a solid dot, so a long decade
  can be skimmed. The line down each decade is unbroken.
- Phones: an event's words run the full width instead of a narrow strip beside the picture.
- Cropped pictures keep the top of a tall photo, so faces aren't cut off.
- Story text on event pages is 18px (was 17).

**Fixed on the way**
- The cover title's "y" ran into the "f" under it.
- Timeline dots were nearly invisible in dark mode (`--blue` now lightens there).
- Counters no longer split a number from its unit ("49 years, 4 / months").
- Event pages printed their titles in pale grey; they print dark now.

**Checked:** 320 to 2560px wide with no sideways scrolling, light and dark, edit mode, printing, no script errors.
The timeline is about 3 percent longer on a phone and 6 percent longer on a desktop.

**Kalin, same day:** liked everything except the different title sizes, so every timeline title is
one size again (the original one), and the rest went onto the whole site.

**Changed 2026-12-25 (Kalin):** every timeline picture is one size, whether or not the event is in the book. It's the larger size: 3:2 at the right on wide screens (300px on a full-width page), 16:9 above the title on phones. The timeline gets about 6 percent longer on a computer and 22 percent on a phone; all at the small size would have been 13 percent shorter on a phone. Book events still have the solid dot. Thread pages use the same rows, so they changed too.
