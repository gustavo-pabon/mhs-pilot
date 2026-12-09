# Earth's history on one map

The rendered video is [`out/earth-history.mp4`](out/earth-history.mp4). It runs about 4 minutes, starts with the formation of the Earth 4.54 billion years ago, ends today and plays on a
single world map, so you can see what was happening in different places at the same time.

- **The map moves.** Continents drift from scattered early crust through Nuna, Rodinia and Pangaea to today's map. Snowball
  Earth periods turn the planet white, and land turns green once plants spread onto it.
- **Events appear where they happened.** Each event shows up as a pin coloured by region (Africa, Europe, Asia, Americas,
  Oceania, or the whole Earth). For older events, the pin rides on the moving plate, so it appears where that place was at
  the time.
- **The right panel shows what was happening at the same time.** It lists the latest events ("Just happened") and what each
  region was like then ("Meanwhile around the world"). For example, when the first people reach the Americas, Africa,
  Europe, Asia and Oceania are all on screen at once. Before humans exist, the panel tracks continents, life and climate
  instead.
- **The timeline at the bottom changes speed.** Deep time passes in seconds and recent history slows down. The top-right
  corner shows how much time one second of video covers.

## Build

Run these commands inside this folder (Python 3.12):

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python build_video.py                        # -> out/earth-history.mp4 (1920x1080, 24 fps)
.venv/bin/python build_video.py --stills               # a few PNG frames in out/stills/ for checking the layout
.venv/bin/python build_video.py --fps 12 --scale 0.5   # quick low-resolution draft
```

- The first run downloads the plate model (about 6 MB) into `data/` and checks each file against its SHA-256 hash.
- Frames are rendered in parallel (`--jobs`, default all CPUs). FFmpeg is bundled through `imageio-ffmpeg`, so you don't
  need to install it separately.

Edit `events.py` to change the content: events, regional "Meanwhile" summaries, geological units, and the speed of each
stretch of the timeline.

## Sources and caveats

- **Continents from 1.8 billion years ago to today:** Cao, X., et al. (2024), *A deep-time plate model for the last 1.8
  billion years* (EarthByte, [doi:10.5281/zenodo.11536686](https://doi.org/10.5281/zenodo.11536686), CC BY 4.0). It is
  reconstructed with [pyGPlates](https://www.gplates.org).
- **Continents before 1.8 billion years ago are schematic.** Nobody knows where the earliest crust was. The video shows
  cratons appearing and gathering into the 1.8-billion-year configuration.
- **Dates and locations are approximate.** Many are rounded, debated, or both (for example, the oldest evidence of humans
  in the Americas). Use the video to get a sense of scale, not as a reference.
