"""Generate the mid-term proposal PDF for Asteroid Commander.

Written in first person by Srihari Srinivas Kanyaboina as the sole author
on this project. The tone is intentionally that of a student reflecting on
their own design decisions rather than a corporate product brief — the prof
wanted a proposal, not marketing copy.
"""
from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    ListFlowable,
    ListItem,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "proposal.pdf"
SHOTS = HERE / "screenshots"

AUTHOR = "Srihari Srinivas Kanyaboina"


# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
def build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "Title": ParagraphStyle(
            "Title", parent=base["Title"],
            fontName="Helvetica-Bold", fontSize=26, leading=32,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#0d2b45"),
            spaceAfter=4,
        ),
        "Subtitle": ParagraphStyle(
            "Subtitle", parent=base["Normal"],
            fontName="Helvetica-Oblique", fontSize=12, leading=16,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#555e72"),
            spaceAfter=6,
        ),
        "Author": ParagraphStyle(
            "Author", parent=base["Normal"],
            fontName="Helvetica-Bold", fontSize=12, leading=16,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#0d2b45"),
            spaceAfter=14,
        ),
        "H1": ParagraphStyle(
            "H1", parent=base["Heading1"],
            fontName="Helvetica-Bold", fontSize=15, leading=20,
            textColor=colors.HexColor("#0d2b45"),
            spaceBefore=14, spaceAfter=6,
        ),
        "H2": ParagraphStyle(
            "H2", parent=base["Heading2"],
            fontName="Helvetica-Bold", fontSize=12, leading=16,
            textColor=colors.HexColor("#234063"),
            spaceBefore=10, spaceAfter=4,
        ),
        "Body": ParagraphStyle(
            "Body", parent=base["BodyText"],
            fontName="Helvetica", fontSize=10.5, leading=15,
            alignment=TA_JUSTIFY, spaceAfter=6,
        ),
        "Bullet": ParagraphStyle(
            "Bullet", parent=base["BodyText"],
            fontName="Helvetica", fontSize=10.5, leading=15,
            alignment=TA_LEFT,
        ),
        "Cell": ParagraphStyle(
            "Cell", parent=base["BodyText"],
            fontName="Helvetica", fontSize=9.5, leading=13,
            alignment=TA_LEFT, spaceAfter=0, spaceBefore=0,
        ),
        "CellHead": ParagraphStyle(
            "CellHead", parent=base["BodyText"],
            fontName="Helvetica-Bold", fontSize=10, leading=13,
            alignment=TA_LEFT, textColor=colors.white,
            spaceAfter=0, spaceBefore=0,
        ),
        "CellMono": ParagraphStyle(
            "CellMono", parent=base["BodyText"],
            fontName="Courier-Bold", fontSize=9.5, leading=13,
            alignment=TA_LEFT, spaceAfter=0, spaceBefore=0,
        ),
        "Mono": ParagraphStyle(
            "Mono", parent=base["BodyText"],
            fontName="Courier", fontSize=9.5, leading=13,
            alignment=TA_LEFT,
            backColor=colors.HexColor("#f3f4f8"),
            borderPadding=6, leftIndent=6, rightIndent=6,
        ),
        "Caption": ParagraphStyle(
            "Caption", parent=base["Normal"],
            fontName="Helvetica-Oblique", fontSize=9, leading=12,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#555e72"),
            spaceBefore=4, spaceAfter=10,
        ),
    }


STYLES = build_styles()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def P(text: str, style: str = "Cell") -> Paragraph:
    return Paragraph(text, STYLES[style])


def bullets(items: list[str]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(i, STYLES["Bullet"])) for i in items],
        bulletType="bullet",
        bulletFontName="Helvetica", bulletFontSize=9,
        leftIndent=14,
    )


def shot(name: str, width_cm: float = 14.0, caption: str | None = None) -> list:
    path = SHOTS / name
    if not path.exists():
        return []
    img = Image(str(path), width=width_cm * cm,
                height=width_cm * cm * (720 / 1024))
    img.hAlign = "CENTER"
    out: list = [img]
    if caption:
        out.append(Paragraph(caption, STYLES["Caption"]))
    return out


def styled_table(data: list[list], col_widths: list[float],
                 header_colour: str = "#0d2b45") -> Table:
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_colour)),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#f3f4f8")]),
            ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#cfd3dd")),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#dde1ea")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )
    return tbl


# ---------------------------------------------------------------------------
# Document
# ---------------------------------------------------------------------------
def build() -> None:
    doc = BaseDocTemplate(
        str(OUTPUT), pagesize=A4,
        leftMargin=2.0 * cm, rightMargin=2.0 * cm,
        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
        title="Asteroid Commander — Project Proposal",
        author=AUTHOR,
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")

    def footer(canvas, _doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8.5)
        canvas.setFillColor(colors.HexColor("#8a93a6"))
        canvas.drawString(
            doc.leftMargin, 1.0 * cm,
            f"Asteroid Commander · Mid-term Proposal · {AUTHOR}",
        )
        canvas.drawRightString(
            A4[0] - doc.rightMargin, 1.0 * cm, f"Page {_doc.page}"
        )
        canvas.restoreState()

    doc.addPageTemplates([PageTemplate(id="main", frames=frame, onPage=footer)])

    story: list = []

    # ------------------------------------------------------------------
    # Cover
    # ------------------------------------------------------------------
    story += [
        Paragraph("Asteroid Commander", STYLES["Title"]),
        Paragraph(
            "A Pygame-based Recreational &amp; Interactive Arcade Shooter",
            STYLES["Subtitle"],
        ),
        Paragraph(f"by {AUTHOR}", STYLES["Author"]),
    ]

    story += shot(
        "01_menu.png",
        width_cm=14.0,
        caption="Figure 1. Title screen of the prototype I&rsquo;ve built for this mid-term.",
    )

    meta_rows = [
        [P("Course", "CellHead"), P("Hackathon (Recreational &amp; Interactive)")],
        [P("Submission", "CellHead"), P("Mid-term Examination")],
        [P("Date", "CellHead"), P("22 April 2026")],
        [P("Author", "CellHead"), P(f"{AUTHOR} (solo project)")],
        [P("Deliverables", "CellHead"),
         P("This proposal (PDF) + prototype code (ZIP)")],
        [P("Language", "CellHead"), P("Python 3.10+")],
        [P("Primary framework", "CellHead"), P("Pygame 2.6")],
        [P("Packaging", "CellHead"),
         P("PyInstaller (single-folder distributable)")],
    ]
    meta_tbl = Table(meta_rows, colWidths=[4.5 * cm, 11.5 * cm], hAlign="CENTER")
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#234063")),
        ("BACKGROUND", (1, 0), (1, -1), colors.HexColor("#f3f4f8")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#cfd3dd")),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#dde1ea")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [meta_tbl, Spacer(1, 12)]

    # ------------------------------------------------------------------
    # 1. Executive Summary
    # ------------------------------------------------------------------
    story += [
        Paragraph("1. Executive Summary", STYLES["H1"]),
        Paragraph(
            "For the mid-term, I&rsquo;ve built <b>Asteroid Commander</b> &mdash; "
            "a single-player arcade shooter written entirely in Python. It&rsquo;s "
            "my reinterpretation of the 1979 Atari classic <i>Asteroids</i>, a "
            "game I&rsquo;ve always enjoyed for how much fun it gets out of so "
            "few rules. I&rsquo;ve kept the original&rsquo;s inertia-based flight "
            "model because that&rsquo;s what gives the game its feel, and built "
            "around it a wave system, a retro-neon look, and a modular codebase "
            "that I can keep extending between now and the end-term submission.",
            STYLES["Body"],
        ),
        Paragraph(
            "I chose this project because it fits the course theme &mdash; "
            "<b>Recreational &amp; Interactive</b> &mdash; very directly. It&rsquo;s "
            "a game that exists to be played, it uses no datasets, and the only "
            "third-party library I pull in is "
            "<font name='Courier'>pygame</font>. Everything else is the Python "
            "standard library and my own code. Since I&rsquo;m working on this "
            "alone, I deliberately scoped the prototype so that one person can "
            "finish it and still have room to polish it for the end-term "
            "exhibition.",
            STYLES["Body"],
        ),
    ]

    # ------------------------------------------------------------------
    # 2. Concept
    # ------------------------------------------------------------------
    story += [
        Paragraph("2. Concept", STYLES["H1"]),
        Paragraph(
            "In Asteroid Commander you pilot a lone ship drifting through an "
            "asteroid field. Every wave spawns a cluster of large asteroids; "
            "each rock you shoot splits into smaller, faster fragments until "
            "it&rsquo;s gone. Clear the field and the next wave appears with a "
            "bit more pressure. You have three lives, and when they&rsquo;re "
            "gone the run ends and you can try again.",
            STYLES["Body"],
        ),
        Paragraph(
            "What I kept coming back to during design was the <b>feel</b> of "
            "movement. The ship doesn&rsquo;t stop when you let go of thrust &mdash; "
            "momentum carries it. That one decision turns every fight into a "
            "negotiation between aiming, repositioning, and managing your "
            "velocity. I think that single mechanic is strong enough to "
            "carry the whole game, which is why I&rsquo;m building around it "
            "instead of stacking on extra systems too early.",
            STYLES["Body"],
        ),
    ]

    story += shot(
        "02_gameplay.png",
        width_cm=14.0,
        caption="Figure 2. A live snapshot from my prototype &mdash; ship thrusting, "
                "bullets trailing, asteroids of all three sizes on screen. HUD shows "
                "score, current wave, and lives.",
    )

    # ------------------------------------------------------------------
    # 3. Target Audience
    # ------------------------------------------------------------------
    story += [
        Paragraph("3. Target Audience", STYLES["H1"]),
        Paragraph(
            "I&rsquo;m designing this with three kinds of players in mind:",
            STYLES["Body"],
        ),
        bullets([
            "<b>Casual players</b> who just want a five-minute break from work "
            "or study. Since I&rsquo;m packaging it as a standalone executable, "
            "there&rsquo;s no install friction, no account, no tutorial wall &mdash; "
            "double-click and play.",
            "<b>Retro-arcade fans</b> who enjoy twitch-reflex, score-chasing "
            "games from the golden Atari era. They&rsquo;re the audience that will "
            "recognise the lineage the game is drawing from.",
            "<b>Other students and hobbyists</b> who are curious about how a "
            "game like this is built. I&rsquo;ve tried to keep the codebase small "
            "and readable so it can double as a learning artefact &mdash; I know "
            "I would&rsquo;ve liked to read one when I was starting out.",
        ]),
    ]

    # ------------------------------------------------------------------
    # 4. Feature List
    # ------------------------------------------------------------------
    story += [
        PageBreak(),
        Paragraph("4. Feature List", STYLES["H1"]),
        Paragraph(
            "I&rsquo;ve split the features across the two submission milestones. "
            "Everything in the <b>Mid-term</b> column is already delivered and "
            "playable in the prototype that accompanies this document; the "
            "<b>End-term</b> column is what I plan to add between now and "
            "13 May 2026.",
            STYLES["Body"],
        ),
    ]

    feature_data = [
        [P("Area", "CellHead"),
         P("Mid-term (I&rsquo;ve delivered)", "CellHead"),
         P("End-term (I plan to add)", "CellHead")],
        [P("Movement"),
         P("Rotation + thrust with inertia; screen-wrap on all entities"),
         P("Hyperspace jump; optional inertial dampener for newcomers")],
        [P("Combat"),
         P("Cooldown-limited bullets; muzzle velocity inherits ship momentum"),
         P("Power-ups: shield, triple-shot, time-slow, piercing rounds")],
        [P("Enemies"),
         P("Three-stage splitting asteroids (large &rarr; medium &rarr; small)"),
         P("Hostile UFOs with chase + firing AI; a boss rock")],
        [P("Progression"),
         P("Wave-based difficulty ramp; score; 3 lives; respawn invulnerability"),
         P("Persistent high-score table; difficulty tiers; achievements")],
        [P("Presentation"),
         P("Retro-neon palette; vector outlines; parallax starfield; HUD"),
         P("Particle explosions; screen shake; SFX + adaptive music")],
        [P("States"),
         P("Menu &rarr; Playing &rarr; Game Over state machine"),
         P("Pause; settings; credits; how-to-play screens")],
        [P("Distribution"),
         P("PyInstaller spec producing a folder-distributable build"),
         P("One-click installer (Briefcase / Inno Setup) for Windows &amp; macOS")],
    ]
    story += [
        styled_table(feature_data, col_widths=[3.0 * cm, 6.6 * cm, 6.8 * cm]),
        Spacer(1, 10),
    ]

    story += shot(
        "03_split_moment.png",
        width_cm=14.0,
        caption="Figure 3. The splitting mechanic I built &mdash; medium fragments drift "
                "apart from a recent impact while a new bullet salvo closes on a "
                "large asteroid.",
    )

    # ------------------------------------------------------------------
    # 5. Technical Architecture
    # ------------------------------------------------------------------
    story += [
        Paragraph("5. Technical Architecture", STYLES["H1"]),
        Paragraph(
            "I&rsquo;ve structured the code around a classic <b>game-loop "
            "architecture</b>: a fixed-FPS clock drives three ordered phases "
            "every frame &mdash; <i>input</i>, <i>update</i>, and <i>draw</i>. "
            "Game state lives in a single "
            "<font name='Courier'>Game</font> orchestrator class that owns lists "
            "of entities (player, bullets, asteroids) and delegates behaviour to "
            "them. I picked this pattern because it&rsquo;s the one that keeps the "
            "code easiest to reason about when I come back to it later in the "
            "course.",
            STYLES["Body"],
        ),
        Paragraph("5.1 Module breakdown", STYLES["H2"]),
        Paragraph(
            "I deliberately split the project across small single-purpose "
            "files so that each file does one thing and the viva examiner (and "
            "future-me) can find everything quickly:",
            STYLES["Body"],
        ),
    ]

    arch_data = [
        [P("Module", "CellHead"), P("What it does", "CellHead")],
        [P("main.py", "CellMono"),
         P("Top-level launcher; starts the Game and hands over control.")],
        [P("game.py", "CellMono"),
         P("State machine (menu / playing / game-over), wave spawner, "
           "event dispatch, HUD.")],
        [P("player.py", "CellMono"),
         P("Ship physics &mdash; rotation, thrust, shooting, respawn invulnerability.")],
        [P("asteroid.py", "CellMono"),
         P("Procedural jagged polygon; drift, rotation, and splitting logic.")],
        [P("bullet.py", "CellMono"),
         P("Short-lived projectile with lifetime and screen wrap.")],
        [P("starfield.py", "CellMono"),
         P("Parallax background particles (cosmetic).")],
        [P("utils.py", "CellMono"),
         P("Toroidal-wrap and angle-to-vector helpers I reuse everywhere.")],
        [P("settings.py", "CellMono"),
         P("Centralised tuning constants &mdash; one place I can adjust game feel.")],
    ]
    story += [
        styled_table(arch_data, col_widths=[3.6 * cm, 12.8 * cm],
                     header_colour="#234063"),
        Spacer(1, 10),
    ]

    story += [
        Paragraph("5.2 What happens each frame", STYLES["H2"]),
        Paragraph(
            "At 60 FPS each frame runs through this pipeline: "
            "<b>(1) Events</b> &mdash; I drain the OS event queue; keypresses "
            "either change state or fire a bullet. "
            "<b>(2) Update</b> &mdash; the player reads held keys and integrates "
            "velocity; bullets count down their lifetime; asteroids drift and "
            "rotate. "
            "<b>(3) Collision</b> &mdash; a simple pairwise circle test resolves "
            "bullet-vs-asteroid (score + split) and player-vs-asteroid (life loss). "
            "<b>(4) Cull</b> &mdash; I filter out anything that died this frame. "
            "<b>(5) Wave check</b> &mdash; if the field is empty, I queue the "
            "next wave after a short delay. "
            "<b>(6) Draw</b> &mdash; I clear the screen, paint the starfield, "
            "asteroids, bullets, and ship, and finally the HUD / overlay on top.",
            STYLES["Body"],
        ),
        Paragraph("5.3 Design decisions I made", STYLES["H2"]),
        bullets([
            "<b>Circle-based collision.</b> Brute-force O(n&middot;m) is fine at "
            "the entity counts I deal with (&lt; 100). A spatial index would be "
            "engineering for imaginary problems.",
            "<b>Toroidal screen wrap.</b> I wrote the wrap logic once in "
            "<font name='Courier'>utils.wrap_position</font> and every moving "
            "entity reuses it &mdash; no duplicated edge-of-screen logic.",
            "<b>Pre-computed asteroid silhouettes.</b> Each asteroid generates "
            "its jagged vertex list once at spawn and I just rotate those vertices "
            "when I draw. Keeps the per-frame cost constant.",
            "<b>One file for all constants.</b> Every speed, cooldown, spawn "
            "count, and colour lives in <font name='Courier'>settings.py</font>. "
            "When I want to tune game feel, I edit one file.",
            "<b>No external assets.</b> Everything visible is drawn with "
            "primitives (lines, polygons, circles). This keeps the prototype "
            "small, removes an entire class of loading bugs, and honours the "
            "course&rsquo;s &lsquo;no datasets&rsquo; rule.",
        ]),
    ]

    # ------------------------------------------------------------------
    # 6. Framework Justification
    # ------------------------------------------------------------------
    story += [
        PageBreak(),
        Paragraph("6. Why I Chose Pygame", STYLES["H1"]),
        Paragraph(
            "The course brief lists Flet, PyQt, Tkinter, Kivy, PySide, and "
            "NiceGUI as example GUI frameworks and explicitly says I can use "
            "frameworks outside the list as long as I&rsquo;m aware of what I&rsquo;m "
            "using. I went with <b>pygame</b> because, for a game specifically, "
            "it&rsquo;s the most direct fit in the Python ecosystem. My reasons:",
            STYLES["Body"],
        ),
        bullets([
            "<b>It&rsquo;s purpose-built for 2D games.</b> Pygame wraps SDL and "
            "gives me a low-latency per-frame event + render loop &mdash; exactly "
            "the shape I need. GUI toolkits like PyQt or Tkinter are built "
            "around retained-mode widgets, which is the wrong abstraction "
            "for a real-time game.",
            "<b>It&rsquo;s minimal.</b> One "
            "<font name='Courier'>pip install pygame</font> and I&rsquo;m done &mdash; "
            "no Qt binaries, no web runtime, no Node bridge. That makes the "
            "prototype easy to share and easy to package.",
            "<b>It packages cleanly.</b> Pygame + PyInstaller is a combination "
            "with a lot of prior art, and I&rsquo;ve already verified that it "
            "works for my project (see &sect;7).",
            "<b>It&rsquo;s transparent.</b> There&rsquo;s no scene graph or "
            "declarative layer hiding what happens each frame &mdash; the code I "
            "wrote is the code that runs. That makes it a lot easier for me to "
            "explain the architecture in the viva, which matters when the exam "
            "is partly an oral defence.",
            "<b>It&rsquo;s not on the discouraged list.</b> The brief specifically "
            "asked us to explore beyond Streamlit, Gradio, and Flask. Pygame "
            "isn&rsquo;t a web framework and sidesteps that pattern entirely.",
        ]),
        Paragraph(
            "<b>What I considered and ruled out.</b> <b>Tkinter</b> is in the "
            "standard library but its retained-mode model is awkward to drive "
            "at 60 FPS. <b>PyQt / PySide</b> can host games through QGraphicsView, "
            "but the ergonomics for tight game-loop code aren&rsquo;t great "
            "and the install footprint is heavy. <b>Kivy</b> is capable and "
            "does handle games, but it&rsquo;s a touch-first runtime that&rsquo;s "
            "heavier than I need here. <b>Flet</b> and <b>NiceGUI</b> are both "
            "lovely for dashboard-style apps but they render through a browser, "
            "which hurts input latency for a twitch-reflex game like this.",
            STYLES["Body"],
        ),
    ]

    # ------------------------------------------------------------------
    # 7. Packaging
    # ------------------------------------------------------------------
    story += [
        Paragraph("7. Packaging Plan", STYLES["H1"]),
        Paragraph(
            "The brief requires the final submission to be packageable into an "
            "installable / executable that runs on another machine. I wanted to "
            "confirm this worked from day one rather than discover a problem "
            "the night before end-term, so I&rsquo;ve set up <b>PyInstaller</b> "
            "already:",
            STYLES["Body"],
        ),
        Paragraph(
            "pip install pyinstaller<br/>"
            "pyinstaller AsteroidCommander.spec",
            STYLES["Mono"],
        ),
        Paragraph(
            "The <font name='Courier'>AsteroidCommander.spec</font> file that "
            "ships with the prototype declares the entry script, the hidden "
            "imports pygame needs, and a short exclude list for standard-library "
            "modules I&rsquo;m not using (tkinter, http, etc.) to keep the bundle "
            "small. Running that command produces "
            "<font name='Courier'>dist/AsteroidCommander/</font> &mdash; a "
            "self-contained folder that runs on a machine without Python "
            "installed.",
            STYLES["Body"],
        ),
        Paragraph(
            "<b>I&rsquo;ve already verified this works.</b> I built the prototype "
            "on my Linux machine (Python 3.13) and PyInstaller produced a "
            "runnable <font name='Courier'>AsteroidCommander</font> executable "
            "without errors. For the end-term, I plan to wrap that folder into "
            "a proper one-click installer &mdash; Inno Setup on Windows and a "
            "Briefcase <font name='Courier'>.dmg</font> on macOS.",
            STYLES["Body"],
        ),
    ]

    # ------------------------------------------------------------------
    # 8. Development Plan
    # ------------------------------------------------------------------
    story += [
        Paragraph("8. My Plan From Here", STYLES["H1"]),
        Paragraph(
            "Since I&rsquo;m the only person on this project, I&rsquo;ve tried "
            "to be realistic about what one person can finish in three weeks. "
            "Here&rsquo;s how I&rsquo;ve broken the remaining time up:",
            STYLES["Body"],
        ),
    ]

    plan_data = [
        [P("Phase", "CellHead"),
         P("Window", "CellHead"),
         P("What I&rsquo;ll be doing", "CellHead")],
        [P("Foundations <i>(done)</i>"),
         P("21 Apr 2026"),
         P("Module skeleton; movement, shooting, collision, splitting, "
           "waves, HUD, state machine; PyInstaller spec; headless smoke test.")],
        [P("Feel &amp; polish"),
         P("23 Apr &ndash; 28 Apr"),
         P("SFX, particle explosions, screen shake, a proper pause screen, "
           "adjustable rotation sensitivity.")],
        [P("Content"),
         P("29 Apr &ndash; 5 May"),
         P("Power-ups, an enemy UFO with simple chase-and-fire AI, a boss "
           "asteroid, and selectable difficulty tiers.")],
        [P("Distribution &amp; QA"),
         P("6 May &ndash; 12 May"),
         P("High-score persistence to disk, Windows / macOS installers, "
           "playtesting with friends, bug fixing.")],
        [P("End-term showcase"),
         P("13 May 2026"),
         P("Exhibition + submission + viva.")],
    ]
    story += [
        styled_table(plan_data, col_widths=[3.6 * cm, 3.2 * cm, 9.6 * cm]),
        Spacer(1, 10),
    ]

    # ------------------------------------------------------------------
    # 9. Risks
    # ------------------------------------------------------------------
    story += [
        Paragraph("9. Risks I&rsquo;m Watching", STYLES["H1"]),
        Paragraph(
            "Things I think could go wrong, and what I&rsquo;m doing about each:",
            STYLES["Body"],
        ),
    ]

    risk_data = [
        [P("Risk", "CellHead"),
         P("Likelihood", "CellHead"),
         P("What I&rsquo;m doing about it", "CellHead")],
        [P("PyInstaller misses a pygame dependency on a fresh machine"),
         P("Low"),
         P("I&rsquo;ve already listed the hidden imports explicitly in the "
           ".spec. Before end-term I&rsquo;ll also test the build on a clean "
           "VM so I don&rsquo;t discover a problem at the exhibition.")],
        [P("Game feel falls flat without audio"),
         P("Medium"),
         P("SFX and screen-shake are both booked into the Feel &amp; polish "
           "phase. Neither needs a heavy library &mdash; pygame.mixer is enough.")],
        [P("I over-scope and run out of time"),
         P("Medium"),
         P("The feature table in &sect;4 is my locked scope. Power-ups and "
           "the UFO are the only &lsquo;must&rsquo; items for end-term; everything "
           "else is a stretch that I&rsquo;ll drop before I sacrifice quality.")],
        [P("I accidentally use a dataset and fail the theme check"),
         P("Low"),
         P("The prototype uses zero external data &mdash; all visuals are "
           "primitive-drawn. Any future assets will be sprites / sounds I "
           "either make myself or source from royalty-free libraries.")],
    ]
    story += [
        styled_table(risk_data, col_widths=[5.8 * cm, 2.4 * cm, 8.2 * cm],
                     header_colour="#234063"),
        Spacer(1, 10),
    ]

    story += shot(
        "04_game_over.png",
        width_cm=13.0,
        caption="Figure 4. End-of-run screen &mdash; final score and restart prompt. "
                "Demonstrates my Menu &rarr; Playing &rarr; Game Over state machine "
                "closing the loop.",
    )

    # ------------------------------------------------------------------
    # 10. How to Run
    # ------------------------------------------------------------------
    story += [
        Paragraph("10. How to Run the Prototype", STYLES["H1"]),
        Paragraph(
            "From the prototype folder that accompanies this document:",
            STYLES["Body"],
        ),
        Paragraph(
            "pip install -r requirements.txt<br/>"
            "python main.py",
            STYLES["Mono"],
        ),
        Paragraph(
            "<b>Controls:</b> arrow keys (or WASD) to steer, <b>Space</b> to "
            "fire (hold for auto-fire), <b>Enter</b> to start or restart, "
            "<b>Esc</b> to quit.",
            STYLES["Body"],
        ),
    ]

    # ------------------------------------------------------------------
    # 11. Conclusion
    # ------------------------------------------------------------------
    story += [
        Paragraph("11. Closing Thoughts", STYLES["H1"]),
        Paragraph(
            "I picked this project because I wanted something I could actually "
            "finish on my own and still feel proud to demo. Asteroid Commander "
            "gives me that: a recognisable genre with a clean core mechanic, "
            "a small technical footprint, and a clear growth path from what "
            "I have today to what I&rsquo;ll show at the end-term exhibition. "
            "The prototype is already a playable, feel-good arcade experience; "
            "the rest of the course, for me, is about <i>polish, content, and "
            "distribution</i> rather than inventing new systems. I&rsquo;m "
            "looking forward to the viva &mdash; I&rsquo;m confident in the "
            "decisions behind every module and happy to walk through any of "
            "them.",
            STYLES["Body"],
        ),
        Spacer(1, 12),
        Paragraph(
            f"&mdash; {AUTHOR}",
            ParagraphStyle(
                "Sign", parent=STYLES["Body"],
                alignment=TA_LEFT,
                fontName="Helvetica-Oblique",
                textColor=colors.HexColor("#234063"),
            ),
        ),
    ]

    doc.build(story)
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    build()
