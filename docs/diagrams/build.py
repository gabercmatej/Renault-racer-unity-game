"""Generates the README diagrams. Edit the text here, then run: python build.py"""
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
BG, PANEL, LINE, TEXT, MUTED = "#111317", "#1a1d23", "#3a414d", "#f2f4f7", "#b4bdc8"
YELLOW, BLUE, GREY, RED = "#ffcc00", "#6cb6ff", "#8a94a3", "#ff7b72"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


class Svg:
    def __init__(self, w, h, title, desc):
        self.w, self.h, self.out = w, h, []
        self.title, self.desc = title, desc
        self.rect(0, 0, w, h, BG, BG, r=16)

    def rect(self, x, y, w, h, stroke=LINE, fill=PANEL, r=10, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=18, fill=TEXT, weight=400, anchor="start", spacing=0):
        ls = f' letter-spacing="{spacing}"' if spacing else ""
        self.out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}"{ls}>{escape(s)}</text>')

    def box(self, x, y, w, h, title, lines=(), stroke=LINE, size=20, sub=17, dash=None):
        self.rect(x, y, w, h, stroke, dash=dash)
        lh = sub + 7
        top = y + (h - (size + len(lines) * lh)) / 2 + size * 0.85
        self.text(x + 16, top, title, size, TEXT, 700)
        for i, s in enumerate(lines):
            self.text(x + 16, top + (i + 1) * lh + 2, s, sub, MUTED)

    def arrow(self, pts, color=TEXT, both=False, dash=None):
        p = " ".join(f"{x},{y}" for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        k = {TEXT: "w", YELLOW: "y", GREY: "g"}[color]
        s = f' marker-start="url(#{k})"' if both else ""
        self.out.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="2.5"{d} marker-end="url(#{k})"{s}/>')

    def save(self, name):
        mk = "".join(f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for k, c in (("w", TEXT), ("y", YELLOW), ("g", GREY)))
        (HERE / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" font-family="{FONT}">\n'
            f"<title>{escape(self.title)}</title><desc>{escape(self.desc)}</desc><defs>{mk}</defs>\n" + "\n".join(self.out) + "\n</svg>\n", encoding="utf-8", newline="\n")


A_T = "Competition architecture"
A_D = ("The player's browser runs the competition page with the Unity game inside it. Everything in the browser is untrusted. "
       "Server-side PHP issues attempt tokens, checks entries and results, caches the leaderboard and stores input recordings. "
       "The IMS contest platform keeps entrants and the ranking. Recordings are inspected offline.")


def legend(s, x, y, vertical=False):
    for i, (c, t, d) in enumerate(((YELLOW, "Gameplay source in this repo", None), (BLUE, "Private components", None), (GREY, "Existing contest platform", "6 5"))):
        xx, yy = (x, y + i * 28) if vertical else (x + i * 300, y)
        s.rect(xx, yy - 15, 26, 18, c, r=4, dash=d)
        s.text(xx + 38, yy, t, 17, MUTED)


def arch_wide():
    s = Svg(1200, 850, A_T, A_D)
    s.text(30, 48, "PLAYER'S BROWSER", 18, RED, 700, spacing=1)
    s.text(30, 74, "untrusted", 17, MUTED)
    s.text(545, 48, "COMPETITION HOST", 18, TEXT, 700, spacing=1)
    s.text(545, 74, "server-side PHP, managed with cPanel", 17, MUTED)
    s.text(960, 48, "BEHIND THE HOST", 18, TEXT, 700, spacing=1)
    s.out.append(f'<line x1="522" y1="30" x2="522" y2="765" stroke="{RED}" stroke-width="2" stroke-dasharray="8 7"/>')
    s.text(512, 48, "trust boundary", 16, RED, 600, "end")
    s.rect(30, 100, 340, 660, BLUE)
    s.text(50, 134, "Competition page", 20, TEXT, 700)
    s.box(50, 158, 300, 240, "Unity WebGL game", ("60 Hz simulation", "Vehicle, track, boosts", "Checkpoints and lap clock", "+ private event bridge", "+ private input recorder"), YELLOW)
    s.arrow([(200, 398), (200, 500)])
    s.text(188, 442, "race start", 16, MUTED, anchor="end")
    s.text(188, 464, "finish · abort", 16, MUTED, anchor="end")
    s.text(212, 453, "event messages", 16, MUTED)
    s.box(50, 500, 300, 240, "Page script", ("Starts the attempt", "Registration and survey", "Sends the finished lap", "Refreshes the leaderboard", "Uploads a recording on request"), BLUE)
    rows = [("Attempt token", ("Random, short-lived,", "good for one result"), "start / token", True),
            ("Entry checks", ("Phone confirmation,", "survey, input guard"), "entry details", False),
            ("Result checks", ("Attempt, elapsed time,", "duplicates, consistency"), "time + token", False),
            ("Leaderboard cache", ("One upstream read", "shared by all viewers"), "poll / top list", True),
            ("Recording intake", ("Single-use ticket, size", "and consistency checks"), "ticket / inputs", True)]
    for i, (t, l, lab, both) in enumerate(rows):
        y = 100 + i * 134
        s.box(545, y, 290, 118, t, l, BLUE)
        s.arrow([(374, y + 62), (541, y + 62)], both=both)
        s.text(446, y + 50, lab, 16, TEXT, 600, "middle")
    s.box(960, 234, 210, 386, "IMS", ("contest platform", "", "Entrant records", "Best time", "per player", "Ranking"), GREY, size=24, dash="6 5")
    for i, lab in ((1, "forward"), (2, "forward"), (3, "read")):
        y = 100 + i * 134 + 62
        s.arrow([(839, y), (956, y)] if i < 3 else [(956, y), (839, y)])
        s.text(897, y - 12, lab, 16, TEXT, 600, "middle")
    s.box(960, 642, 210, 118, "Offline viewer", ("Private inspection", "of a saved lap"), BLUE)
    s.arrow([(839, 698), (956, 698)], GREY, dash="6 5")
    s.text(897, 686, "by hand", 16, MUTED, 600, "middle")
    legend(s, 30, 816)
    s.save("architecture.svg")


def arch_narrow():
    s = Svg(480, 1330, A_T, A_D)
    s.text(24, 42, "PLAYER'S BROWSER · untrusted", 18, RED, 700)
    s.rect(24, 58, 432, 360, BLUE)
    s.text(42, 92, "Competition page", 21, TEXT, 700)
    s.box(42, 108, 396, 128, "Unity WebGL game", ("Plus a private event bridge", "and input recorder"), YELLOW, 21, 19)
    s.arrow([(90, 236), (90, 284)])
    s.text(106, 267, "race start · finish · abort", 18, MUTED)
    s.box(42, 284, 396, 116, "Page script", ("Attempt, registration, result,", "leaderboard refresh"), BLUE, 21, 19)
    s.arrow([(90, 418), (90, 500)], both=True)
    s.out.append(f'<line x1="24" y1="462" x2="456" y2="462" stroke="{RED}" stroke-width="2" stroke-dasharray="8 7"/>')
    s.text(456, 450, "trust boundary", 18, RED, 600, "end")
    s.text(106, 488, "requests and responses", 18, MUTED)
    s.rect(24, 502, 432, 450, BLUE, BG)
    s.text(42, 536, "COMPETITION HOST · PHP", 18, TEXT, 700)
    for i, (t, l) in enumerate((("Attempt token", "One short-lived token, one result"), ("Entry checks", "Phone confirmation, survey"), ("Result checks", "Elapsed time, consistency"), ("Leaderboard cache", "One read for all viewers"), ("Recording intake", "Single-use ticket, checks"))):
        s.box(42, 552 + i * 78, 396, 70, t, (l,), BLUE, 20, 18)
    s.arrow([(90, 952), (90, 1010)], both=True)
    s.text(106, 988, "forward results · read ranking", 18, MUTED)
    s.box(24, 1010, 432, 92, "IMS contest platform", ("Entrants, best times, ranking",), GREY, 21, 19, "6 5")
    s.box(24, 1122, 432, 92, "Offline viewer", ("Private inspection of saved laps",), BLUE, 21, 19)
    legend(s, 24, 1252, True)
    s.save("architecture-narrow.svg")


N_T = "How the neural driver was trained"
N_D = ("Driving loop, sixty times a second: the simulator produces 19 observations, a 371-weight network turns them into steering, brake and handbrake, "
       "and the simulator advances one step. Training loop, once per generation: copy the weights with mirrored noise, drive full laps, score them by time, and move the weights towards the faster copies. "
       "Training starts from imitation of a scripted driver.")


def neural_wide():
    s = Svg(1200, 720, N_T, N_D)
    s.text(30, 48, "DRIVING", 18, YELLOW, 700, spacing=1)
    s.text(125, 48, "every simulation step, 1/60 s; weights fixed", 17, MUTED)
    cols = [(30, "Game simulator", ("The game's own C#", "gameplay code, run", "headless")), (330, "19 observations", ("Speed, position, yaw,", "curvature up to 1.2 s", "ahead, boost state")), (630, "Neural network", ("19 → 16 → 3, tanh", "371 weights", "No ML framework")), (930, "Driving actions", ("Steer left / none / right", "Brake on / off", "Handbrake on / off"))]
    for x, t, l in cols:
        s.box(x, 76, 240, 150, t, l, YELLOW)
    for x in (270, 570, 870):
        s.arrow([(x + 3, 151), (x + 56, 151)], YELLOW)
    s.arrow([(1050, 229), (1050, 276), (110, 276), (110, 230)], YELLOW)
    s.text(580, 266, "next simulation step", 17, MUTED, anchor="middle")
    s.text(30, 378, "TRAINING", 18, BLUE, 700, spacing=1)
    s.text(140, 378, "evolution strategies; one update per generation, offline only", 17, MUTED)
    cols = [(30, "Warm start", ("Imitate 40 laps of", "a scripted driver")), (330, "24 variants", ("Current weights ± noise,", "in mirrored pairs")), (630, "Drive and score", ("One full lap each; fewer", "ticks is better, invalid", "laps are penalised")), (930, "Update weights", ("Step towards the faster", "variants (ranks, Adam)"))]
    for x, t, l in cols:
        s.box(x, 406, 240, 130, t, l, BLUE)
    for x in (270, 570, 870):
        s.arrow([(x + 3, 471), (x + 56, 471)])
    s.arrow([(1050, 539), (1050, 586), (450, 586), (450, 540)])
    s.text(750, 576, "next generation", 17, MUTED, anchor="middle")
    s.arrow([(750, 403), (750, 230)], GREY, both=True, dash="6 5")
    s.text(764, 330, "each variant drives; best weights are kept", 17, MUTED)
    s.rect(30, 620, 1140, 72, LINE)
    s.text(50, 664, "Checked outside training:", 18, TEXT, 700)
    s.text(282, 664, "the driver's recorded inputs, replayed in a local WebGL build of the game, gave the same 46.816 s.", 18, MUTED)
    s.save("neural-driver.svg")


def neural_narrow():
    s = Svg(480, 1310, N_T, N_D)
    def loop(y0, head, sub, color, boxes, back, a):
        s.text(24, y0, head, 19, color, 700)
        s.text(24, y0 + 27, sub, 18, MUTED)
        y = y0 + 44
        for i, (t, l) in enumerate(boxes):
            s.box(24, y, 380, 98, t, l, color, 21, 18)
            if i < len(boxes) - 1:
                s.arrow([(90, y + 100), (90, y + 126)], a)
            y += 128
        start = y0 + 44 + (49 if color == YELLOW else 128 + 49)
        s.arrow([(404, y - 79), (444, y - 79), (444, start), (408, start)], a)
        s.text(106, y - 6, back, 18, MUTED)
        return y
    loop(40, "DRIVING", "every 1/60 s; weights fixed", YELLOW, [("Game simulator", ("The game's own C# code,", "run headless")), ("19 observations", ("Speed, position, yaw, road", "ahead, boost state")), ("Neural network", ("19 → 16 → 3, tanh,", "371 weights")), ("Driving actions", ("Steer, brake, handbrake",))], "then the next simulation step", YELLOW)
    loop(660, "TRAINING", "evolution strategies, offline only", BLUE, [("Warm start", ("Imitate 40 laps of a", "scripted driver")), ("24 variants", ("Current weights ± noise,", "in mirrored pairs")), ("Drive and score", ("One full lap each; fewer", "ticks is better")), ("Update weights", ("Step towards the faster", "variants"))], "then the next generation", TEXT)
    s.text(24, 1260, "Checked by replay in a local WebGL build", 18, TEXT, 600)
    s.text(24, 1286, "of the game: the same 46.816 s", 18, MUTED)
    s.save("neural-driver-narrow.svg")


arch_wide(); arch_narrow(); neural_wide(); neural_narrow()
