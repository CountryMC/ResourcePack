# City and state icon candidates

Six review candidates generated individually with the built-in `image_gen`
tool. The style reference is `design/account-icons/upright-source.png`.
Exact generation prompts and the flag refinement are saved in `prompts.json`.

City 1 is a cluster of houses; city 2 is a town hall; city 3 is a city gate.
State 1 is a crowned shield; state 2 is a fictional purple standard with a gold
diamond; state 3 is a territory with a flag.

Each `*-source.png` is saved generated artwork. Regenerate the tightly cropped
transparent 16×16 exports and comparison with:

```sh
python3 tools/export_civic_icon_candidates.py
```

`comparison.png` shows a nearest-neighbour enlargement and native-size sample
of every candidate. `civic-icons-16x16.zip` contains all six PNG exports and the
comparison.

The approved selections are recorded in `selected.json`: city 1 replaces
`city.png` (`Ꭺ`, U+13AA), and state 3 replaces `gos.png` (`Ꭻ`, U+13AB).
Run `python3 tools/generate_civic_icons.py` to regenerate the installed textures
from their saved source artwork. Existing font registrations, height 8 and
ascent 8 are preserved.
