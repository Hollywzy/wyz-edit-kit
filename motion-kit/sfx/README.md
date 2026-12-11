# SFX library (CC0)

Real sound effects for wyz-edit-kit edits. Every sound is **CC0** (public domain): free to use in any video,
paid or not, no credit needed. Source and licence for each one are in `sfx_openverse/licenses.json`.

The installer copies this folder to `~/.claude/motion-kit/sfx/`, where the `sound` skill looks for it.

| Folder / file | What's in it |
|---|---|
| `sfx_openverse/hits/` | 84 trimmed, ready-to-use sounds: `coin_`, `coins_`, `foil_pop_`, `mouse_click_`, `soft_impact_`, `ui_pack_`, `whoosh_` (12 of each, `_00` to `_11`). Mono, 48 kHz, 16-bit WAV. |
| `sfx_openverse/raw/` | The original downloads they were cut from. |
| `sfx_openverse/licenses.json` | Creator, page and licence for every source sound. |
| `scripts/sfx_tools.py` | `pad` makes the slow airy music bed. `place` puts sounds on exact times. |

## Sources

| Sound | Creator | Page |
|---|---|---|
| ui_pack | DesignDean | https://freesound.org/people/DesignDean/sounds/538236 |
| foil_pop | bajko | https://freesound.org/people/bajko/sounds/387895 |
| coins | brunoboselli | https://freesound.org/people/brunoboselli/sounds/341513 |
| coin | Legnalegna55 | https://freesound.org/people/Legnalegna55/sounds/545236 |
| whoosh | Whiplaff | https://freesound.org/people/Whiplaff/sounds/262829 |
| soft_impact | lipalearning | https://freesound.org/people/lipalearning/sounds/427973 |
| mouse_click | tgfcoder | https://freesound.org/people/tgfcoder/sounds/146877 |

## Using it

```bash
# music bed, 30 seconds
python3 scripts/sfx_tools.py pad --dur 30 --out music.wav

# sound effects on exact times
python3 scripts/sfx_tools.py place --cues cues.json --dur 30 --out sfx.wav
```

`cues.json` looks like this:

```json
[
  {"t": 1.25, "file": "ui_pack_07.wav", "fx": "card pops in"},
  {"t": 3.10, "file": "coins_04.wav",   "fx": "price lands", "maxlen": 0.3},
  {"t": 5.00, "file": "soft_impact_01.wav", "fx": "logo lands"}
]
```

House rules: one whoosh per video at most (the tool refuses a second one), varied sounds matched to each graphic,
peaks about -17 dB.

## Adding sounds

Only add **CC0** sounds. Openverse (openverse.org) lets you filter by licence. Put the original in `raw/`, the
trimmed versions in `hits/` as `<type>_NN.wav` (mono, 48 kHz, 16-bit), and add an entry to `licenses.json` with the
same fields as the others.
