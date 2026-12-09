"""Render "Earth's history on one map": an MP4 from the formation of the Earth
to today.

Continents from 1.8 billion years ago to the present come from the Cao et al.
(2024) plate-tectonic reconstruction (EarthByte); older continents are drawn
schematically. Events and the "Meanwhile" panel come from events.py.

Usage (run inside this folder):
    .venv/bin/python build_video.py                  # -> out/earth-history.mp4
    .venv/bin/python build_video.py --stills         # a few PNG frames in out/stills/
    .venv/bin/python build_video.py --fps 12 --scale 0.5   # fast low-res draft
"""

import argparse
import hashlib
import math
import multiprocessing
import textwrap
import urllib.request
from pathlib import Path

import imageio_ffmpeg
import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pygplates
from matplotlib.collections import PolyCollection
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.patches import Rectangle
from pyproj import Proj

import events as ev

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "out"

# Cao et al. (2024) model files, mirrored in EarthByte's GPlately tutorials
# repository (pinned commit) with their SHA-256.
DATA_URL = (
    "https://raw.githubusercontent.com/EarthByte/GPlately-pyGMT-tutorials/"
    "ed9ee24ac9eac42496e5756bc5c089664f200407/data/pmm_cache/cao2024/"
)
DATA_FILES = {
    "1000_0_rotfile.rot": (
        "Rotations/1000_0_rotfile.rot",
        "e13c16ef5b2f8f116f598635e42a126b016b2c615358b499bcc3433f4a3c735c",
    ),
    "1800_1000_rotfile.rot": (
        "Rotations/1800_1000_rotfile.rot",
        "db2a57a8b7c7a08891c19840b6334ffb9c279b6a991a2c2eed099edb23445785",
    ),
    "shapes_coasts.gpmlz": (
        "Coastlines/shapes_coasts.gpmlz",
        "c660bc074aa84b366600d81d7ccf3a45658db81ab8cdd8f6bda26e094c0dc71f",
    ),
    "shapes_continents.gpmlz": (
        "ContinentalPolygons/shapes_continents.gpmlz",
        "6e30de73967f81a403f46370295dec5c0d7ed3ffd80c73d47df926461d949616",
    ),
    "static_polygons.gpmlz": (
        "StaticPolygons/static_polygons.gpmlz",
        "9b30d231157f99f9a7942d073efcb85649b0a6e10e49332637df2386f1b1350f",
    ),
}

MODEL_MAX_MA = 1800  # oldest time the plate model covers
CRUST_START_MA = 4100  # schematic protocontinents start to appear
PIN_SECONDS = 5.0  # how long an event pin stays on the map
LABEL_CHAR_W, LABEL_H = 0.046, 0.085  # pin label size in map units (unit-sphere Robinson)
FEED_SECONDS = 9.0  # how long an event stays in the caption feed
FEED_ROWS = 6

BG = "#0b1020"
OCEAN = "#1f4f86"
OCEAN_ARCHEAN = "#2c5d56"
SHELF = "#3d6f9e"
LAND_BARREN = "#b39a74"
LAND_GREEN = "#6f9650"
ICE = "#e4edf5"
TEXT = "#f2f2f2"
MUTED = "#9aa6b8"

ROBIN = Proj("+proj=robin +lon_0=0 +R=1")  # unit sphere: map is ~5.3 x 2.6 units


def fetch_data():
    DATA.mkdir(exist_ok=True)
    for name, (subpath, sha) in DATA_FILES.items():
        path = DATA / name
        if not path.exists():
            print(f"downloading {subpath}")
            with urllib.request.urlopen(DATA_URL + subpath, timeout=120) as resp:
                path.write_bytes(resp.read())
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != sha:
            path.unlink()
            raise SystemExit(f"{name}: checksum mismatch, deleted; run again")


# --------------------------------------------------------------------------
# Time schedule: which moment (years ago) each video frame shows.


def schedule(fps):
    yas = [ev.SEGMENTS[0][0]] * int(ev.INTRO_SECONDS * fps)
    for start, end, seconds, scale in ev.SEGMENTS:
        n = round(seconds * fps)
        u = np.arange(n) / n
        if scale == "log":
            yas.extend(np.exp(np.log(start) + (np.log(end) - np.log(start)) * u))
        else:
            yas.extend(start + (end - start) * u)
    yas.extend([0.0] * int(ev.OUTRO_SECONDS * fps))
    return np.array(yas)


def event_frames(yas, fps):
    """Frame at which each event appears (first frame at or after its date)."""
    first = int(ev.INTRO_SECONDS * fps)
    timeline = yas[first:]
    frames = []
    for e in ev.EVENTS:
        idx = int(np.argmax(timeline <= e[0] + 1e-6)) if (timeline <= e[0] + 1e-6).any() else len(timeline) - 1
        frames.append(first + idx)
    return frames


def format_time(ya):
    if ya >= 1e9:
        return f"{ya / 1e9:.2f} billion years ago"
    if ya >= 1e6:
        return f"{ya / 1e6:,.0f} million years ago" if ya >= 10e6 else f"{ya / 1e6:.1f} million years ago"
    if ya >= 12_000:
        return f"{round(ya, -2):,.0f} years ago"
    year = round(ev.PRESENT - ya)
    if year <= 0:
        bc = max(1, -year)
        return f"{bc:,} BCE" if bc >= 10_000 else f"{bc} BCE"
    return "Today" if year >= ev.PRESENT else f"{year} CE"


def format_span(years):
    if years >= 1e9:
        return f"{years / 1e9:.1f} billion years"
    if years >= 1e6:
        return f"{years / 1e6:,.0f} million years" if years >= 10e6 else f"{years / 1e6:.1f} million years"
    if years >= 1e4:
        return f"{round(years, -3):,.0f} years"
    if years >= 100:
        return f"{round(years, -1):,.0f} years"
    return f"{max(1, round(years))} years"


def geo_unit(ya):
    name = ev.GEO_UNITS[0][1]
    for start, unit in ev.GEO_UNITS:
        if ya <= start:
            name = unit
    return name


def snowball(ya):
    """0..1 ice cover for the Snowball Earth intervals."""
    for start, end in ev.SNOWBALLS:
        if end <= ya <= start:
            ramp = 0.18 * (start - end)
            return min(1.0, (start - ya) / ramp, (ya - end) / ramp)
    return 0.0


def mix(a, b, f):
    a, b = np.array(matplotlib.colors.to_rgb(a)), np.array(matplotlib.colors.to_rgb(b))
    return tuple(a + (b - a) * float(np.clip(f, 0, 1)))


def smooth(x):
    x = float(np.clip(x, 0, 1))
    return x * x * (3 - 2 * x)


# --------------------------------------------------------------------------
# Geography.


class Earth:
    def __init__(self):
        fetch_data()
        self.rotations = pygplates.RotationModel(
            [str(DATA / "1000_0_rotfile.rot"), str(DATA / "1800_1000_rotfile.rot")]
        )
        self.coasts = pygplates.FeatureCollection(str(DATA / "shapes_coasts.gpmlz"))
        self.continents = pygplates.FeatureCollection(str(DATA / "shapes_continents.gpmlz"))
        self.wrapper = pygplates.DateLineWrapper()
        self._present = None
        self._pin_plates()
        self._schematic_cratons()

    def _pin_plates(self):
        statics = pygplates.FeatureCollection(str(DATA / "static_polygons.gpmlz"))
        partitioner = pygplates.PlatePartitioner(statics, self.rotations)
        self.pin_plate = {}
        for e in ev.EVENTS:
            if e[3] is None:
                continue
            found = partitioner.partition_point(pygplates.PointOnSphere(e[3], e[4]))
            if found is not None:
                self.pin_plate[(e[3], e[4])] = found.get_feature().get_reconstruction_plate_id()

    def _schematic_cratons(self):
        """Continents at 1.8 Ga with a random birth time and drift for the
        schematic growth before the plate model starts."""
        rng = np.random.default_rng(7)
        self.cratons = []
        for geom in self._reconstruct(self.continents, MODEL_MAX_MA):
            pts = geom.to_xyz_array()
            centre = np.array(geom.get_interior_centroid().to_xyz())
            area = geom.get_area()
            # big cratons first; small pieces later
            birth = CRUST_START_MA - rng.uniform(0, 1500) * (1 - min(1.0, area / 0.05)) ** 0.5
            pole = rng.normal(size=3)
            pole /= np.linalg.norm(pole)
            speed = rng.uniform(2.5, 6.0) * rng.choice([-1, 1])  # degrees per 100 Myr
            self.cratons.append((pts, centre, birth, tuple(pole), speed))

    def _reconstruct(self, features, ma):
        out = []
        pygplates.reconstruct(features, self.rotations, out, float(ma))
        return [r.get_reconstructed_geometry() for r in out]

    def project(self, geometries):
        polys = []
        for geom in geometries:
            for wrapped in self.wrapper.wrap(geom, 2.0):
                pts = wrapped.get_exterior_points()
                if len(pts) < 3:
                    continue
                lon = np.array([p.get_longitude() for p in pts])
                lat = np.array([p.get_latitude() for p in pts])
                x, y = ROBIN(lon, lat)
                polys.append(np.column_stack([x, y]))
        return polys

    def present(self):
        if self._present is None:
            self._present = self.project(self._reconstruct(self.continents, 0)), self.project(
                self._reconstruct(self.coasts, 0)
            )
        return self._present

    def at(self, ma):
        if ma < 0.05:
            return self.present()
        return self.project(self._reconstruct(self.continents, ma)), self.project(
            self._reconstruct(self.coasts, ma)
        )

    def schematic(self, ma):
        geoms = []
        for pts, centre, birth, pole, speed in self.cratons:
            if ma >= birth:
                continue
            grow = smooth((birth - ma) / (birth - MODEL_MAX_MA)) ** 0.8
            if grow <= 0.01:
                continue
            shrunk = centre + grow * (pts - centre)
            shrunk /= np.linalg.norm(shrunk, axis=1)[:, None]
            angle = math.radians(speed * (ma - MODEL_MAX_MA) / 100)
            rot = pygplates.FiniteRotation(pygplates.PointOnSphere(pole), angle)
            geoms.append(rot * pygplates.PolygonOnSphere(shrunk))
        return self.project(geoms)

    def pin(self, lat, lon, ma):
        if ma > MODEL_MAX_MA:
            return None
        if ma > 0.05:
            plate = self.pin_plate.get((lat, lon))
            if plate is None:
                return None
            point = self.rotations.get_rotation(float(ma), plate) * pygplates.PointOnSphere(lat, lon)
            lat, lon = point.to_lat_lon()
        x, y = ROBIN(lon, lat)
        return float(x), float(y)


def map_outline():
    lat = np.linspace(-90, 90, 181)
    x1, y1 = ROBIN(np.full_like(lat, -180), lat)
    x2, y2 = ROBIN(np.full_like(lat, 180), lat[::-1])
    return np.column_stack([np.r_[x1, x2], np.r_[y1, y2]])


def graticule():
    lines = []
    for lon in range(-180, 181, 30):
        lat = np.linspace(-90, 90, 91)
        lines.append(np.column_stack(ROBIN(np.full_like(lat, lon), lat)))
    for lat in range(-60, 61, 30):
        lon = np.linspace(-180, 180, 181)
        lines.append(np.column_stack(ROBIN(lon, np.full_like(lon, lat))))
    return lines


# --------------------------------------------------------------------------
# Frame drawing.


class Renderer:
    def __init__(self, fps, scale):
        self.fps = fps
        self.yas = schedule(fps)
        self.ev_frames = event_frames(self.yas, fps)
        self.earth = Earth()
        self.outline = map_outline()
        self.grid = graticule()
        rng = np.random.default_rng(3)
        self.lava = [rng.random((24, 48)) for _ in range(2)]
        self.scale = scale
        self.fig = plt.figure(figsize=(19.2, 10.8), dpi=100 * scale, facecolor=BG)
        self.seg_frames = self._segment_frames()
        theia = [i for i, e in enumerate(ev.EVENTS) if "Theia" in e[2]]
        self.theia_frame = self.ev_frames[theia[0]] if theia else -1

    def _segment_frames(self):
        edges = [int(ev.INTRO_SECONDS * self.fps)]
        for seg in ev.SEGMENTS:
            edges.append(edges[-1] + round(seg[2] * self.fps))
        return edges

    def frame(self, f):
        fig = self.fig
        fig.clf()
        ya = float(self.yas[f])
        ma = ya / 1e6
        self.draw_map(fig, f, ya, ma)
        self.draw_header(fig, f, ya)
        self.draw_panel(fig, f, ya)
        self.draw_timeline(fig, f)
        self.draw_cards(fig, f)
        fig.canvas.draw()
        return np.asarray(fig.canvas.buffer_rgba())[:, :, :3].copy()

    # -- map ---------------------------------------------------------------
    def draw_map(self, fig, f, ya, ma):
        ax = fig.add_axes([0.005, 0.17, 0.69, 0.71])
        ax.set_axis_off()
        ax.set_aspect("equal")
        xmax, ymax = self.outline[:, 0].max(), self.outline[:, 1].max()
        ax.set_xlim(-xmax * 1.01, xmax * 1.01)
        ax.set_ylim(-ymax * 1.02, ymax * 1.02)

        ice = snowball(ya)
        archean = smooth((ma - 1800) / 700)
        ocean = mix(mix(OCEAN, OCEAN_ARCHEAN, archean), ICE, 0.85 * ice)
        boundary = MplPolygon(self.outline, closed=True, facecolor=ocean, edgecolor="#8fa3bf", lw=1.2, zorder=1)
        ax.add_patch(boundary)
        for line in self.grid:
            ax.plot(line[:, 0], line[:, 1], color="white", alpha=0.07, lw=0.6, zorder=2)

        green = smooth((470 - ma) / 110)
        land = mix(mix(LAND_BARREN, LAND_GREEN, green), ICE, 0.8 * ice)
        shelf = mix(SHELF, ICE, 0.7 * ice)
        if ma > MODEL_MAX_MA:
            cratons = self.earth.schematic(ma)
            ax.add_collection(PolyCollection(cratons, facecolor=land, edgecolor=mix(land, "black", 0.3), lw=0.4, zorder=3))
        else:
            continents, coasts = self.earth.at(ma)
            fade = smooth((MODEL_MAX_MA - ma) / 60)
            ax.add_collection(PolyCollection(continents, facecolor=mix(land, shelf, fade), edgecolor="none", zorder=3))
            ax.add_collection(
                PolyCollection(
                    coasts, facecolor=land, edgecolor=land, lw=0.4, alpha=fade, zorder=4
                )
            )

        # magma ocean, cooling between 4.45 and 4.1 Ga
        lava_alpha = smooth((ma - 4100) / 350)
        if lava_alpha > 0:
            phase = f / self.fps * 0.8
            field = 0.5 + 0.5 * (np.cos(phase) * (self.lava[0] - 0.5) + np.sin(phase) * (self.lava[1] - 0.5)) * 1.6
            img = ax.imshow(
                field, cmap="inferno", vmin=-0.1, vmax=1.1, extent=(-xmax, xmax, -ymax, ymax),
                interpolation="bicubic", alpha=lava_alpha, zorder=5,
            )
            img.set_clip_path(boundary)
        if self.theia_frame >= 0:
            dt = (f - self.theia_frame) / self.fps
            if 0 <= dt < 2.0:
                flash = MplPolygon(self.outline, closed=True, facecolor="white", alpha=(1 - dt / 2) ** 2, zorder=6)
                ax.add_patch(flash)

        if ma > MODEL_MAX_MA - 40:
            note = "Schematic: continents older than 1.8 billion years cannot be mapped reliably"
            if ma <= MODEL_MAX_MA:
                note = "Continents reconstructed from 1.8 billion years ago (Cao et al. 2024 plate model)"
            alpha = 1.0 if ma > MODEL_MAX_MA else smooth((ma - (MODEL_MAX_MA - 40)) / 40)
            ax.text(0, -ymax * 1.0, note, ha="center", va="top", color=MUTED, fontsize=12, alpha=alpha, zorder=9)

        self.draw_pins(ax, f, ma)

    def draw_pins(self, ax, f, ma):
        xmax = self.outline[:, 0].max()
        boxes = []  # label boxes already placed (x0, y0, x1, y1), newest first
        live = [(e, f0) for e, f0 in zip(ev.EVENTS, self.ev_frames) if e[3] is not None and 0 <= f - f0 < PIN_SECONDS * self.fps]
        for e, f0 in reversed(live):
            xy = self.earth.pin(e[3], e[4], ma)
            if xy is None:
                continue
            age = (f - f0) / self.fps
            alpha = min(1.0, age / 0.3, (PIN_SECONDS - age) / 1.0)
            colour = ev.REGIONS[e[1]][1]
            pulse = 1 + 1.5 * max(0.0, 1 - age / 0.8)
            ax.scatter(*xy, s=260 * pulse, facecolor="none", edgecolor=colour, lw=2, alpha=alpha * 0.6, zorder=10)
            ax.scatter(*xy, s=60, color=colour, edgecolor="black", lw=0.8, alpha=alpha, zorder=11)
            label = shorten(e[2], 40)
            width, height = LABEL_CHAR_W * len(label), LABEL_H
            x, y = xy
            for dx, dy in [(1, 0), (-1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1), (0, 1.3), (0, -1.3)]:
                if dx > 0:
                    x0 = x + 0.05
                elif dx < 0:
                    x0 = x - 0.05 - width
                else:
                    x0 = x - width / 2
                y0 = y + dy * height - height / 2
                box = (x0, y0, x0 + width, y0 + height)
                inside = -xmax <= box[0] and box[2] <= xmax
                if inside and not any(overlaps(box, other) for other in boxes):
                    boxes.append(box)
                    ax.text(
                        x0, y0 + height / 2, label, color="white", fontsize=12.5, fontweight="bold",
                        alpha=alpha, zorder=12, va="center", ha="left",
                        path_effects=[pe.withStroke(linewidth=3.5, foreground="black")],
                    )
                    break

    # -- header ------------------------------------------------------------
    def draw_header(self, fig, f, ya):
        fig.text(0.015, 0.955, "EARTH'S HISTORY ON ONE MAP", color=MUTED, fontsize=15, fontweight="bold", va="center")
        fig.text(0.015, 0.92, "From the formation of the planet to today", color=MUTED, fontsize=12, va="center")
        fig.text(0.42, 0.94, format_time(ya), color=TEXT, fontsize=38, fontweight="bold", ha="center", va="center")
        fig.text(0.42, 0.89, geo_unit(ya), color="#ffd27f", fontsize=16, ha="center", va="center")
        rate = self.rate(f)
        if rate:
            fig.text(0.685, 0.94, "1 second of video =", color=MUTED, fontsize=12, ha="right", va="center")
            fig.text(0.685, 0.905, rate, color=TEXT, fontsize=17, fontweight="bold", ha="right", va="center")

    def rate(self, f):
        lo, hi = max(0, f - 1), min(len(self.yas) - 1, f + 1)
        per_frame = (self.yas[lo] - self.yas[hi]) / max(1, hi - lo)
        if per_frame <= 0:
            return None
        return format_span(per_frame * self.fps)

    # -- "Meanwhile" panel ---------------------------------------------------
    def draw_panel(self, fig, f, ya):
        ax = fig.add_axes([0.705, 0.17, 0.285, 0.81])
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.add_patch(Rectangle((0, 0), 1, 1, facecolor="#121a30", edgecolor="#2b3a5a", lw=1))

        # latest events, newest on top
        ax.text(0.04, 0.975, "JUST HAPPENED", color="#ffd27f", fontsize=15, fontweight="bold", va="top")
        shown = [
            (e, f0) for e, f0 in zip(ev.EVENTS, self.ev_frames)
            if 0 <= (f - f0) / self.fps < FEED_SECONDS
        ][-FEED_ROWS:]
        y = 0.925
        for e, f0 in reversed(shown):
            if y < 0.56:
                break
            age = (f - f0) / self.fps
            alpha = min(1.0, age / 0.3, (FEED_SECONDS - age) / 1.5)
            name, colour = ev.REGIONS[e[1]]
            ax.text(0.04, y, f"{name.upper()}  ·  {short_date(e[0])}", color=colour, fontsize=11.5,
                    fontweight="bold", alpha=alpha, va="top")
            ax.text(0.04, y - 0.024, textwrap.fill(e[2], 44), color=TEXT, fontsize=13.5, alpha=alpha, va="top",
                    linespacing=1.15)
            y -= 0.083 if len(e[2]) > 44 else 0.06

        top = 0.49
        ax.plot([0.04, 0.96], [top + 0.025, top + 0.025], color="#2b3a5a", lw=1)
        human = ya <= ev.HUMAN_ERA_YA
        title = "MEANWHILE AROUND THE WORLD" if human else "WHAT THE PLANET WAS LIKE"
        ax.text(0.04, top, title, color="#ffd27f", fontsize=15, fontweight="bold", va="top")
        tracks = ev.REGION_TRACKS if human else ev.DEEP_TRACKS
        row_h = (top - 0.05) / len(tracks)
        for i, (name, spans) in enumerate(tracks.items()):
            y = top - 0.045 - i * row_h
            colour = ev.REGIONS[ev.REGION_TRACK_TAGS[name]][1] if human else "#ffffff"
            text = current_span(spans, ya)
            ax.add_patch(Rectangle((0.04, y - row_h + 0.012), 0.01, row_h - 0.016, color=colour))
            ax.text(0.07, y, name.upper(), color=colour, fontsize=12, fontweight="bold", va="top")
            ax.text(0.07, y - 0.025, textwrap.fill(text, 42), color=TEXT, fontsize=14, va="top", linespacing=1.15)

    # -- timeline ------------------------------------------------------------
    def draw_timeline(self, fig, f):
        ax = fig.add_axes([0.03, 0.035, 0.94, 0.1])
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        start, end = self.seg_frames[0], self.seg_frames[-1]
        span = end - start
        colours = ["#7a3b2e", "#8a5a2b", "#3f6f4a", "#356a8a", "#5b4a8a", "#7a4a7a", "#8a4a55"]
        for i in range(len(ev.SEGMENTS)):
            x0 = (self.seg_frames[i] - start) / span
            x1 = (self.seg_frames[i + 1] - start) / span
            ax.add_patch(Rectangle((x0, 0.45), x1 - x0, 0.3, color=colours[i % len(colours)], alpha=0.9))
            ax.plot([x0, x0], [0.4, 0.8], color="white", lw=1, alpha=0.6)
            ax.text(x0, 0.25, ev.TIMELINE_TICKS[i], color=MUTED, fontsize=11.5, ha="left" if i == 0 else "center", va="center")
        ax.text(1, 0.25, ev.TIMELINE_TICKS[-1], color=MUTED, fontsize=11.5, ha="right", va="center")
        ax.text(
            0, 0.95, "Timeline (not to scale: each stretch runs at its own speed, shown top right)",
            color=MUTED, fontsize=11, va="center",
        )
        pos = float(np.clip((f - start) / span, 0, 1))
        ax.add_patch(Rectangle((0, 0.45), pos, 0.3, color="white", alpha=0.18))
        ax.plot([pos, pos], [0.35, 0.85], color="#ffd27f", lw=3)
        ax.scatter([pos], [0.6], s=90, color="#ffd27f", zorder=5)

    # -- captions, intro and outro --------------------------------------------
    def draw_cards(self, fig, f):
        intro_end = int(ev.INTRO_SECONDS * self.fps)
        if f < intro_end + self.fps:
            alpha = min(1.0, (intro_end + self.fps - f) / self.fps)
            self.card(fig, alpha, "Earth's history on one map",
                      "4.54 billion years of continents, life and people.\n"
                      "Watch what was happening in Africa, Europe, Asia,\nthe Americas and Oceania at the same moment.")
        outro_start = len(self.yas) - int(ev.OUTRO_SECONDS * self.fps)
        if f >= outro_start + self.fps:
            alpha = min(1.0, (f - outro_start - self.fps) / self.fps)
            self.card(fig, alpha, "If Earth's history were a single day…", day_clock_text())

    def card(self, fig, alpha, title, body):
        ax = fig.add_axes([0.12, 0.33, 0.46, 0.42])
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=BG, edgecolor="#ffd27f", lw=2, alpha=0.88 * alpha))
        ax.text(0.5, 0.82, title, color="#ffd27f", fontsize=26, fontweight="bold", ha="center", va="center", alpha=alpha)
        ax.text(0.5, 0.42, body, color=TEXT, fontsize=16, ha="center", va="center", alpha=alpha, linespacing=1.6)
        ax.text(0.5, 0.06, "Plate model: Cao et al. (2024), EarthByte · dates are rounded estimates",
                color=MUTED, fontsize=11, ha="center", va="center", alpha=alpha)


def day_clock_text():
    total = 4.54e9
    lines = []
    for label, ya in [
        ("First life", 3.7e9),
        ("First animals", 575e6),
        ("Dinosaurs die out", 66e6),
        ("Homo sapiens appears", 300e3),
        ("First Americans", 23e3),
        ("Writing is invented", 5.2e3),
        ("Columbus reaches America", ev.ce(1492)),
    ]:
        seconds_left = ya / total * 86400
        clock = 86400 - seconds_left
        if seconds_left >= 60:
            when = f"at {int(clock // 3600):02d}:{int(clock % 3600 // 60):02d}"
        else:
            when = f"{seconds_left:.2f} s before midnight" if seconds_left < 1 else f"{seconds_left:.0f} s before midnight"
        lines.append(f"{label}: {when}")
    return "\n".join(lines)


def overlaps(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def current_span(spans, ya):
    for start, end, text in spans:
        if end <= ya <= start:
            return text
    return spans[-1][2] if ya < spans[-1][1] else ""


def shorten(text, n):
    text = text.split(":")[0] if len(text) > n and ":" in text else text
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def short_date(ya):
    if ya >= 1e9:
        return f"{ya / 1e9:.2f} Ga"
    if ya >= 1e6:
        return f"{ya / 1e6:g} Ma"
    if ya >= 12_000:
        return f"{ya / 1e3:g} ka"
    year = round(ev.PRESENT - ya)
    return f"{max(1, -year)} BCE" if year <= 0 else f"{year}"


# --------------------------------------------------------------------------
# Parallel rendering.

_renderer = None


def _init(fps, scale):
    global _renderer
    _renderer = Renderer(fps, scale)


def _render(f):
    return _renderer.frame(f).tobytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--scale", type=float, default=1.0, help="1.0 = 1920x1080")
    parser.add_argument("--crf", type=int, default=24, help="x264 quality (lower = better/larger)")
    parser.add_argument("--jobs", type=int, default=multiprocessing.cpu_count())
    parser.add_argument("--stills", action="store_true", help="render a few PNG frames instead of the video")
    parser.add_argument("--out", type=Path, default=OUT / "earth-history.mp4")
    args = parser.parse_args()

    fetch_data()
    OUT.mkdir(exist_ok=True)
    n = len(schedule(args.fps))
    size = (int(1920 * args.scale), int(1080 * args.scale))

    if args.stills:
        stills = OUT / "stills"
        stills.mkdir(exist_ok=True)
        r = Renderer(args.fps, args.scale)
        picks = [2, *[(a + b) // 2 for a, b in zip(r.seg_frames, r.seg_frames[1:])], *r.seg_frames[1:-1], n - 1]
        for f in sorted(set(picks)):
            plt.imsave(stills / f"frame-{f:05d}.png", r.frame(f))
            print(f"frame {f}: {format_time(r.yas[f])}")
        return

    writer = imageio_ffmpeg.write_frames(
        str(args.out), size, fps=args.fps, codec="libx264", quality=None, macro_block_size=8,
        output_params=["-crf", str(args.crf), "-preset", "slow", "-movflags", "+faststart"],
    )
    writer.send(None)
    with multiprocessing.Pool(args.jobs, initializer=_init, initargs=(args.fps, args.scale)) as pool:
        for i, frame in enumerate(pool.imap(_render, range(n), chunksize=4)):
            writer.send(frame)
            if i % (args.fps * 10) == 0:
                print(f"{i}/{n} frames")
    writer.close()
    print(f"wrote {args.out} ({n / args.fps:.0f} s)")


if __name__ == "__main__":
    main()
