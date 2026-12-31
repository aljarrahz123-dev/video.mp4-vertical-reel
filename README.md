# video.mp4-vertical-reel

A 40-second 1080x1920 Arabic reel cut from a longer clip. One idea: a deal that takes under ten seconds.
Black-and-white speaker cutout, word-timed captions, one three.js scene per sentence, and an opening push-in from a desk.

## Status

- Done: the reel is rendered, mixed, checked and exported (1080x1920, 40 s, 30 fps, no music)
- The MP4, the source clip and the cutouts are not in git
- `export.sh` lists every export step in order. The steps were run one by one, never as a single script. `work/finish.sh` does the final assembly and encode

## Second reel: `bond/`

Eight scenes about what one companion owes another. The source clip has no speaker on screen, so two plain stones (green and gold) take that place.
Status: done. Rendered, mixed, checked and exported (1080x1920, 40 s, 30 fps, no music). The MP4 and the source clip are not in git.
`bond/export.sh` renders the frames, then `bash work/finish.sh` (from `bond/`) builds the sound and encodes.
Run the `bond/work/` scripts from `bond/` in this order: `voice.py`, `align.py`, `fa.py`, `edl.py`. `voice.py` needs `UVR-MDX-NET-Voc_FT.onnx` in `models/`, and `bond/reel` is served on port 8124.

## Third reel: `r3/`

An 18-second reel of four lines of poetry. The recitation is kept whole, with only the app sound at the end removed.
Status: done. Rendered, mixed, checked and exported (1080x1920, 18 s, 30 fps, no added music). The MP4 and the source clip are not in git.
`r3/export.sh` renders the frames, then `bash work/finish.sh` (from `r3/`) builds the sound and encodes.

### Realistic version (`r3/real/`)

The four scenes rebuilt in Blender Cycles (path traced, motion blur, soft dissolves). From `r3/`:
`bash real/render.sh` (frames, resumable, takes hours), `node real/caps.js work/caps` (captions, page server on 8125),
`python3 real/grade.py` (dissolves, captions, finishing into `work/full/`), then the desk steps of `export.sh` and `bash work/finish.sh`.

## Layout

| Path | What it is |
|---|---|
| `reel/reel.js` | The seven scenes, captions and renderer. `renderAt(t, samples)` draws any moment |
| `reel/shot.js` | Saves frames: `node shot.js <dir> <samples> <seconds>...` |
| `reel/ui.html`, `ui.js` | The editing screen shown on the monitor |
| `reel/desk.py` | Blender desk: `python3 desk.py -- <ui.png> <out.png> <push 0-1> <samples> <percent>` |
| `work/fa.py` | Aligns each word to the audio, writes `words.json` (needs `align.py` run first) |
| `work/edl.py` | Removes pauses, writes `edl.json`. The reel uses `edl.py .24` |
| `work/matte.py` | Cuts out the speaker, 30 fps |

## Run it

The original clip, models and packages are not in git. Put the clip at `src/video.mp4`, then:

    ./setup.sh
    cd reel && python3 -m http.server 8123 &
    cd reel && NODE_PATH=$(npm root -g) node shot.js ../work/test 8 5.9

`shot.js` and `ui.js` need Playwright with Chromium. Run the `work/` scripts from the repository root.
