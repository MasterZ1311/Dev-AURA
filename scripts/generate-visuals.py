"""
Generate crisp, beginner-friendly visual diagrams and animated GIFs
for the Aura repository in docs/assets/visuals/.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "assets" / "visuals"

# Dark-slate high-contrast palette
BG = "#0F172A"
SURFACE = "#1E293B"
SURFACE_ALT = "#263349"
BORDER = "#334155"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
CYAN = "#38BDF8"
GREEN = "#34D399"
PINK = "#F472B6"
AMBER = "#FBBF24"
RED = "#F87171"
VIOLET = "#A78BFA"
BLUE = "#60A5FA"


def load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates: list[str] = []
    if mono:
        candidates = (
            ["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/consola.ttf"]
            if bold
            else ["C:/Windows/Fonts/consola.ttf", "C:/Windows/Fonts/consolab.ttf"]
        )
    else:
        candidates = (
            ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/segoeui.ttf"]
            if bold
            else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf"]
        )
    candidates.extend([
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ])
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


FONT_TITLE = load_font(24, bold=True)
FONT_SUBTITLE = load_font(15, bold=False)
FONT_H2 = load_font(17, bold=True)
FONT_BODY = load_font(14, bold=False)
FONT_BODY_B = load_font(14, bold=True)
FONT_SMALL = load_font(12, bold=False)
FONT_SMALL_B = load_font(12, bold=True)
FONT_MONO = load_font(13, bold=False, mono=True)
FONT_MONO_B = load_font(13, bold=True, mono=True)


def draw_header(
    draw: ImageDraw.ImageDraw,
    width: int,
    title: str,
    subtitle: str,
    step_idx: int | None = None,
    total_steps: int | None = None,
    accent: str = CYAN,
) -> None:
    draw.rectangle([0, 0, width, 74], fill="#0B1220")
    draw.line([0, 74, width, 74], fill=BORDER, width=2)
    draw.text((28, 14), title, font=FONT_TITLE, fill=TEXT)
    draw.text((28, 45), subtitle, font=FONT_SUBTITLE, fill=MUTED)

    if step_idx is not None and total_steps is not None:
        pill_text = f"STEP {step_idx + 1} / {total_steps}"
        tw = draw.textlength(pill_text, font=FONT_SMALL_B)
        px2 = width - 26
        px1 = px2 - tw - 24
        draw.rounded_rectangle([px1, 18, px2, 44], radius=13, fill=SURFACE, outline=accent, width=2)
        draw.text((px1 + 12, 24), pill_text, font=FONT_SMALL_B, fill=accent)

        # Progress dots
        dot_y = 58
        gap = 16
        start_x = px2 - (total_steps - 1) * gap - 6
        for i in range(total_steps):
            cx = start_x + i * gap
            r = 5 if i == step_idx else 3
            col = accent if i == step_idx else BORDER
            draw.ellipse([cx - r, dot_y - r, cx + r, dot_y + r], fill=col)


def draw_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    fill: str = SURFACE,
    outline: str = BORDER,
    width: int = 2,
    radius: int = 12,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_badge(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    fg: str,
    bg: str = SURFACE_ALT,
    border: str | None = None,
) -> int:
    tw = draw.textlength(text, font=FONT_SMALL_B)
    w = int(tw + 18)
    draw.rounded_rectangle([x, y, x + w, y + 24], radius=12, fill=bg, outline=border or fg, width=1)
    draw.text((x + 9, y + 5), text, font=FONT_SMALL_B, fill=fg)
    return x + w


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    color: str = CYAN,
    width: int = 3,
    head_len: int = 11,
) -> None:
    x1, y1 = start
    x2, y2 = end
    draw.line([x1, y1, x2, y2], fill=color, width=width)
    angle = math.atan2(y2 - y1, x2 - x1)
    a1 = angle + math.pi * 0.82
    a2 = angle - math.pi * 0.82
    p1 = (x2 + head_len * math.cos(a1), y2 + head_len * math.sin(a1))
    p2 = (x2 + head_len * math.cos(a2), y2 + head_len * math.sin(a2))
    draw.polygon([(x2, y2), p1, p2], fill=color)


def save_gif(frames: list[Image.Image], path: Path, duration: int = 1000) -> None:
    quantized = [
        f.convert("P", palette=Image.Palette.ADAPTIVE, colors=128, dither=Image.Dither.NONE)
        for f in frames
    ]
    quantized[0].save(
        path,
        save_all=True,
        append_images=quantized[1:],
        duration=duration,
        loop=0,
        optimize=False,
    )


# ---------------------------------------------------------------------------
# 1. aura-architecture-map.png (1200x680)
# ---------------------------------------------------------------------------
def build_architecture_map() -> None:
    w, h = 1200, 680
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    draw_header(
        draw,
        w,
        "Aura Engineering Architecture Map",
        "Connecting 7 Curriculum Tracks -> 7 Sovereign Learning Paths -> 8 Core Engineering Principles",
        accent=CYAN,
    )

    # Column headers
    col_specs = [
        (36, 368, "01. 7 CURRICULUM TRACKS", "docs/01-* .. docs/07-*", CYAN),
        (416, 784, "02. 7 SOVEREIGN LEARNING PATHS", "docs/learning-paths/", GREEN),
        (832, 1164, "03. 8 ENGINEERING PRINCIPLES", "docs/engineering-principles/", PINK),
    ]
    for x1, x2, title, sub, col in col_specs:
        draw_card(draw, (x1, 90, x2, 134), fill="#131F35", outline=col, width=2, radius=10)
        draw.text((x1 + 14, 96), title, font=FONT_SMALL_B, fill=col)
        draw.text((x1 + 14, 114), sub, font=FONT_SMALL, fill=MUTED)

    tracks = [
        ("01 Foundations & Setup", "OS, Terminal, PTY, IDE & LSP"),
        ("02 Git & GitHub Craft", "Rebase, Conventional Commits, PRs"),
        ("03 Code Craft & Arch", "SOLID, Type Safety, TDD Pyramid"),
        ("04 Fullstack & APIs", "REST/GraphQL, Auth, B+ Tree SQL"),
        ("05 DevOps & Cloud", "Docker, IaC, CI/CD, Canary Deploys"),
        ("06 Observability & Sec", "OTel Traces, OWASP, Postmortems"),
        ("07 Dev Aura & Soft Skills", "1-Page RFCs, Code Reviews, OSS"),
    ]

    paths = [
        ("Stage 1: Local-First Systems", "SQLite, Tauri 2.0, Rust FFI, 60 FPS UI"),
        ("Stage 2: Crypto & Zero-Trust", "Argon2id, AES-256-GCM, Double Ratchet"),
        ("Stage 3: High-Perf WASM", "Web Workers, Zero-Copy Buffers, PDF"),
        ("Stage 4: Real-Time Hardware", "Station Invariants, Berger Pairing"),
        ("Stage 5: Sovereign AI Swarms", "Local PyTorch, MCP Tools, Event Bus"),
        ("Stage 6: Distributed & 3D GPU", "OCC Locking, Double-Entry, GLSL"),
        ("Stage 7: P2P Mesh & Edge RF", "BitTorrent Wire, Wi-Fi Spatial Radar"),
    ]

    principles = [
        ("P1. Sovereign & Local-First", "Zero cloud lock-in, host compute"),
        ("P2. Privacy by Design", "Argon2id + ML-KEM-768 zero-trust"),
        ("P3. Invariant State Machines", "Physical reality & bracket rules"),
        ("P4. Client Heavy Compute", "Web Workers & WASM SIMD"),
        ("P5. Multi-Agent Choreography", "Decoupled event streams & MCP"),
        ("P6. Ethical Data Governance", "Ephemeral clinical & OAuth consent"),
        ("P7. Sensory Ergonomics", "60 FPS GLSL & harmonic biofeedback"),
        ("P8. Living SSoT & Specs", "Spec-driven dev & invariant tests"),
    ]

    # Draw Tracks (7 items)
    track_centers_r: list[tuple[int, int]] = []
    for i, (t_title, t_sub) in enumerate(tracks):
        y1 = 150 + i * 68
        y2 = y1 + 56
        draw_card(draw, (36, y1, 368, y2), fill=SURFACE, outline=BORDER, radius=10)
        draw.rectangle([36, y1 + 10, 41, y2 - 10], fill=CYAN)
        draw.text((52, y1 + 8), t_title, font=FONT_BODY_B, fill=TEXT)
        draw.text((52, y1 + 29), t_sub, font=FONT_SMALL, fill=MUTED)
        track_centers_r.append((368, (y1 + y2) // 2))

    # Draw Learning Paths (7 items)
    path_centers_l: list[tuple[int, int]] = []
    path_centers_r: list[tuple[int, int]] = []
    for i, (p_title, p_sub) in enumerate(paths):
        y1 = 150 + i * 68
        y2 = y1 + 56
        draw_card(draw, (416, y1, 784, y2), fill=SURFACE, outline=BORDER, radius=10)
        draw.rectangle([416, y1 + 10, 421, y2 - 10], fill=GREEN)
        draw.text((432, y1 + 8), p_title, font=FONT_BODY_B, fill=TEXT)
        draw.text((432, y1 + 29), p_sub, font=FONT_SMALL, fill=MUTED)
        path_centers_l.append((416, (y1 + y2) // 2))
        path_centers_r.append((784, (y1 + y2) // 2))

    # Draw Principles (8 items)
    prin_centers_l: list[tuple[int, int]] = []
    for i, (pr_title, pr_sub) in enumerate(principles):
        y1 = 150 + i * 59
        y2 = y1 + 49
        draw_card(draw, (832, y1, 1164, y2), fill=SURFACE, outline=BORDER, radius=10)
        draw.rectangle([832, y1 + 8, 837, y2 - 8], fill=PINK)
        draw.text((848, y1 + 6), pr_title, font=FONT_SMALL_B, fill=TEXT)
        draw.text((848, y1 + 25), pr_sub, font=FONT_SMALL, fill=MUTED)
        prin_centers_l.append((832, (y1 + y2) // 2))

    # Connectors Track -> Path
    for i in range(7):
        draw_arrow(draw, track_centers_r[i], path_centers_l[i], color=CYAN, width=2, head_len=8)

    # Connectors Path -> Principle (meaningful mappings)
    mappings = [
        (0, 0), (1, 1), (2, 3), (3, 2), (4, 4), (5, 5), (5, 6), (6, 7),
    ]
    for pi, pri in mappings:
        draw_arrow(draw, path_centers_r[pi], prin_centers_l[pri], color=GREEN, width=2, head_len=8)

    # Footer bar
    draw.rectangle([0, h - 40, w, h], fill="#0B1220")
    draw.line([0, h - 40, w, h - 40], fill=BORDER, width=1)
    draw.text(
        (36, h - 28),
        "Aura Philosophy: Determinism over speculation  |  Local sovereignty over cloud lock-in  |  Living SSoT",
        font=FONT_SMALL,
        fill=MUTED,
    )

    img.save(OUT_DIR / "aura-architecture-map.png")


# ---------------------------------------------------------------------------
# 2. 01-lsp-and-terminal-pipeline.gif (960x500, 4 frames)
# ---------------------------------------------------------------------------
def build_lsp_and_terminal_gif() -> None:
    w, h = 960, 500
    frames: list[Image.Image] = []
    steps = [
        ("1. You type in the Editor", "UI stays at 60 FPS while sending an async JSON-RPC notification"),
        ("2. Language Server parses AST", "Background worker builds symbol table & type-checks off the UI thread"),
        ("3. Diagnostics & Autocomplete return", "Editor paints red squiggles & completion popups without freezing"),
        ("4. Terminal -> PTY -> Shell", "Keystrokes flow through a Pseudo-Terminal (PTY) into zsh/bash/pwsh"),
    ]

    for idx, (st_title, st_desc) in enumerate(steps):
        img = Image.new("RGB", (w, h), BG)
        draw = ImageDraw.Draw(img)
        draw_header(draw, w, "IDE Language Server (LSP) & Terminal PTY Pipeline", st_title + " - " + st_desc, idx, 4, CYAN)

        # Top Section: LSP Pipeline
        draw_card(draw, (30, 92, 930, 315), fill="#131F35", outline=BORDER, radius=12)
        draw.text((48, 102), "A. LANGUAGE SERVER PROTOCOL (LSP) OVER JSON-RPC", font=FONT_SMALL_B, fill=CYAN)

        # Editor box
        ed_col = CYAN if idx in (0, 2) else BORDER
        draw_card(draw, (48, 134, 300, 294), fill=SURFACE, outline=ed_col, width=3 if idx in (0, 2) else 2)
        draw.text((64, 144), "Code Editor (VS Code / Neovim)", font=FONT_BODY_B, fill=TEXT)
        draw.text((64, 168), "user.ts", font=FONT_MONO, fill=MUTED)
        draw.rectangle([64, 192, 284, 276], fill="#0B1220", outline=BORDER)
        draw.text((74, 202), "const user = getUser();", font=FONT_MONO, fill=TEXT)
        draw.text((74, 224), "user.emai", font=FONT_MONO, fill=AMBER if idx == 0 else TEXT)
        if idx >= 2:
            # Red squiggle
            for sx in range(114, 152, 6):
                draw.line([sx, 241, sx + 3, 244], fill=RED, width=2)
                draw.line([sx + 3, 244, sx + 6, 241], fill=RED, width=2)
            # Autocomplete popup
            draw.rounded_rectangle([140, 246, 276, 274], radius=6, fill=SURFACE_ALT, outline=GREEN, width=1)
            draw.text((148, 253), "email: string", font=FONT_MONO_B, fill=GREEN)

        # JSON-RPC Channel
        draw_card(draw, (356, 158, 604, 270), fill=SURFACE_ALT, outline=AMBER if idx in (0, 2) else BORDER, width=2)
        draw.text((374, 168), "JSON-RPC 2.0 (stdin/stdout)", font=FONT_SMALL_B, fill=AMBER)
        if idx == 0:
            draw.text((374, 194), '{"method":"textDocument/didChange"}', font=FONT_SMALL, fill=CYAN)
            draw_arrow(draw, (304, 195), (352, 195), color=CYAN, width=3)
            draw_arrow(draw, (608, 195), (656, 195), color=CYAN, width=3)
        elif idx == 1:
            draw.text((374, 194), "UI Thread: 100% Responsive", font=FONT_SMALL_B, fill=GREEN)
            draw.text((374, 218), "Worker parsing AST...", font=FONT_SMALL, fill=MUTED)
        elif idx >= 2:
            draw.text((374, 194), '{"diagnostics": [...],', font=FONT_SMALL, fill=PINK)
            draw.text((374, 214), ' "completions": ["email"]}', font=FONT_SMALL, fill=GREEN)
            draw_arrow(draw, (656, 236), (608, 236), color=GREEN, width=3)
            draw_arrow(draw, (352, 236), (304, 236), color=GREEN, width=3)

        # Language Server box
        ls_col = GREEN if idx == 1 else BORDER
        draw_card(draw, (660, 134, 912, 294), fill=SURFACE, outline=ls_col, width=3 if idx == 1 else 2)
        draw.text((676, 144), "Language Server Process", font=FONT_BODY_B, fill=TEXT)
        draw.text((676, 168), "tsserver / rust-analyzer", font=FONT_MONO, fill=MUTED)
        draw.rectangle([676, 192, 896, 276], fill="#0B1220", outline=BORDER)
        draw.text((686, 202), "1. Parse Syntax Tree (AST)", font=FONT_SMALL, fill=CYAN if idx == 1 else MUTED)
        draw.text((686, 224), "2. Resolve Types & Imports", font=FONT_SMALL, fill=GREEN if idx == 1 else MUTED)
        draw.text((686, 246), "3. Emit Errors & Hints", font=FONT_SMALL, fill=PINK if idx >= 1 else MUTED)

        # Bottom Section: Terminal -> PTY -> Shell
        hl_term = idx == 3
        draw_card(draw, (30, 330, 930, 476), fill="#131F35", outline=VIOLET if hl_term else BORDER, width=3 if hl_term else 2, radius=12)
        draw.text((48, 342), "B. TERMINAL -> PSEUDO-TERMINAL (PTY) -> SHELL FLOW", font=FONT_SMALL_B, fill=VIOLET)

        boxes = [
            (48, 372, 280, 456, "1. Terminal Emulator", "Alacritty / Ghostty / Windows Terminal\nDraws glyphs & captures keys", CYAN),
            (340, 372, 620, 456, "2. PTY (Pseudo-Terminal)", "OS kernel pipe pair (master/slave)\nTranslates Ctrl+C & ANSI codes", VIOLET),
            (680, 372, 912, 456, "3. Shell & CLI Process", "zsh / bash / PowerShell\nRuns git, node, cargo, python", GREEN),
        ]
        for bx1, by1, bx2, by2, bt, bs, bc in boxes:
            draw_card(draw, (bx1, by1, bx2, by2), fill=SURFACE, outline=bc if hl_term else BORDER, width=2)
            draw.text((bx1 + 14, by1 + 10), bt, font=FONT_BODY_B, fill=bc if hl_term else TEXT)
            draw.text((bx1 + 14, by1 + 34), bs, font=FONT_SMALL, fill=MUTED)

        draw_arrow(draw, (284, 414), (336, 414), color=VIOLET if hl_term else MUTED, width=3)
        draw_arrow(draw, (624, 414), (676, 414), color=VIOLET if hl_term else MUTED, width=3)

        frames.append(img)

    save_gif(frames, OUT_DIR / "01-lsp-and-terminal-pipeline.gif", duration=1100)


# ---------------------------------------------------------------------------
# 3. 02-git-rebase-vs-merge.gif (960x500, 5 frames)
# ---------------------------------------------------------------------------
def draw_commit_node(draw: ImageDraw.ImageDraw, cx: int, cy: int, label: str, color: str, radius: int = 18) -> None:
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=SURFACE, outline=color, width=3)
    tw = draw.textlength(label, font=FONT_SMALL_B)
    draw.text((cx - tw / 2, cy - 7), label, font=FONT_SMALL_B, fill=TEXT)


def build_git_rebase_vs_merge_gif() -> None:
    w, h = 960, 500
    frames: list[Image.Image] = []
    steps = [
        ("1. Branching off main", "Both teams start from commit C2 on main and create feature commits F1, F2"),
        ("2. Meanwhile, main moves forward", "A teammate merges C3 into main while you worked on feature"),
        ("3. Option A: git merge", "Creates a new Merge Commit (M) tying both histories together"),
        ("4. Option B: git rebase main", "Replays F1' and F2' cleanly on top of C3"),
        ("5. Clean Linear History", "Rebase gives a straight, readable timeline; Merge preserves exact branch bubbles"),
    ]

    for idx, (st_title, st_desc) in enumerate(steps):
        img = Image.new("RGB", (w, h), BG)
        draw = ImageDraw.Draw(img)
        draw_header(draw, w, "Git Rebase vs. Git Merge", st_title + " - " + st_desc, idx, 5, GREEN)

        # Left Panel: git merge
        draw_card(draw, (28, 92, 468, 442), fill="#131F35", outline=PINK if idx in (2, 4) else BORDER, width=2)
        draw.text((46, 106), "OPTION A: git merge main", font=FONT_H2, fill=PINK)
        draw.text((46, 130), "Preserves branch bubble + adds Merge Commit", font=FONT_SMALL, fill=MUTED)

        # main line
        draw.line([70, 220, 210, 220], fill=CYAN, width=4)
        if idx >= 1:
            draw.line([210, 220, 285, 220], fill=CYAN, width=4)
        if idx >= 2:
            draw.line([285, 220, 390, 220], fill=CYAN, width=4)

        # feature branch
        draw.line([210, 220, 250, 310], fill=AMBER, width=4)
        draw.line([250, 310, 330, 310], fill=AMBER, width=4)
        if idx >= 2:
            draw.line([330, 310, 390, 220], fill=PINK, width=4)

        draw_commit_node(draw, 95, 220, "C1", CYAN)
        draw_commit_node(draw, 175, 220, "C2", CYAN)
        if idx >= 1:
            draw_commit_node(draw, 265, 220, "C3", CYAN)
        draw_commit_node(draw, 250, 310, "F1", AMBER)
        draw_commit_node(draw, 330, 310, "F2", AMBER)
        if idx >= 2:
            draw_commit_node(draw, 390, 220, "M", PINK, radius=20)
            draw_badge(draw, 345, 165, "Merge Bubble", PINK)

        draw.text((46, 392), "Pros: Never rewrites history (safe on shared branches)", font=FONT_SMALL, fill=TEXT)
        draw.text((46, 412), "Cons: Noisy diamond loops in git log", font=FONT_SMALL, fill=MUTED)

        # Right Panel: git rebase
        draw_card(draw, (492, 92, 932, 442), fill="#131F35", outline=GREEN if idx >= 3 else BORDER, width=2)
        draw.text((510, 106), "OPTION B: git rebase main", font=FONT_H2, fill=GREEN)
        draw.text((510, 130), "Replays feature commits onto latest main", font=FONT_SMALL, fill=MUTED)

        draw.line([534, 220, 670, 220], fill=CYAN, width=4)
        if idx >= 1:
            draw.line([670, 220, 740, 220], fill=CYAN, width=4)

        if idx < 3:
            draw.line([670, 220, 710, 310], fill=AMBER, width=4)
            draw.line([710, 310, 790, 310], fill=AMBER, width=4)
            draw_commit_node(draw, 710, 310, "F1", AMBER)
            draw_commit_node(draw, 790, 310, "F2", AMBER)
        else:
            # Replayed straight line
            draw.line([740, 220, 895, 220], fill=GREEN, width=4)
            draw_commit_node(draw, 815, 220, "F1'", GREEN)
            draw_commit_node(draw, 890, 220, "F2'", GREEN)
            draw_badge(draw, 760, 165, "Straight Line!", GREEN)
            if idx == 3:
                # Ghost old commits
                draw_commit_node(draw, 710, 310, "F1", BORDER)
                draw_commit_node(draw, 790, 310, "F2", BORDER)
                draw_arrow(draw, (725, 290), (802, 242), color=GREEN, width=2)
                draw_arrow(draw, (802, 290), (876, 242), color=GREEN, width=2)

        draw_commit_node(draw, 560, 220, "C1", CYAN)
        draw_commit_node(draw, 640, 220, "C2", CYAN)
        if idx >= 1:
            draw_commit_node(draw, 730, 220, "C3", CYAN)

        draw.text((510, 392), "Pros: Clean linear git log & easy git bisect", font=FONT_SMALL, fill=TEXT)
        draw.text((510, 412), "Rule: Only rebase local/unshared feature branches", font=FONT_SMALL, fill=AMBER)

        # Footer rule
        draw.text((32, 462), "Golden Rule: Merge for shared main history; Rebase your local feature branch before opening a PR.", font=FONT_BODY_B, fill=CYAN)

        frames.append(img)

    save_gif(frames, OUT_DIR / "02-git-rebase-vs-merge.gif", duration=1050)


# ---------------------------------------------------------------------------
# 4. 03-tdd-red-green-refactor.gif (960x500, 4 frames)
# ---------------------------------------------------------------------------
def build_tdd_gif() -> None:
    w, h = 960, 500
    frames: list[Image.Image] = []
    steps = [
        ("1. RED: Write a failing test first", "Define the expected behavior before writing production code"),
        ("2. GREEN: Write minimal passing code", "Make the test pass as simply as possible—no over-engineering"),
        ("3. REFACTOR: Clean up with safety net", "Improve readability & remove duplication while all tests stay green"),
        ("4. REPEAT & Scale with the Testing Pyramid", "60% fast Unit tests, 30% Integration tests, 10% E2E browser tests"),
    ]

    for idx, (st_title, st_desc) in enumerate(steps):
        img = Image.new("RGB", (w, h), BG)
        draw = ImageDraw.Draw(img)
        accent = [RED, GREEN, CYAN, AMBER][idx]
        draw_header(draw, w, "TDD Cycle (Red-Green-Refactor) & Testing Pyramid", st_title + " - " + st_desc, idx, 4, accent)

        # Left: TDD Cycle
        draw_card(draw, (30, 96, 510, 466), fill="#131F35", outline=BORDER, radius=12)
        draw.text((48, 110), "THE TDD FEEDBACK LOOP", font=FONT_H2, fill=TEXT)

        # Triangle positions
        nodes = [
            (270, 190, "1. RED", "Write failing test", RED, idx == 0),
            (390, 345, "2. GREEN", "Minimal code to pass", GREEN, idx == 1),
            (150, 345, "3. REFACTOR", "Clean up safely", CYAN, idx == 2),
        ]
        # Arrows between nodes
        draw_arrow(draw, (305, 222), (370, 305), color=GREEN if idx == 1 else BORDER, width=3)
        draw_arrow(draw, (325, 345), (215, 345), color=CYAN if idx == 2 else BORDER, width=3)
        draw_arrow(draw, (170, 305), (235, 222), color=RED if idx == 0 else BORDER, width=3)

        for cx, cy, nt, ns, nc, active in nodes:
            r_w, r_h = 84, 34
            draw_card(
                draw,
                (cx - r_w, cy - r_h, cx + r_w, cy + r_h),
                fill=SURFACE_ALT if active else SURFACE,
                outline=nc if active else BORDER,
                width=3 if active else 2,
                radius=12,
            )
            tw = draw.textlength(nt, font=FONT_BODY_B)
            draw.text((cx - tw / 2, cy - 20), nt, font=FONT_BODY_B, fill=nc)
            sw = draw.textlength(ns, font=FONT_SMALL)
            draw.text((cx - sw / 2, cy + 2), ns, font=FONT_SMALL, fill=TEXT if active else MUTED)

        # Terminal output box at bottom of left card
        draw.rectangle([48, 396, 492, 450], fill="#0B1220", outline=BORDER)
        if idx == 0:
            draw.text((60, 405), "$ vitest run", font=FONT_MONO, fill=MUTED)
            draw.text((60, 425), "FAIL  calculateTax(100) -> expected 18, got undefined", font=FONT_MONO_B, fill=RED)
        elif idx == 1:
            draw.text((60, 405), "$ vitest run", font=FONT_MONO, fill=MUTED)
            draw.text((60, 425), "PASS  1 passed (4ms) - minimal implementation works!", font=FONT_MONO_B, fill=GREEN)
        elif idx == 2:
            draw.text((60, 405), "$ vitest run  (after extracting TAX_RATE constant)", font=FONT_MONO, fill=MUTED)
            draw.text((60, 425), "PASS  1 passed (3ms) - zero regressions!", font=FONT_MONO_B, fill=CYAN)
        else:
            draw.text((60, 405), "$ vitest run --coverage", font=FONT_MONO, fill=MUTED)
            draw.text((60, 425), "PASS  Fast feedback loop keeps architecture clean.", font=FONT_MONO_B, fill=AMBER)

        # Right: Testing Pyramid
        draw_card(draw, (534, 96, 930, 466), fill="#131F35", outline=AMBER if idx == 3 else BORDER, width=2)
        draw.text((552, 110), "THE TESTING PYRAMID", font=FONT_H2, fill=TEXT)
        draw.text((552, 134), "Balance speed, cost, and confidence", font=FONT_SMALL, fill=MUTED)

        # E2E top trapezoid
        draw.polygon([(732, 175), (675, 245), (789, 245)], fill="#2D1F3D", outline=PINK, width=2)
        draw.text((805, 198), "10% E2E Tests", font=FONT_BODY_B, fill=PINK)
        draw.text((805, 218), "Slow, real browser", font=FONT_SMALL, fill=MUTED)

        # Integration middle trapezoid
        draw.polygon([(670, 253), (794, 253), (840, 325), (624, 325)], fill="#1B2E45", outline=CYAN, width=2)
        draw.text((662, 280), "30% Integration", font=FONT_BODY_B, fill=CYAN)
        draw.text((674, 300), "DB & API contracts", font=FONT_SMALL, fill=MUTED)

        # Unit base trapezoid
        draw.polygon([(619, 333), (845, 333), (898, 412), (566, 412)], fill="#16352E", outline=GREEN, width=2)
        draw.text((665, 355), "60% Unit Tests", font=FONT_BODY_B, fill=GREEN)
        draw.text((648, 377), "Milliseconds, pure logic", font=FONT_SMALL, fill=TEXT)

        draw.text((552, 430), "Fastest feedback at the bottom; highest realism at top.", font=FONT_SMALL, fill=MUTED)

        frames.append(img)

    save_gif(frames, OUT_DIR / "03-tdd-red-green-refactor.gif", duration=1050)


# ---------------------------------------------------------------------------
# 5. 04-btree-index-vs-seqscan.gif (960x500, 4 frames)
# ---------------------------------------------------------------------------
def build_btree_gif() -> None:
    w, h = 960, 500
    frames: list[Image.Image] = []
    steps = [
        ("Query: SELECT * FROM users WHERE id = 42;", "Comparing Sequential Scan vs. B+ Tree Index Scan"),
        ("Hop 1: Root Page Check", "Seq Scan reads row 1..2000 | B+ Tree checks Root [<=50] -> goes Left"),
        ("Hop 2: Branch Page Check", "Seq Scan still scanning | B+ Tree checks Branch [40..50] -> goes Right"),
        ("Hop 3: Leaf Page -> Direct Row!", "Seq Scan: O(N) slow | B+ Tree: O(log N) in 3 hops (~0.2ms)"),
    ]

    for idx, (st_title, st_desc) in enumerate(steps):
        img = Image.new("RGB", (w, h), BG)
        draw = ImageDraw.Draw(img)
        draw_header(draw, w, "PostgreSQL Sequential Scan vs. B+ Tree Index", st_title + "  (" + st_desc + ")", idx, 4, CYAN)

        # Left: Sequential Scan
        draw_card(draw, (30, 96, 440, 466), fill="#131F35", outline=RED, width=2)
        draw.text((48, 110), "WITHOUT INDEX: Sequential Scan", font=FONT_H2, fill=RED)
        draw.text((48, 134), "Reads EVERY disk page from row 1 to N -> O(N)", font=FONT_SMALL, fill=MUTED)

        rows = ["id=1 (skip)", "id=2 (skip)", "...", "id=19 (skip)", "id=20 (skip)", "...", "id=41 (skip)", "id=42 (MATCH!)"]
        scan_limit = [0, 3, 6, 8][idx]
        for r_i, r_txt in enumerate(rows):
            ry1 = 166 + r_i * 31
            ry2 = ry1 + 25
            is_scanned = r_i < scan_limit
            is_match = r_i == 7 and idx == 3
            fill = "#3B1D26" if (is_scanned and not is_match) else ("#16352E" if is_match else SURFACE)
            out = GREEN if is_match else (RED if is_scanned else BORDER)
            draw_card(draw, (48, ry1, 422, ry2), fill=fill, outline=out, width=1, radius=6)
            draw.text((60, ry1 + 5), r_txt, font=FONT_MONO, fill=GREEN if is_match else (TEXT if is_scanned else MUTED))

        draw.text((48, 430), f"Pages read: {['0', '250', '600', '1,000+ (Slow!)'][idx]}", font=FONT_BODY_B, fill=RED)

        # Right: B+ Tree Index Scan
        draw_card(draw, (464, 96, 930, 466), fill="#131F35", outline=GREEN, width=2)
        draw.text((482, 110), "WITH INDEX: B+ Tree Index Scan", font=FONT_H2, fill=GREEN)
        draw.text((482, 134), "Balanced tree jumps straight to id=42 -> O(log N)", font=FONT_SMALL, fill=MUTED)

        # Root
        r_active = idx >= 1
        draw_card(draw, (612, 168, 782, 212), fill=SURFACE_ALT if r_active else SURFACE, outline=CYAN if r_active else BORDER, width=2)
        draw.text((634, 182), "Root: [ 25 | 50 ]", font=FONT_MONO_B, fill=CYAN if r_active else TEXT)

        # Branch nodes
        b1_active = idx >= 2
        draw_card(draw, (500, 254, 670, 298), fill=SURFACE_ALT if b1_active else SURFACE, outline=CYAN if b1_active else BORDER, width=2)
        draw.text((514, 268), "Branch: [ 35 | 40 ]", font=FONT_MONO_B, fill=CYAN if b1_active else TEXT)

        draw_card(draw, (724, 254, 894, 298), fill=SURFACE, outline=BORDER, width=1)
        draw.text((738, 268), "Branch: [ 60 | 80 ]", font=FONT_MONO, fill=MUTED)

        # Leaf nodes
        l_active = idx >= 3
        draw_card(draw, (490, 344, 680, 392), fill="#16352E" if l_active else SURFACE, outline=GREEN if l_active else BORDER, width=2)
        draw.text((502, 353), "Leaf: [40, 41, 42]", font=FONT_MONO_B, fill=GREEN if l_active else TEXT)
        draw.text((502, 371), "ptr -> Heap Page 7", font=FONT_SMALL, fill=MUTED)

        draw_card(draw, (714, 344, 904, 392), fill=SURFACE, outline=BORDER, width=1)
        draw.text((726, 358), "Leaf: [43, 44, 45]", font=FONT_MONO, fill=MUTED)

        # Arrows
        draw_arrow(draw, (660, 214), (585, 250), color=CYAN if idx >= 1 else BORDER, width=3 if idx >= 1 else 1)
        draw_arrow(draw, (735, 214), (805, 250), color=BORDER, width=1)
        draw_arrow(draw, (585, 300), (585, 340), color=GREEN if idx >= 2 else BORDER, width=3 if idx >= 2 else 1)

        draw.text((482, 430), f"Hops taken: {min(idx, 3)} / 3  (~0.2ms for millions of rows!)", font=FONT_BODY_B, fill=GREEN)

        frames.append(img)

    save_gif(frames, OUT_DIR / "04-btree-index-vs-seqscan.gif", duration=1050)


# ---------------------------------------------------------------------------
# 6. 05-canary-bluegreen-deploy.gif (960x500, 4 frames)
# ---------------------------------------------------------------------------
def build_canary_deploy_gif() -> None:
    w, h = 960, 500
    frames: list[Image.Image] = []
    steps = [
        ("1. Steady State: Blue v1.4 serves 100%", "All production traffic routes safely to Blue v1.4"),
        ("2. Canary Shift: 95% Blue / 5% Green", "Small slice of real traffic tests Green v1.5 for errors & latency"),
        ("3. Health Gate: /readyz & SLOs OK", "Zero 5xx spikes, p95 latency healthy -> safe to promote"),
        ("4. Full Cutover: 100% Green v1.5", "Blue v1.4 stays warm on standby for instant 1-click rollback"),
    ]

    for idx, (st_title, st_desc) in enumerate(steps):
        img = Image.new("RGB", (w, h), BG)
        draw = ImageDraw.Draw(img)
        draw_header(draw, w, "Zero-Downtime Canary & Blue-Green Deployment", st_title + " - " + st_desc, idx, 4, GREEN)

        # Users -> Load Balancer
        draw_card(draw, (36, 175, 220, 325), fill=SURFACE, outline=CYAN, width=2)
        draw.text((66, 205), "Live Users", font=FONT_H2, fill=TEXT)
        draw.text((54, 236), "10,000 req/min", font=FONT_MONO, fill=CYAN)
        draw.text((54, 260), "Zero dropped", font=FONT_SMALL, fill=GREEN)
        draw.text((54, 278), "connections", font=FONT_SMALL, fill=GREEN)

        draw_arrow(draw, (224, 250), (296, 250), color=CYAN, width=3)

        draw_card(draw, (300, 175, 510, 325), fill=SURFACE_ALT, outline=AMBER, width=2)
        draw.text((336, 198), "Load Balancer", font=FONT_H2, fill=AMBER)
        draw.text((322, 228), "Weighted Traffic Split:", font=FONT_SMALL, fill=MUTED)
        blue_pct = [100, 95, 50, 0][idx]
        green_pct = [0, 5, 50, 100][idx]
        draw.text((322, 252), f"Blue  v1.4 : {blue_pct:>3}%", font=FONT_MONO_B, fill=BLUE)
        draw.text((322, 276), f"Green v1.5 : {green_pct:>3}%", font=FONT_MONO_B, fill=GREEN)

        # Arrows to Blue and Green
        draw_arrow(draw, (514, 215), (604, 165), color=BLUE if blue_pct > 0 else BORDER, width=4 if blue_pct > 0 else 1)
        draw_arrow(draw, (514, 285), (604, 335), color=GREEN if green_pct > 0 else BORDER, width=4 if green_pct > 0 else 1)

        # Blue Cluster
        draw_card(draw, (608, 104, 924, 234), fill="#132238", outline=BLUE, width=3 if blue_pct > 0 else 1)
        draw.text((626, 118), f"BLUE CLUSTER (v1.4) - {blue_pct}%", font=FONT_BODY_B, fill=BLUE)
        draw.text((626, 146), "GET /readyz -> 200 OK", font=FONT_MONO, fill=TEXT)
        draw.text((626, 170), "Status: " + ("Active Primary" if blue_pct == 100 else ("Draining" if blue_pct > 0 else "Warm Standby (Rollback Ready)")), font=FONT_SMALL, fill=AMBER if blue_pct == 0 else MUTED)

        # Green Cluster
        draw_card(draw, (608, 266, 924, 396), fill="#122B27", outline=GREEN, width=3 if green_pct > 0 else 1)
        draw.text((626, 280), f"GREEN CLUSTER (v1.5) - {green_pct}%", font=FONT_BODY_B, fill=GREEN)
        draw.text((626, 308), "GET /readyz -> 200 OK", font=FONT_MONO, fill=GREEN if idx >= 1 else MUTED)
        if idx == 2:
            draw_badge(draw, 626, 342, "SLO Gate PASSED (0.0% 5xx)", GREEN)
        elif idx == 3:
            draw_badge(draw, 626, 342, "100% Production Live", GREEN)
        else:
            draw.text((626, 344), "Pre-warmed & awaiting traffic" if idx == 0 else "Canary metrics healthy", font=FONT_SMALL, fill=MUTED)

        # Bottom Rollback banner
        draw_card(draw, (36, 420, 924, 474), fill="#131F35", outline=PINK if idx in (1, 2) else BORDER, width=2)
        draw.text((54, 438), "Instant Rollback Safety Net: If Green /readyz fails or error rate > 1%, shift 100% back to Blue in < 2 seconds.", font=FONT_BODY, fill=TEXT)

        frames.append(img)

    save_gif(frames, OUT_DIR / "05-canary-bluegreen-deploy.gif", duration=1050)


# ---------------------------------------------------------------------------
# 7. 06-observability-otel-trace.gif (960x500, 4 frames)
# ---------------------------------------------------------------------------
def build_otel_trace_gif() -> None:
    w, h = 960, 500
    frames: list[Image.Image] = []
    steps = [
        ("1. Request enters API Gateway", "Assigns traceId=8f3a9c12 and starts root span"),
        ("2. Auth Service verifies JWT", "Child span (18ms) propagates traceparent header"),
        ("3. Billing Service -> PostgreSQL", "Slow unindexed query detected! (210ms bottleneck)"),
        ("4. Root Cause Found in Waterfall", "OpenTelemetry pinpoints exact slow span without guessing"),
    ]

    spans = [
        ("api-gateway", "POST /checkout", 0, 260, CYAN, "260ms"),
        ("auth-service", "verifyJWT()", 14, 38, GREEN, "24ms"),
        ("billing-svc", "createInvoice()", 42, 250, AMBER, "208ms"),
        ("postgres-db", "SELECT * FROM invoices (NO INDEX!)", 55, 240, RED, "185ms"),
    ]

    for idx, (st_title, st_desc) in enumerate(steps):
        img = Image.new("RGB", (w, h), BG)
        draw = ImageDraw.Draw(img)
        draw_header(draw, w, "OpenTelemetry Distributed Trace Waterfall", st_title + " - " + st_desc, idx, 4, AMBER)

        draw_card(draw, (30, 96, 930, 466), fill="#131F35", outline=BORDER, radius=12)
        draw.text((48, 110), "traceId: 8f3a9c12-44b1-90e2  |  Total Duration: 260ms", font=FONT_MONO_B, fill=CYAN)

        # Timeline ruler
        draw.line([340, 152, 900, 152], fill=BORDER, width=2)
        for ms in (0, 65, 130, 195, 260):
            tx = 340 + int((ms / 260) * 550)
            draw.line([tx, 146, tx, 158], fill=MUTED, width=1)
            draw.text((tx - 12, 132), f"{ms}ms", font=FONT_SMALL, fill=MUTED)

        visible_count = idx + 1 if idx < 3 else 4
        for s_i, (svc, op, start_ms, end_ms, col, dur) in enumerate(spans):
            y1 = 176 + s_i * 64
            y2 = y1 + 48
            active = s_i < visible_count
            draw_card(draw, (48, y1, 912, y2), fill=SURFACE if active else "#0F172A", outline=col if (active and s_i == 3 and idx >= 2) else BORDER, width=2 if (active and s_i == 3 and idx >= 2) else 1)

            draw.text((62, y1 + 6), svc, font=FONT_BODY_B, fill=col if active else BORDER)
            draw.text((62, y1 + 26), op, font=FONT_SMALL, fill=TEXT if active else BORDER)

            if active:
                bx1 = 340 + int((start_ms / 260) * 550)
                bx2 = 340 + int((end_ms / 260) * 550)
                draw.rounded_rectangle([bx1, y1 + 12, bx2, y2 - 12], radius=6, fill=col)
                draw.text((bx2 + 8, y1 + 16), dur, font=FONT_SMALL_B, fill=col)

        if idx == 3:
            draw_badge(draw, 48, 428, "Fix: Add B+ Tree Index on invoices(account_id) -> drops 185ms to 2ms!", GREEN)
        else:
            draw.text((48, 434), "Each service forwards traceparent header so all spans link to one traceId.", font=FONT_SMALL, fill=MUTED)

        frames.append(img)

    save_gif(frames, OUT_DIR / "06-observability-otel-trace.gif", duration=1050)


# ---------------------------------------------------------------------------
# 8. 07-rfc-and-code-review-flow.gif (960x500, 4 frames)
# ---------------------------------------------------------------------------
def build_rfc_and_review_gif() -> None:
    w, h = 960, 500
    frames: list[Image.Image] = []
    steps = [
        ("1. Problem -> 1-Page RFC", "Align on the 'Why' and tradeoffs before writing 1,000 lines of code"),
        ("2. Small PR + Automated CI", "Open a focused Pull Request (< 300 lines) with lint & tests green"),
        ("3. Constructive Code Review", "Use clear labels: [Blocking], [Nit], and [Praise] to remove ego"),
        ("4. Merged + ADR Recorded", "Ship to main and record the decision in docs/adr/ for future teammates"),
    ]

    for idx, (st_title, st_desc) in enumerate(steps):
        img = Image.new("RGB", (w, h), BG)
        draw = ImageDraw.Draw(img)
        draw_header(draw, w, "Team Engineering Workflow: RFC -> PR -> Review -> ADR", st_title + " - " + st_desc, idx, 4, PINK)

        stages = [
            (34, 234, "1. 1-Page RFC", "Problem & Tradeoffs", "Align early\nbefore coding", CYAN),
            (262, 462, "2. Focused PR + CI", "< 300 lines changed", "Tests & lint\nrun automatically", AMBER),
            (490, 706, "3. Kind Review", "Clear feedback tags", "[Blocking]\n[Nit]  [Praise]", PINK),
            (734, 926, "4. Merge + ADR", "Living SSoT", "Shipped & decision\ndocumented", GREEN),
        ]

        for s_i, (x1, x2, t, sub, body, col) in enumerate(stages):
            active = s_i == idx
            done = s_i < idx
            draw_card(
                draw,
                (x1, 108, x2, 268),
                fill=SURFACE_ALT if active else SURFACE,
                outline=col if (active or done) else BORDER,
                width=3 if active else 2,
            )
            draw.text((x1 + 14, 120), t, font=FONT_BODY_B, fill=col if (active or done) else MUTED)
            draw.text((x1 + 14, 144), sub, font=FONT_SMALL, fill=TEXT if (active or done) else MUTED)
            draw.line([x1 + 14, 170, x2 - 14, 170], fill=BORDER, width=1)
            draw.text((x1 + 14, 182), body, font=FONT_SMALL, fill=TEXT if active else MUTED)
            if s_i < 3:
                draw_arrow(draw, (x2 + 4, 188), (x2 + 24, 188), color=col if done or active else BORDER, width=3)

        # Detail card below
        draw_card(draw, (34, 292, 926, 466), fill="#131F35", outline=BORDER, radius=12)
        if idx == 0:
            draw.text((54, 310), "RFC Template (1 Page Max):", font=FONT_H2, fill=CYAN)
            draw.text((54, 342), "1. Context & Problem: Why are we doing this now?", font=FONT_BODY, fill=TEXT)
            draw.text((54, 368), "2. Proposed Solution & Alternatives Considered", font=FONT_BODY, fill=TEXT)
            draw.text((54, 394), "3. Security, Performance & Rollback Plan", font=FONT_BODY, fill=TEXT)
        elif idx == 1:
            draw.text((54, 310), "Pull Request & CI Gate:", font=FONT_H2, fill=AMBER)
            draw.text((54, 342), "[PASS] Unit & Integration Tests (42/42)", font=FONT_MONO, fill=GREEN)
            draw.text((54, 368), "[PASS] Linter, Typecheck & Secret Scan", font=FONT_MONO, fill=GREEN)
            draw.text((54, 394), "Tip: Small PRs get reviewed in 15 mins instead of sitting for 3 days.", font=FONT_BODY, fill=MUTED)
        elif idx == 2:
            draw.text((54, 310), "Constructive Review Labels (Critique the code, never the person):", font=FONT_H2, fill=PINK)
            draw_badge(draw, 54, 346, "[Blocking]", RED)
            draw.text((160, 350), "SQL injection risk here -> please use parameterized query.", font=FONT_BODY, fill=TEXT)
            draw_badge(draw, 54, 382, "[Nit]", AMBER)
            draw.text((160, 386), "Optional: rename `d` to `durationMs` for clarity.", font=FONT_BODY, fill=TEXT)
            draw_badge(draw, 54, 418, "[Praise]", GREEN)
            draw.text((160, 422), "Great test coverage on the edge cases!", font=FONT_BODY, fill=TEXT)
        else:
            draw.text((54, 310), "Merged + Architecture Decision Record (ADR):", font=FONT_H2, fill=GREEN)
            draw.text((54, 342), "docs/adr/0012-use-btree-index-for-invoices.md", font=FONT_MONO_B, fill=CYAN)
            draw.text((54, 372), "Future engineers can read WHY this choice was made without guessing.", font=FONT_BODY, fill=TEXT)
            draw_badge(draw, 54, 412, "Knowledge Preserved in Repo", GREEN)

        frames.append(img)

    save_gif(frames, OUT_DIR / "07-rfc-and-code-review-flow.gif", duration=1100)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_architecture_map()
    build_lsp_and_terminal_gif()
    build_git_rebase_vs_merge_gif()
    build_tdd_gif()
    build_btree_gif()
    build_canary_deploy_gif()
    build_otel_trace_gif()
    build_rfc_and_review_gif()

    print("Generated visual assets:")
    for p in sorted(OUT_DIR.iterdir()):
        print(f"  {p.name}: {p.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
