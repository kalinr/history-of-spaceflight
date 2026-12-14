# Flags

SVG flags shown next to each event's nation (SCHEMA.md, "Actor codes": SVG files, not emoji).

- Country flags (`us.svg`, `cn.svg` and the rest) come from [flag-icons](https://github.com/lipis/flag-icons) 7.8.0, MIT license (`LICENSE-flag-icons.txt`). File names are ISO codes; `build_web.py` maps our actor codes `UK` to `gb` and `CS` (Czechoslovakia, same flag as Czechia) to `cz`.
- `su.svg`, the flag of the Soviet Union, is [from Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Flag_of_the_Soviet_Union.svg) (public domain). Actor code `USSR`.
- No flag is shown for `DE-NAZI` (actors.yaml sets `flag: false`) or for actors without a file here; the name stands alone.

To add one: drop `<code>.svg` here (4:3 works best), or set `flag_file:` on the actor in `data/actors.yaml`.
