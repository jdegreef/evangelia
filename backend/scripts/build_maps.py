"""Draw the maps in frontend/static/maps/ (Jesus' ministry and Paul's journeys).

    python backend/scripts/build_maps.py <folder with the GeoJSON files>

One SVG per map and language, <map>-<language>.svg. The land and water are
Natural Earth's (public domain), 1:10m, from
https://github.com/nvkelso/natural-earth-vector/tree/master/geojson :
ne_10m_land, ne_10m_lakes and ne_10m_rivers_lake_centerlines. Places are at
their usual identified sites; routes join the places Acts names, and the way
between two of them is a guess. To add a language, add its column to NAMES and
run this again.
"""

import json
import math
import sys
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "frontend" / "static" / "maps"
LANGUAGES = ("en", "es", "pt", "zh", "hi")
WIDTH = 600

# The family palette's paper tones: a printed map, the same by lamplight.
LAND, SEA, SHORE, INK, SOFT, ROUTE, PAPER = (
    "#f3ead8", "#cddcdc", "#a9b8b4", "#2b2620", "#7d7362", "#8c2f2b", "#fffaf0",
)  # fmt: skip

# id: (latitude, longitude, English, Spanish, Portuguese, Chinese, Hindi)
NAMES = {
    # The land of the Gospels
    "nazareth": (32.70, 35.30, "Nazareth", "Nazaret", "Nazaré", "拿撒勒", "नासरत"),
    "capernaum": (32.881, 35.575, "Capernaum", "Cafarnaúm", "Cafarnaum", "迦百农", "कफ़रनहूम"),
    "cana": (32.82, 35.30, "Cana", "Caná", "Caná", "迦拿", "काना"),
    "nain": (32.63, 35.35, "Nain", "Naín", "Naim", "拿因", "नाईन"),
    "philippi-c": (33.248, 35.694, "Caesarea Philippi", "Cesarea de Filipo", "Cesareia de Filipe", "凯撒利亚腓立比", "कैसरिया फिलिप्पी"),
    "sychar": (32.21, 35.285, "Sychar", "Sicar", "Sicar", "叙加", "सूखार"),
    "jericho": (31.87, 35.444, "Jericho", "Jericó", "Jericó", "耶利哥", "यरीहो"),
    "bethlehem": (31.705, 35.205, "Bethlehem", "Belén", "Belém", "伯利恒", "बैतलहम"),
    "baptism": (31.837, 35.55, "Baptism", "Bautismo", "Batismo", "受洗处", "बपतिस्मा"),
    "jerusalem": (31.777, 35.235, "Jerusalem", "Jerusalén", "Jerusalém", "耶路撒冷", "यरूशलेम"),
    "tyre": (33.27, 35.20, "Tyre", "Tiro", "Tiro", "推罗", "सूर"),
    "sidon": (33.56, 35.37, "Sidon", "Sidón", "Sidom", "西顿", "सैदा"),
    # Paul
    "antioch": (36.20, 36.16, "Antioch", "Antioquía", "Antioquia", "安提阿", "अन्ताकिया"),
    "seleucia": (36.12, 35.93, "Seleucia", "Seleucia", "Selêucia", "西流基", "सिलूकिया"),
    "salamis": (35.185, 33.90, "Salamis", "Salamina", "Salamina", "撒拉米", "सलमीस"),
    "paphos": (34.757, 32.41, "Paphos", "Pafos", "Pafos", "帕弗", "पाफ़ुस"),
    "perga": (36.961, 30.853, "Perga", "Perge", "Perge", "别加", "पिरगा"),
    "attalia": (36.885, 30.70, "Attalia", "Atalia", "Atália", "亚大利", "अत्तलिया"),
    "antioch-p": (38.306, 31.189, "Pisidian Antioch", "Antioquía de Pisidia", "Antioquia da Pisídia", "彼西底的安提阿", "पिसिदिया का अन्ताकिया"),
    "iconium": (37.87, 32.49, "Iconium", "Iconio", "Icônio", "以哥念", "इकुनियुम"),
    "lystra": (37.60, 32.34, "Lystra", "Listra", "Listra", "路司得", "लुस्त्रा"),
    "derbe": (37.35, 33.36, "Derbe", "Derbe", "Derbe", "特庇", "दिरबे"),
    "troas": (39.75, 26.16, "Troas", "Troas", "Trôade", "特罗亚", "त्रोआस"),
    "samothrace": (40.47, 25.52, "Samothrace", "Samotracia", "Samotrácia", "撒摩特喇", "सामोथ्राके"),
    "neapolis": (40.935, 24.41, "Neapolis", "Neápolis", "Neápolis", "尼亚坡里", "नियापुलिस"),
    "philippi": (41.013, 24.286, "Philippi", "Filipos", "Filipos", "腓立比", "फिलिप्पी"),
    "thessalonica": (40.64, 22.94, "Thessalonica", "Tesalónica", "Tessalônica", "帖撒罗尼迦", "थिस्सलुनीके"),
    "berea": (40.52, 22.20, "Berea", "Berea", "Bereia", "庇哩亚", "बिरीया"),
    "athens": (37.97, 23.72, "Athens", "Atenas", "Atenas", "雅典", "एथेंस"),
    "corinth": (37.906, 22.88, "Corinth", "Corinto", "Corinto", "哥林多", "कुरिन्थुस"),
    "ephesus": (37.94, 27.34, "Ephesus", "Éfeso", "Éfeso", "以弗所", "इफिसुस"),
    "miletus": (37.53, 27.28, "Miletus", "Mileto", "Mileto", "米利都", "मीलेतुस"),
    "rhodes": (36.44, 28.22, "Rhodes", "Rodas", "Rodes", "罗得岛", "रुदुस"),
    "patara": (36.26, 29.31, "Patara", "Pátara", "Pátara", "帕大喇", "पतरा"),
    "caesarea": (32.50, 34.89, "Caesarea", "Cesarea", "Cesareia", "凯撒利亚", "कैसरिया"),
    "myra": (36.26, 29.985, "Myra", "Mira", "Mirra", "每拉", "मूरा"),
    "fair-havens": (34.93, 24.75, "Fair Havens", "Buenos Puertos", "Bons Portos", "美港", "सुंदर बंदरगाह"),
    "malta": (35.93, 14.42, "Malta", "Malta", "Malta", "马耳他", "माल्टा"),
    "syracuse": (37.06, 15.29, "Syracuse", "Siracusa", "Siracusa", "叙拉古", "सुरकूसा"),
    "rhegium": (38.11, 15.65, "Rhegium", "Regio", "Régio", "利基翁", "रेगियुम"),
    "puteoli": (40.82, 14.12, "Puteoli", "Puteoli", "Putéoli", "部丢利", "पुतियुली"),
    "rome": (41.89, 12.48, "Rome", "Roma", "Roma", "罗马", "रोम"),
    # Regions and seas: names only
    "GALILEE": (32.99, 35.29, "GALILEE", "GALILEA", "GALILEIA", "加利利", "गलील"),
    "SAMARIA": (32.36, 35.13, "SAMARIA", "SAMARIA", "SAMARIA", "撒玛利亚", "सामरिया"),
    "JUDEA": (31.60, 34.93, "JUDEA", "JUDEA", "JUDEIA", "犹太", "यहूदिया"),
    "DECAPOLIS": (32.45, 35.96, "DECAPOLIS", "DECÁPOLIS", "DECÁPOLIS", "低加波利", "दिकापुलिस"),
    "PEREA": (32.05, 35.80, "PEREA", "PEREA", "PEREIA", "比利亚", "पेरिया"),
    "CYPRUS": (35.02, 33.12, "CYPRUS", "CHIPRE", "CHIPRE", "塞浦路斯", "कुप्रुस"),
    "GALATIA": (38.75, 32.90, "GALATIA", "GALACIA", "GALÁCIA", "加拉太", "गलातिया"),
    "GALATIA2": (39.2, 32.6, "GALATIA", "GALACIA", "GALÁCIA", "加拉太", "गलातिया"),
    "ASIA": (38.75, 28.75, "ASIA", "ASIA", "ÁSIA", "亚细亚", "आसिया"),
    "MACEDONIA": (41.65, 21.2, "MACEDONIA", "MACEDONIA", "MACEDÔNIA", "马其顿", "मकिदुनिया"),
    "ITALY": (41.55, 14.55, "ITALY", "ITALIA", "ITÁLIA", "意大利", "इटली"),
    "CRETE": (35.62, 24.9, "CRETE", "CRETA", "CRETA", "克里特", "क्रेते"),
    "med": (32.52, 34.52, "Mediterranean Sea", "Mar Mediterráneo", "Mar Mediterrâneo", "地中海", "भूमध्य सागर"),
    "med1": (34.15, 34.3, "Mediterranean Sea", "Mar Mediterráneo", "Mar Mediterrâneo", "地中海", "भूमध्य सागर"),
    "med2": (33.4, 27.5, "Mediterranean Sea", "Mar Mediterráneo", "Mar Mediterrâneo", "地中海", "भूमध्य सागर"),
    "med4": (33.5, 18.5, "Mediterranean Sea", "Mar Mediterráneo", "Mar Mediterrâneo", "地中海", "भूमध्य सागर"),
    "galilee-sea": (32.77, 35.70, "Sea of Galilee", "Mar de Galilea", "Mar da Galileia", "加利利湖", "गलील की झील"),
    "jordan": (32.27, 35.60, "River Jordan", "Río Jordán", "Rio Jordão", "约旦河", "यरदन नदी"),
    "dead": (31.36, 35.56, "Dead Sea", "Mar Muerto", "Mar Morto", "死海", "मृत सागर"),
}  # fmt: skip

# A map is shown as an image, so it can't use the site's web fonts: Chinese
# and Hindi names come from the reader's own fonts, upright (neither script
# has italics) and, for Devanagari, without the tracking that would break its
# joined letters apart.
SCRIPT_STYLE = {
    "zh": "text{font-family:Georgia,'Songti SC','STSong','Noto Serif CJK SC','Noto Serif SC','SimSun',serif}"
    ".w{font-style:normal}",
    "hi": "text{font-family:Georgia,'Noto Serif Devanagari','Kohinoor Devanagari','Mangal','Nirmala UI',serif}"
    ".r{letter-spacing:0}.w{font-style:normal}",
}
LINE = {"en": 0, "es": 1, "pt": 2, "zh": 3, "hi": 4}
WAY_OUT = ("Way out", "Ida", "Ida", "去程", "जाते समय")
WAY_BACK = ("Way back", "Regreso", "Volta", "回程", "लौटते समय")

# box: west, south, east, north. places: id -> where its name goes (r l t b, or
# tr tl br bl). A route point is a place or a (latitude, longitude) at sea.
MAPS = {
    "jesus-ministry": {
        "box": (34.25, 31.15, 36.25, 33.72),
        "places": {
            "nazareth": "l", "capernaum": "tr", "cana": "l", "nain": "r",
            "philippi-c": "r", "sychar": "r", "jericho": "t", "bethlehem": "b",
            "baptism": "r", "jerusalem": "l", "tyre": "r", "sidon": "r",
        },
        "regions": ["GALILEE", "SAMARIA", "JUDEA", "DECAPOLIS", "PEREA"],
        "waters": ["med", "galilee-sea", "jordan", "dead"],
        "routes": [],
    },
    "paul-journey-1": {
        "box": (29.2, 33.7, 37.9, 39.3),
        "places": {
            "antioch": "r", "seleucia": "tl", "salamis": "tr", "paphos": "b",
            "perga": "tr", "attalia": "l", "antioch-p": "t", "iconium": "tr",
            "lystra": "l", "derbe": "r",
        },
        "regions": ["CYPRUS", "GALATIA"],
        "waters": ["med1"],
        "routes": [
            (False, ["antioch", "seleucia", (35.6, 35.0), "salamis", (34.85, 33.4), "paphos",
                     (35.6, 31.2), "perga", "antioch-p", "iconium", "lystra", "derbe"]),
            (True, ["perga", "attalia", (36.0, 31.1), (35.75, 33.2), (35.95, 35.2), "seleucia"]),
        ],
    },
    "paul-journey-2": {
        "box": (19.3, 31.0, 38.7, 42.2),
        "places": {
            "antioch": "b", "derbe": "r", "lystra": "l", "troas": "r",
            "philippi": "tr", "thessalonica": "t", "berea": "l", "athens": "r",
            "corinth": "l", "ephesus": "r", "caesarea": "l", "jerusalem": "r",
        },
        "regions": ["MACEDONIA", "GALATIA2", "ASIA"],
        "waters": ["med2"],
        "routes": [
            (False, ["antioch", (36.9, 34.9), "derbe", "lystra", (38.6, 31.2), (39.6, 28.8), "troas",
                     "samothrace", "neapolis", "philippi", "thessalonica", "berea", (39.9, 22.75),
                     (39.0, 23.55), (38.1, 24.45), (37.6, 24.0), "athens", "corinth"]),
            (True, ["corinth", (37.55, 23.7), (37.6, 25.6), "ephesus", (37.0, 26.6), (35.6, 28.6),
                    (33.9, 32.4), "caesarea", "jerusalem"]),
            (True, ["jerusalem", (33.6, 36.25), "antioch"]),
        ],
    },
    "paul-journey-3": {
        "box": (19.3, 31.0, 38.7, 42.2),
        "places": {
            "antioch": "b", "ephesus": "r", "philippi": "tr", "corinth": "l",
            "troas": "r", "miletus": "r", "rhodes": "b", "patara": "r",
            "tyre": "l", "caesarea": "l", "jerusalem": "r", "thessalonica": "t",
        },
        "regions": ["MACEDONIA", "GALATIA2"],
        "waters": ["med2"],
        "routes": [
            (False, ["antioch", (36.9, 34.9), (37.6, 32.6), (38.45, 30.4), "ephesus", (38.4, 26.0),
                     (39.75, 25.75), "neapolis", "philippi", "thessalonica", (39.6, 22.0), (38.5, 22.4), "corinth"]),
            (True, ["corinth", (38.75, 22.75), (39.8, 22.55), "thessalonica", "philippi", (40.3, 25.0), "troas",
                    (39.45, 26.25), (38.4, 26.2), (37.75, 26.85), "miletus", (36.9, 27.15), "rhodes", "patara",
                    (34.4, 32.0), "tyre", "caesarea", "jerusalem"]),
        ],
    },
    "paul-to-rome": {
        "box": (9.2, 30.6, 37.0, 43.4),
        "places": {
            "caesarea": "l", "sidon": "l", "myra": "t", "fair-havens": "b",
            "malta": "b", "syracuse": "r", "rhegium": "r", "puteoli": "r",
            "rome": "l",
        },
        "regions": ["CRETE"],
        "waters": ["med4"],
        "routes": [
            (False, ["caesarea", "sidon", (35.0, 34.75), (35.95, 34.5), (36.1, 32.5), "myra", (36.4, 27.6),
                     (35.2, 26.6), "fair-havens", (34.7, 23.8), (35.6, 19.0), "malta", (36.4, 15.4), "syracuse",
                     (37.6, 15.45), "rhegium", (39.0, 15.0), "puteoli", "rome"]),
        ],
    },
}  # fmt: skip


def mercator(lat):
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def rings(geometry):
    c = geometry["coordinates"]
    return {
        "Polygon": lambda: c,
        "MultiPolygon": lambda: [r for p in c for r in p],
        "LineString": lambda: [c],
        "MultiLineString": lambda: c,
    }[geometry["type"]]()


def clip(ring, box):
    """The part of a ring inside a box (Sutherland-Hodgman)."""
    west, south, east, north = box
    for axis, limit, sign in (
        (0, west, 1),
        (0, east, -1),
        (1, south, 1),
        (1, north, -1),
    ):
        out, inside = [], lambda p, a=axis, li=limit, s=sign: (p[a] - li) * s >= 0
        for a, b in zip(ring, ring[1:] + ring[:1], strict=True):
            if inside(a) != inside(b):
                t = (limit - a[axis]) / (b[axis] - a[axis])
                cut = [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
            if inside(a):
                out.append(a)
                if not inside(b):
                    out.append(cut)
            elif inside(b):
                out.append(cut)
        ring = out
        if not ring:
            break
    return ring


class Map:
    def __init__(self, spec):
        self.spec = spec
        west, south, east, north = spec["box"]
        self.scale = WIDTH / (east - west)
        self.west, self.top = west, mercator(north)
        self.height = round((self.top - mercator(south)) * self.scale)
        # A little over the edge, so that no shoreline is drawn along it.
        self.edge = (west - 0.3, south - 0.3, east + 0.3, north + 0.3)

    def xy(self, lon, lat):
        return (lon - self.west) * self.scale, (self.top - mercator(lat)) * self.scale

    def path(self, points, close=False):
        steps, last = [], None
        for p in points:
            x, y = self.xy(p[0], p[1])
            # Points closer than about a pixel add weight and no detail.
            if last and abs(x - last[0]) + abs(y - last[1]) < 0.9:
                continue
            steps.append(f"{x:.1f} {y:.1f}")
            last = (x, y)
        if len(steps) < (3 if close else 2):
            return ""
        return "M" + "L".join(steps) + ("Z" if close else "")

    def polygons(self, features):
        found = (
            clip(r[:-1], self.edge) for f in features for r in rings(f["geometry"])
        )
        return "".join(self.path(r, close=True) for r in found if r)

    def lines(self, features):
        west, south, east, north = self.edge
        out = []
        for f in features:
            for line in rings(f["geometry"]):
                kept = [p for p in line if west < p[0] < east and south < p[1] < north]
                out.append(self.path(kept))
        return "".join(out)

    def route(self, points):
        """A smooth line through the points, and an arrowhead on its longer legs."""
        at = [
            self.xy(NAMES[p][1], NAMES[p][0])
            if isinstance(p, str)
            else self.xy(p[1], p[0])
            for p in points
        ]
        d, arrows = f"M{at[0][0]:.1f} {at[0][1]:.1f}", []
        for i in range(len(at) - 1):
            p0, p1, p2 = at[max(i - 1, 0)], at[i], at[i + 1]
            p3 = at[min(i + 2, len(at) - 1)]
            c1 = [p1[k] + (p2[k] - p0[k]) / 7 for k in (0, 1)]
            c2 = [p2[k] - (p3[k] - p1[k]) / 7 for k in (0, 1)]
            d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
            if math.dist(p1, p2) > 48:
                mid = [(p1[k] + 3 * c1[k] + 3 * c2[k] + p2[k]) / 8 for k in (0, 1)]
                turn = [p2[k] + c2[k] - c1[k] - p1[k] for k in (0, 1)]
                angle = math.degrees(math.atan2(turn[1], turn[0]))
                arrows.append(
                    f'<path d="M-5-5.5L6 0L-5 5.5Z" transform="translate({mid[0]:.1f} {mid[1]:.1f}) rotate({angle:.0f})"/>'
                )
        return d, "".join(arrows)

    def svg(self, language, land, lakes, rivers):
        column = 2 + LINE[language]
        spec, w, h = self.spec, WIDTH, self.height
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" lang="{language}">',
            "<style>text{font-family:Georgia,'Gentium Book Plus',serif;"
            f"fill:{INK};stroke:{PAPER};stroke-width:3.5px;stroke-linejoin:round;paint-order:stroke}}"
            f".r{{font-size:14px;letter-spacing:3px;fill:{SOFT};stroke-width:0}}"
            f".w{{font-size:15px;font-style:italic;fill:#4d6a6c;stroke-width:0}}"
            ".p{font-size:18px}" + SCRIPT_STYLE.get(language, "") + "</style>",
            f'<rect width="{w}" height="{h}" fill="{SEA}"/>',
            f'<path d="{land}" fill="{LAND}" stroke="{SHORE}" stroke-width="1" fill-rule="evenodd"/>',
            f'<path d="{rivers}" fill="none" stroke="#8fb0b3" stroke-width="2"/>'
            if rivers
            else "",
            f'<path d="{lakes}" fill="{SEA}" stroke="{SHORE}"/>' if lakes else "",
        ]
        for kind, ids in (("r", spec["regions"]), ("w", spec["waters"])):
            for i in ids:
                x, y = self.xy(NAMES[i][1], NAMES[i][0])
                words = NAMES[i][column]
                if i == "med":  # down the narrow strip of sea
                    out.append(
                        f'<text class="w" text-anchor="middle" transform="translate({x:.0f} {y:.0f}) rotate(-72)">{words}</text>'
                    )
                    continue
                anchor = "start" if i in ("galilee-sea", "jordan", "dead") else "middle"
                out.append(
                    f'<text class="{kind}" x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}">{escape(words)}</text>'
                )
        for back, points in spec["routes"]:
            d, arrows = self.route(points)
            dash = ' stroke-dasharray="7 5"' if back else ""
            out.append(
                f'<path d="{d}" fill="none" stroke="{ROUTE}" stroke-width="2.5"{dash}/><g fill="{ROUTE}">{arrows}</g>'
            )
        for i, side in spec["places"].items():
            x, y = self.xy(NAMES[i][1], NAMES[i][0])
            dx = 9 if "r" in side else -9 if "l" in side else 0
            dy = {"t": -10, "b": 23}.get(side[0], 6)
            if len(side) == 2:
                dx, dy = dx * 0.7, {"t": -7, "b": 19}[side[0]]
            anchor = "start" if dx > 0 else "end" if dx < 0 else "middle"
            out.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{INK}" stroke="{PAPER}" stroke-width="1.5"/>'
                f'<text class="p" x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}">{escape(NAMES[i][column])}</text>'
            )
        if len(spec["routes"]) > 1:  # which line is which
            for n, (words, dash) in enumerate(
                ((WAY_OUT, ""), (WAY_BACK, ' stroke-dasharray="7 5"'))
            ):
                y = h - 44 + 24 * n
                out.append(
                    f'<path d="M16 {y}h34" stroke="{ROUTE}" stroke-width="2.5"{dash}/>'
                    f'<text x="58" y="{y + 5}" font-size="16">{words[LINE[language]]}</text>'
                )
        return "\n".join(filter(None, out)) + "\n</svg>\n"


def main(source: Path):
    def features(name, keep=lambda _: True):
        data = json.loads((source / f"{name}.geojson").read_text(encoding="utf-8"))
        return [f for f in data["features"] if f["geometry"] and keep(f["properties"])]

    land = features("ne_10m_land")
    # Only the waters of the Gospels: the rest are modern reservoirs or clutter.
    lakes = features(
        "ne_10m_lakes", lambda p: p.get("name") in ("Sea of Galilee", "Dead Sea")
    )
    rivers = features(
        "ne_10m_rivers_lake_centerlines", lambda p: p.get("name") == "Jordan"
    )
    OUT.mkdir(parents=True, exist_ok=True)
    for name, spec in MAPS.items():
        drawn = Map(spec)
        shapes = drawn.polygons(land), drawn.polygons(lakes), drawn.lines(rivers)
        for language in LANGUAGES:
            path = OUT / f"{name}-{language}.svg"
            path.write_text(drawn.svg(language, *shapes), encoding="utf-8")
            print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
