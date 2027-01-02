"""Builds the light and dark SVG panels used in README.md.

Usage: pip install fonttools brotli && python scripts/build_assets.py [path/to/Archivo.ttf]
Font: Archivo (SIL Open Font License), downloaded on first run. Edit the text below and re-run.
"""
import base64, io, sys, tempfile, urllib.request
from html import escape
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

OUT = Path(__file__).resolve().parent.parent / "assets"
URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/archivo/Archivo%5Bwdth%2Cwght%5D.ttf"
FACES = {"XD": (800, 125), "B": (400, 100), "S": (650, 100), "C": (550, 80)}
CHARS = "".join(map(chr, range(32, 127))) + "→·—–×’"
THEMES = {
    "dark": dict(bg="#141A22", line="#2A333F", ink="#E8EDF3", mute="#97A3B1", well="#0D1117",
                 a="#C6F24E", abg="#26310F", b="#A594FF", bbg="#211D42", grey="#5B6673"),
    "light": dict(bg="#FFFFFF", line="#D5DBE2", ink="#121821", mute="#566170", well="#F4F6F8",
                  a="#4B7A0B", abg="#EEF8D6", b="#6246D9", bbg="#EFECFD", grey="#A9B2BD"),
}


def load_faces(src):
    def one(item):
        name, (wght, wdth) = item
        f = instancer.instantiateVariableFont(TTFont(src), {"wght": wght, "wdth": wdth})
        o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern"]; o.hinting = False
        s = subset.Subsetter(o); s.populate(text=CHARS); s.subset(f)
        cmap, hmtx = f.getBestCmap(), f["hmtx"]
        widths = {c: hmtx[cmap[ord(c)]][0] / f["head"].unitsPerEm for c in CHARS}
        buf = io.BytesIO(); f.flavor = "woff2"; f.save(buf)
        return name, (widths, base64.b64encode(buf.getvalue()).decode())
    return dict(map(one, FACES.items()))


class Panel:
    def __init__(self, faces, theme, w, h, label):
        self.f, self.t, self.w, self.h, self.label = faces, theme, w, h, label
        self.o, self.used = [], set()
        self.rect(.5, .5, w - 1, h - 1, "bg", "line", 14)

    def width(self, s, face, size):
        return sum(self.f[face][0][c] for c in s) * size

    def rect(self, x, y, w, h, fill, stroke=None, r=8, sw=1):
        s = f' stroke="{self.t[stroke]}" stroke-width="{sw}"' if stroke else ""
        self.o.append(f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{r}" fill="{self.t[fill]}"{s}/>')

    def path(self, d, color="grey", arrow=False, dash=False):
        x = (' marker-end="url(#m)"' if arrow else "") + (' stroke-dasharray="3 4"' if dash else "")
        self.o.append(f'<path d="{d}" fill="none" stroke="{self.t[color]}"{x}/>')

    def text(self, x, y, s, face="B", size=13, color="mute", maxw=None, end=False):
        """Draws text and returns the next baseline. Wraps at maxw; refuses to leave the panel."""
        self.used.add(face)
        lines = [""]
        for word in s.split(" "):
            trial = (lines[-1] + " " + word).strip()
            if maxw and self.width(trial, face, size) > maxw and lines[-1]:
                lines.append(word)
            else:
                lines[-1] = trial
        for ln in lines:
            wd = self.width(ln, face, size)
            left = x - wd if end else x
            if left < 0 or left + wd > min(self.w - 16, x + (maxw or 9999) + 1) or y > self.h - 10:
                raise SystemExit(f"Text does not fit: {ln!r}")
            anchor = ' text-anchor="end"' if end else ""
            self.o.append(f'<text x="{x}" y="{y:.1f}" class="{face}" font-size="{size}" fill="{self.t[color]}"{anchor}>{escape(ln)}</text>')
            y += size * 1.36
        return y

    def svg(self):
        fb = "'Segoe UI',-apple-system,Helvetica,Arial,sans-serif"
        css = "".join(f'@font-face{{font-family:"{k}";src:url(data:font/woff2;base64,{self.f[k][1]}) format("woff2")}}'
                      f'.{k}{{font-family:"{k}",{fb}}}' for k in sorted(self.used))
        lab = escape(self.label, quote=True)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'role="img" aria-label="{lab}"><title>{lab}</title><style>{css}</style><defs><marker id="m" viewBox="0 0 8 8" '
                f'refX="7" refY="4" markerWidth="8" markerHeight="8" orient="auto"><path d="M1 1L7 4L1 7" fill="none" '
                f'stroke="{self.t["grey"]}"/></marker></defs>{"".join(self.o)}</svg>')


def hero(f, t):
    p = Panel(f, t, 880, 240, "Harshit Dubey. Software Engineer Intern at Venu AI (YC W21). I build backend systems and AI products: the APIs, the queues and caches behind them, "
              "and the checks on model output. Open to SDE and AI engineering roles.")
    pill = "Open to SDE and AI engineering roles"
    p.rect(32, 30, p.width(pill, "S", 13) + 24, 26, "abg", r=13)
    p.text(44, 47.7, pill, "S", 13, "a")
    p.text(30, 115, "Harshit Dubey", "XD", 50, "ink")
    p.rect(33, 136, 8, 8, "b", r=2)
    p.text(50, 145, "Software Engineer Intern at Venu AI (YC W21)", "S", 16, "ink")
    p.text(32, 180, "I build backend systems and AI products: the APIs, the queues and caches behind them, "
           "and the checks on model output.", "B", 17, maxw=650)
    return p


def taskflow(f, t):
    p = Panel(f, t, 880, 540, "Inside TaskFlow, a job-hunt organiser. A React app calls an Express 5 API backed by MongoDB, "
              "with a Redis cache and a RabbitMQ worker. Every dependency except MongoDB can fail without taking it down. "
              "11 integration tests cover the real services.")
    p.text(32, 52, "Inside TaskFlow", "XD", 23, "ink")
    p.text(32, 78, "A job-hunt organiser: pipeline board, prep tasks and interview reminders. "
           "I built it so that losing the cache or the queue never takes the app down.", "B", 14, maxw=555)
    for y, c, bg, s in [(40, "a", "abg", "What happens on failure"), (62, "b", "bbg", "Core services")]:
        p.rect(668, y, 12, 12, bg, c, 3, 1.4); p.text(688, y + 10.5, s, "B", 13, "ink")
    p.text(32, 140, "Work comes in", "C", 12.5)
    for i, s in enumerate(["Pipeline board", "Prep tasks", "Password resets", "Interview timer"]):
        y = 154 + i * 46
        p.rect(32, y, 150, 34, "well", "line"); p.text(46, y + 22, s, "S", 13, "ink")
        p.path(f"M182 {y+17}H202")
    p.path("M202 171V309"); p.path("M202 206H221", arrow=True)
    for y, h, s, m in [(150, "Express 5 API", "MongoDB holds the truth; Redis caches reads", "Redis down: reads go straight to MongoDB"),
                       (284, "RabbitMQ worker", "Sends reset codes and interview reminders", "RabbitMQ down: emails are sent in-process")]:
        p.rect(222, y, 398, 106, "bbg", "b", 10, 1.4)
        p.text(238, y + 26, h, "S", 15, "ink"); p.text(238, y + 46, s, "B", 13)
        p.rect(234, y + 60, 374, 34, "abg", "a", 7, 1.4); p.text(246, y + 82, m, "S", 13, "a")
    p.path("M421 256V283", arrow=True)
    p.path("M620 203H640V337H620")
    p.text(668, 140, "What you get", "C", 12.5)
    for y, n, s in [(172, "5 min", "cache on your applications list"), (240, "3 tries", "per email, with a doubling delay, then parked for inspection"),
                    (324, "24 h", "notice before each interview")]:
        p.path(f"M640 {y-7}H660", arrow=True)
        p.text(668, y, n, "XD", 20, "b"); p.text(668, y + 20, s, "B", 12.5, maxw=180)
    p.path("M640 165V337")
    for i, (c, k, h, s) in enumerate([
            ("b", "API", "Ordered pipeline", "You can't be interviewing before you've applied."),
            ("a", "Reminders", "Atomic claim", "Two servers never send the same reminder."),
            ("a", "Auth", "Hashed reset codes", "Expire in 10 minutes, 5 attempts at most.")]):
        x = 32 + i * 276
        p.rect(x, 412, 264, 60, c + "bg", c, 9, 1.4)
        p.text(x + 14, 435, h, "S", 14, "ink"); p.text(x + 250, 435, k, "C", 12, c, end=True)
        p.text(x + 14, 456, s, "B", 11.5)
    p.text(32, 514, "11", "XD", 28, "a")
    p.text(84, 503, "integration tests", "S", 14, "ink")
    p.text(84, 521, "They cover auth, caching, reminders and queue retries on real MongoDB, Redis and RabbitMQ.", "B", 12.5)
    return p


def opensource(f, t):
    p = Panel(f, t, 880, 374, "Open source, pull request by pull request. Merged: two docs sidebar fixes in Wasp and ConfirmDialog tests "
              "in Toolport. In review: grouped web searches in Rowboat and a setup script fix in Maximem Synap Core.")
    p.text(32, 52, "Open source, PR by PR", "XD", 23, "ink")
    p.text(32, 78, "I learn unfamiliar codebases by fixing something real in them.", "B", 14)
    for x, h in [(32, "Project"), (176, "What I changed")]:
        p.text(x, 114, h, "C", 12.5)
    p.text(752, 114, "Lines added", "C", 12.5, end=True); p.text(848, 114, "Status", "C", 12.5, end=True)
    rows = [("Wasp", "Docs sidebar keeps the active page in view", "Scrolls only the sidebar, never the document", 112, True),
            ("Wasp", "Table of contents follows the active heading", "On direct links and on in-page navigation", 87, True),
            ("Toolport", "Unit tests for the confirm dialog", "Confirm, rejected confirm, cancel and controlled mode", 90, True),
            ("Rowboat", "Groups consecutive web searches in chat", "One collapsible container with combined status, plus tests", 368, False),
            ("Synap Core", "Setup script updates repeated .env keys", "It used to report OK while the old value stayed in effect", 13, False)]
    for i, (repo, h, s, n, merged) in enumerate(rows):
        y, c = 128 + i * 46, "a" if merged else "b"
        p.path(f"M32 {y}H848", "line")
        p.text(32, y + 28, repo, "S", 13.5, "ink"); p.text(176, y + 20, h, "S", 13.5, "ink"); p.text(176, y + 37, s, "B", 12)
        p.text(752, y + 29, f"+{n}", "XD", 15, c, end=True)
        p.text(848, y + 28, "Merged" if merged else "In review", "S", 12.5, c, end=True)
    return p


def card(k, h, body, n, s):
    def build(f, t):
        p = Panel(f, t, 430, 262, f"{k}. {h}. {body} {n} {s}.")
        p.text(24, 38, k, "C", 13, "a")
        p.text(24, 64, h, "S", 17.5, "ink", maxw=382)
        end = p.text(24, 92, body, "B", 13.5, maxw=382)
        assert end < 192, h
        p.path("M24 190H406", "line")
        p.text(24, 222, n, "XD", 22, "a"); p.text(24, 243, s, "B", 13)
        return p
    return build


PANELS = {
    "hero": hero, "taskflow": taskflow, "open-source": opensource,
    "card-text-to-learn": card("AI product", "Text to Learn", "Type a topic, get a course: modules, lessons, quizzes, code, videos, "
        "Hinglish explanations and PDF export. YouTube and Gemini are optional; it falls back gracefully without them.",
        "Prompt → course", "structured as course, module and lesson"),
    "card-campusvision": card("Vision", "CampusVision", "One app over Microsoft's pretrained Florence-2: captioning, detection, OCR, grounding and "
        "segmentation on campus scenes. Every run saves its image, JSON, timing and settings, so results can be compared.",
        "10 tasks", "from one model, behind one interface"),
    "card-rubiks": card("Interaction", "Rubik's Cube Studio", "A 3×3 solver you can touch: paint the faces, check the cube is valid, then watch "
        "the solution play back in Three.js. Solving runs on Kociemba's two-phase algorithm through cubejs.",
        "Scramble → solved", "played back move by move in the browser"),
    "card-whiteboard": card("Real time", "Whiteboard", "Draw, save and share boards, with live updates for collaborators over Socket.IO. "
        "A stale copy can never overwrite a newer save. Extended from Sumit Kumar Sharma's open-source whiteboard.",
        "Draw → sync", "after each completed edit, tested in CI"),
}


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.gettempdir()) / "Archivo-variable.ttf"
    if not src.exists():
        urllib.request.urlretrieve(URL, src)
    faces = load_faces(src)
    for name, build in PANELS.items():
        for mode, theme in THEMES.items():
            (OUT / f"{name}-{mode}.svg").write_text(build(faces, theme).svg(), encoding="utf-8")
    print(f"Wrote {len(PANELS) * 2} files to {OUT}")


if __name__ == "__main__":
    main()
