"""
Train Time Delay Prediction — Professional PPTX Generator
=========================================================
Generates a polished 16-slide presentation using python-pptx.
Run with:  python presentation/generate_pptx.py
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from lxml import etree
import copy
from pathlib import Path
import os

# ── Colour Palette ────────────────────────────────────────────────────────────
BG_DARK      = RGBColor(0x0D, 0x13, 0x24)   # near-black navy
BG_MID       = RGBColor(0x14, 0x1E, 0x36)   # dark navy
ACCENT_BLUE  = RGBColor(0x38, 0x8B, 0xFD)   # electric blue
ACCENT_TEAL  = RGBColor(0x2D, 0xD4, 0xBF)   # teal
ACCENT_AMBER = RGBColor(0xFB, 0xBF, 0x24)   # amber / gold
TEXT_WHITE   = RGBColor(0xF8, 0xFA, 0xFC)   # near-white
TEXT_GRAY    = RGBColor(0x94, 0xA3, 0xB8)   # muted grey
TEXT_LIGHT   = RGBColor(0xCB, 0xD5, 0xE1)   # light grey
CARD_BG      = RGBColor(0x1E, 0x29, 0x3B)   # card background
CARD_BORDER  = RGBColor(0x2D, 0x3E, 0x50)   # subtle border
GREEN_OK     = RGBColor(0x34, 0xD3, 0x99)   # success green
RED_WARN     = RGBColor(0xF8, 0x71, 0x71)   # warning red

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)

OUT_PATH = Path(__file__).parent / "Train_Time_Delay_Prediction.pptx"


# ── Helpers ───────────────────────────────────────────────────────────────────

def new_prs():
    prs = Presentation()
    prs.slide_width  = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def blank_slide(prs):
    blank_layout = prs.slide_layouts[6]   # completely blank
    return prs.slides.add_slide(blank_layout)


def solid_fill(shape, rgb: RGBColor):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb


def add_rect(slide, l, t, w, h, rgb: RGBColor, alpha=None):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE = 1
        l, t, w, h
    )
    solid_fill(shape, rgb)
    shape.line.fill.background()
    return shape


def add_textbox(slide, text, l, t, w, h,
                font_size=18, bold=False, italic=False,
                color=TEXT_WHITE, align=PP_ALIGN.LEFT,
                font_name="Calibri", wrap=True):
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size  = Pt(font_size)
    run.font.bold  = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name  = font_name
    return txBox


def add_multiline_textbox(slide, lines, l, t, w, h,
                           font_size=14, color=TEXT_WHITE,
                           align=PP_ALIGN.LEFT,
                           bold_first=False,
                           leading_pt=None,
                           font_name="Calibri"):
    """lines: list of (text, bold, color_override or None)"""
    txBox = slide.shapes.add_textbox(l, t, w, h)
    tf = txBox.text_frame
    tf.word_wrap = True
    for idx, item in enumerate(lines):
        if isinstance(item, str):
            text, bold, col = item, False, color
        else:
            text = item[0]
            bold = item[1] if len(item) > 1 else False
            col  = item[2] if len(item) > 2 and item[2] else color

        if idx == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = text
        run.font.size  = Pt(font_size)
        run.font.bold  = bold
        run.font.color.rgb = col
        run.font.name  = font_name
        if leading_pt:
            p.space_before = Pt(leading_pt)
    return txBox


def full_bg(slide, color=BG_DARK):
    add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, color)


def accent_line(slide, y=Inches(1.3), color=ACCENT_BLUE,
                l=Inches(0.5), w=Inches(12.33), h=Pt(2)):
    add_rect(slide, l, y, w, h, color)


def section_header(slide, label, x=Inches(0.6), y=Inches(0.25)):
    """Small coloured pill label above section."""
    pill = slide.shapes.add_shape(1, x, y, Inches(2.0), Pt(22))
    solid_fill(pill, ACCENT_BLUE)
    pill.line.fill.background()
    tf = pill.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = label
    run.font.size = Pt(9)
    run.font.bold = True
    run.font.color.rgb = TEXT_WHITE
    run.font.name = "Calibri"


def card(slide, l, t, w, h, fill=CARD_BG, border=CARD_BORDER):
    r = add_rect(slide, l, t, w, h, fill)
    r.line.color.rgb = border
    r.line.width = Pt(0.75)
    return r


# ── Slide builders ────────────────────────────────────────────────────────────

def slide_01_title(prs):
    sl = blank_slide(prs)
    full_bg(sl, BG_DARK)

    # gradient-like left panel
    add_rect(sl, 0, 0, Inches(5.5), SLIDE_H, RGBColor(0x0A, 0x17, 0x40))

    # accent strip
    add_rect(sl, Inches(5.5), 0, Pt(3), SLIDE_H, ACCENT_BLUE)

    # Train icon (simple rectangle shape representing a train)
    add_rect(sl, Inches(0.6), Inches(0.8), Inches(4.2), Pt(3), ACCENT_TEAL)

    # Main title
    add_textbox(sl, "🚆 Train Delay", Inches(0.6), Inches(1.1),
                Inches(4.6), Inches(1.5),
                font_size=42, bold=True, color=TEXT_WHITE)
    add_textbox(sl, "Prediction", Inches(0.6), Inches(2.2),
                Inches(4.6), Inches(1.0),
                font_size=42, bold=True, color=ACCENT_BLUE)
    add_textbox(sl, "AI-Powered System", Inches(0.6), Inches(3.1),
                Inches(4.6), Inches(0.6),
                font_size=18, bold=False, color=ACCENT_TEAL)

    # Subtitle line
    add_rect(sl, Inches(0.6), Inches(3.65), Inches(2.0), Pt(2), ACCENT_AMBER)

    add_textbox(sl, "Predicts arrival delays at upcoming stations\nusing real-time live data from Indian Railways",
                Inches(0.6), Inches(3.8), Inches(4.6), Inches(1.2),
                font_size=13, color=TEXT_GRAY)

    # Badges
    badge_colors = {
        "b0": RGBColor(0x0E, 0x22, 0x40),
        "b1": RGBColor(0x0B, 0x34, 0x2F),
        "b2": RGBColor(0x3E, 0x2F, 0x0A),
    }
    badge_fg = [ACCENT_BLUE, ACCENT_TEAL, ACCENT_AMBER]
    for i, (label, col) in enumerate([("Random Forest · 100 Trees", ACCENT_BLUE),
                                       ("127,610 Training Records", ACCENT_TEAL),
                                       ("FastAPI + Streamlit", ACCENT_AMBER)]):
        b = sl.shapes.add_shape(
            1, Inches(0.6), Inches(5.3 + i*0.42), Inches(4.2), Pt(26))
        solid_fill(b, badge_colors[f"b{i}"])
        b.line.color.rgb = col
        b.line.width = Pt(0.5)
        tf2 = b.text_frame
        tf2.word_wrap = False
        p2 = tf2.paragraphs[0]
        p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run()
        r2.text = label
        r2.font.size = Pt(9.5)
        r2.font.bold = True
        r2.font.color.rgb = col
        r2.font.name = "Calibri"

    # Right side — big visual stats
    stats = [
        ("83.4%",  "R² Score (RF)",  ACCENT_BLUE),
        ("6.26",   "MAE (minutes)",  ACCENT_TEAL),
        ("4 Trains", "Covered Routes", ACCENT_AMBER),
        ("475",    "Time Categories", GREEN_OK),
    ]
    for i, (val, lbl, col) in enumerate(stats):
        x = Inches(6.0) + (i % 2) * Inches(3.5)
        y = Inches(1.5) + (i // 2) * Inches(2.1)
        c = card(sl, x, y, Inches(3.1), Inches(1.75))
        add_rect(sl, x, y, Inches(0.08), Inches(1.75), col)
        add_textbox(sl, val, x + Inches(0.2), y + Inches(0.15),
                    Inches(2.8), Inches(0.9),
                    font_size=36, bold=True, color=col)
        add_textbox(sl, lbl, x + Inches(0.2), y + Inches(0.9),
                    Inches(2.8), Inches(0.6),
                    font_size=11, color=TEXT_GRAY)

    add_textbox(sl, "Machine Learning Project  ·  Indian Railways  ·  2024-25",
                Inches(5.6), Inches(6.9), Inches(7.5), Inches(0.4),
                font_size=9, color=TEXT_GRAY, align=PP_ALIGN.CENTER)
    return sl


def slide_02_problem(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "PROBLEM STATEMENT")
    add_textbox(sl, "Why Indian Railway Delays Matter",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl, y=Inches(1.3))

    # Three stat cards across top
    impact = [
        ("13+ Billion", "Passenger journeys per year", RED_WARN),
        ("30-60 min",   "Average delay on long routes", ACCENT_AMBER),
        ("₹200+ Cr",    "Economic loss per year due to delays", RED_WARN),
    ]
    for i, (val, lbl, col) in enumerate(impact):
        x = Inches(0.5) + i * Inches(4.2)
        c = card(sl, x, Inches(1.5), Inches(3.9), Inches(1.5))
        add_textbox(sl, val, x + Inches(0.2), Inches(1.6),
                    Inches(3.5), Inches(0.75),
                    font_size=26, bold=True, color=col)
        add_textbox(sl, lbl, x + Inches(0.2), Inches(2.25),
                    Inches(3.5), Inches(0.5),
                    font_size=11, color=TEXT_GRAY)

    # Problems listed
    problems = [
        ("🚦", "Passengers cannot plan connecting journeys without knowing if a train will be late."),
        ("📋", "Station staff have no advance signal to prepare platforms, berths, or catering."),
        ("🔄", "Cascading delays — one late train blocks the slot for the next departure."),
        ("📉", "No real-time, ML-driven delay prediction available publicly for Indian trains."),
    ]
    for i, (icon, text) in enumerate(problems):
        y = Inches(3.2) + i * Inches(0.82)
        add_textbox(sl, icon, Inches(0.6), y, Inches(0.5), Inches(0.6), font_size=18)
        c = card(sl, Inches(1.2), y, Inches(11.5), Inches(0.65), fill=CARD_BG)
        add_textbox(sl, text, Inches(1.4), y + Inches(0.08),
                    Inches(11.1), Inches(0.55),
                    font_size=13, color=TEXT_LIGHT)
    return sl


def slide_03_objective(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "OBJECTIVE & SOLUTION")
    add_textbox(sl, "What This System Does",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Left column — objective
    card(sl, Inches(0.5), Inches(1.5), Inches(5.8), Inches(5.5))
    add_textbox(sl, "🎯  Project Objective", Inches(0.7), Inches(1.65),
                Inches(5.4), Inches(0.5),
                font_size=16, bold=True, color=ACCENT_BLUE)
    add_rect(sl, Inches(0.7), Inches(2.1), Inches(4.5), Pt(1.5), ACCENT_BLUE)

    obj_lines = [
        "Given a train currently running on its route,",
        "predict the arrival delay (in minutes) at any",
        "upcoming station — before the train gets there.",
        "",
        "The system:",
        "  ✦  Fetches live train status from IRCTC API",
        "  ✦  Extracts delay patterns from passed stops",
        "  ✦  Applies a pre-trained Random Forest model",
        "  ✦  Returns predicted delay + adjusted arrival time",
    ]
    y = Inches(2.2)
    for line in obj_lines:
        add_textbox(sl, line, Inches(0.75), y, Inches(5.2), Inches(0.38),
                    font_size=12.5, color=TEXT_LIGHT if not line.startswith("  ✦") else ACCENT_TEAL)
        y += Inches(0.37)

    # Right column — users / output
    card(sl, Inches(6.6), Inches(1.5), Inches(6.2), Inches(2.4))
    add_textbox(sl, "👥  Who Benefits", Inches(6.8), Inches(1.65),
                Inches(5.8), Inches(0.5),
                font_size=16, bold=True, color=ACCENT_TEAL)
    for i, u in enumerate(["Travellers planning connections",
                             "Station managers & staff",
                             "Railway operations teams",
                             "Developers building transit apps"]):
        add_textbox(sl, f"  →  {u}", Inches(6.8), Inches(2.1) + i * Inches(0.42),
                    Inches(5.8), Inches(0.4), font_size=12, color=TEXT_LIGHT)

    card(sl, Inches(6.6), Inches(4.1), Inches(6.2), Inches(2.9))
    add_textbox(sl, "📤  System Output", Inches(6.8), Inches(4.25),
                Inches(5.8), Inches(0.5),
                font_size=16, bold=True, color=ACCENT_AMBER)
    for i, o in enumerate([("Predicted delay (minutes)", ACCENT_AMBER),
                             ("Adjusted expected arrival time", ACCENT_TEAL),
                             ("Covers all future stops on the route", TEXT_LIGHT)]):
        add_textbox(sl, f"  ◆  {o[0]}", Inches(6.8), Inches(4.7) + i * Inches(0.52),
                    Inches(5.8), Inches(0.45), font_size=12.5, color=o[1])
    return sl


def slide_04_architecture(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "SYSTEM ARCHITECTURE")
    add_textbox(sl, "End-to-End System Design",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Layer diagram: 5 horizontal layers
    layers = [
        ("DATA LAYER",       "IRCTC Live API  ·  Timetable API  ·  HuggingFace Dataset", ACCENT_BLUE,  Inches(1.4)),
        ("PROCESSING LAYER", "Feature Extraction  ·  Delay History  ·  Lag Features",    ACCENT_TEAL,  Inches(2.3)),
        ("ML LAYER",         "Random Forest Regressor  ·  model.pkl  ·  147 Features",   ACCENT_AMBER, Inches(3.2)),
        ("API LAYER",        "FastAPI Backend  ·  /live  ·  /predict  ·  CORS",          ACCENT_BLUE,  Inches(4.1)),
        ("UI LAYER",         "Streamlit Dashboard  ·  HTML+JS Frontend  ·  Vercel CDN",  GREEN_OK,     Inches(5.0)),
    ]
    for label, detail, col, y in layers:
        c = card(sl, Inches(0.5), y, Inches(12.3), Inches(0.7))
        add_rect(sl, Inches(0.5), y, Inches(0.08), Inches(0.7), col)
        add_textbox(sl, label, Inches(0.75), y + Inches(0.05),
                    Inches(2.3), Inches(0.6),
                    font_size=10, bold=True, color=col)
        add_textbox(sl, detail, Inches(3.2), y + Inches(0.1),
                    Inches(9.5), Inches(0.55),
                    font_size=11.5, color=TEXT_LIGHT)
        # Arrow down (except last)
        if y < Inches(5.0):
            add_rect(sl, Inches(6.5), y + Inches(0.68), Pt(2), Pt(14), TEXT_GRAY)
    return sl


def slide_05_dataset(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "DATASET & FEATURES")
    add_textbox(sl, "Training Data — What the Model Learned From",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Dataset summary card
    card(sl, Inches(0.5), Inches(1.5), Inches(12.3), Inches(1.2))
    stats = [
        ("Source", "HuggingFace: yadavsaurabh/indian-railways-runs"),
        ("Trains", "12625, 16306, 16325, 16346  (4 routes)"),
        ("Rows after cleaning", "127,610  (reported rows, no duplicates)"),
        ("Target variable", "delay_arrival_min  (continuous — minutes late at arrival)"),
    ]
    for i, (k, v) in enumerate(stats):
        x = Inches(0.7) + (i % 2) * Inches(6.2)
        y = Inches(1.6) + (i // 2) * Inches(0.42)
        add_textbox(sl, f"{k}:", x, y, Inches(2.0), Inches(0.38),
                    font_size=10, bold=True, color=ACCENT_BLUE)
        add_textbox(sl, v, x + Inches(2.1), y, Inches(3.9), Inches(0.38),
                    font_size=10, color=TEXT_LIGHT)

    # Feature groups
    groups = [
        ("Train Identity",    ACCENT_BLUE,  ["train_no", "train_type (Express/Superfast)", "seq (stop order)"]),
        ("Station Info",      ACCENT_TEAL,  ["station_code (one-hot)", "distance_km", "halts_here", "platform"]),
        ("Delay History",     ACCENT_AMBER, ["previous_delay", "previous_delay2", "previous_delay3",
                                              "previous_departure_delay", "last_three_delay_avg"]),
        ("Temporal",          GREEN_OK,     ["station_time_difference", "is_weekend", "month",
                                              "sch_arrival_hour", "Time (morning/noon/evening/night)"]),
        ("Spatial",           RED_WARN,     ["previous_distance_diff (km between consecutive stops)"]),
    ]
    col_w = Inches(2.4)
    for i, (grp, col, items) in enumerate(groups):
        x = Inches(0.5) + i * Inches(2.52)
        y_start = Inches(2.9)
        c = card(sl, x, y_start, col_w, Inches(4.1))
        add_rect(sl, x, y_start, col_w, Pt(3), col)
        add_textbox(sl, grp, x + Inches(0.1), y_start + Inches(0.1),
                    col_w - Inches(0.2), Inches(0.4),
                    font_size=10, bold=True, color=col)
        for j, feat in enumerate(items):
            add_textbox(sl, f"  · {feat}", x + Inches(0.05),
                        y_start + Inches(0.52) + j * Inches(0.5),
                        col_w - Inches(0.1), Inches(0.46),
                        font_size=9.5, color=TEXT_LIGHT)
    return sl


def slide_06_preprocessing(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "DATA PREPARATION")
    add_textbox(sl, "How Raw Data Was Cleaned & Engineered",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    steps = [
        ("1", "Filter Reported Rows",
         "Keep only rows where reported=1 and delay_arrival_min is not null.\n"
         "Remove duplicates. Result: 127,610 clean records.",
         ACCENT_BLUE),
        ("2", "Missing Value Handling",
         "Platform → filled with mode.\nDelay fields → filled with 0.\n"
         "String nulls → '0'. Numeric nulls → 0.",
         ACCENT_TEAL),
        ("3", "Lag Feature Engineering",
         "Sort by [train_no, journey_date, seq]. Then:\n"
         "previous_delay = shift(1) of delay_arrival_min\n"
         "last_three_delay_avg = shift(1).rolling(3).mean()",
         ACCENT_AMBER),
        ("4", "Time-Difference Feature",
         "station_time_difference = minutes from previous departure to this arrival.\n"
         "Wraps across midnight (+1440 min). Encoded as 475 categories.",
         GREEN_OK),
        ("5", "Temporal Extraction",
         "weekend (Mon–Sun), is_weekend (0/1), month (1–12),\n"
         "sch_arrival_hour (0–23), Time (morning/noon/evening/night).",
         ACCENT_BLUE),
        ("6", "Encoding Categoricals",
         "LabelEncoder on train_type.\n"
         "One-Hot Encoding (get_dummies) on station_code.\n"
         "Platform '1A'→1, '3A'→3; outliers (>10) → mode.",
         ACCENT_TEAL),
    ]
    for i, (num, title, body, col) in enumerate(steps):
        x = Inches(0.5) + (i % 3) * Inches(4.25)
        y = Inches(1.5) + (i // 3) * Inches(2.5)
        c = card(sl, x, y, Inches(4.0), Inches(2.3))
        # number badge
        badge = sl.shapes.add_shape(1, x + Inches(0.1), y + Inches(0.1),
                                     Inches(0.38), Inches(0.38))
        solid_fill(badge, col)
        badge.line.fill.background()
        tf_b = badge.text_frame
        p_b = tf_b.paragraphs[0]
        p_b.alignment = PP_ALIGN.CENTER
        r_b = p_b.add_run()
        r_b.text = num
        r_b.font.size = Pt(10)
        r_b.font.bold = True
        r_b.font.color.rgb = TEXT_WHITE
        r_b.font.name = "Calibri"

        add_textbox(sl, title, x + Inches(0.55), y + Inches(0.1),
                    Inches(3.3), Inches(0.4),
                    font_size=12, bold=True, color=col)
        add_textbox(sl, body, x + Inches(0.15), y + Inches(0.6),
                    Inches(3.7), Inches(1.5),
                    font_size=10.5, color=TEXT_LIGHT)
    return sl


def slide_07_algorithm(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "MACHINE LEARNING ALGORITHM")
    add_textbox(sl, "Random Forest Regressor — The Core Model",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Left — intuition
    card(sl, Inches(0.5), Inches(1.5), Inches(5.8), Inches(5.5))
    add_textbox(sl, "🌲  What is a Random Forest?",
                Inches(0.7), Inches(1.65), Inches(5.3), Inches(0.5),
                font_size=15, bold=True, color=ACCENT_BLUE)
    add_rect(sl, Inches(0.7), Inches(2.1), Inches(4.8), Pt(1.5), ACCENT_BLUE)

    intuition = [
        "A Random Forest is an ensemble of Decision Trees.",
        "",
        "Each tree learns a slightly different version of",
        "the problem by training on a random sample of",
        "data and a random subset of features.",
        "",
        "At prediction time, every tree produces its own",
        "delay estimate. The final prediction is the",
        "average across all 100 trees.",
        "",
        "This averaging eliminates the high variance",
        "of individual trees and produces stable,",
        "reliable predictions even with noisy data.",
    ]
    y = Inches(2.2)
    for line in intuition:
        add_textbox(sl, line, Inches(0.75), y, Inches(5.2), Inches(0.38),
                    font_size=11.5, color=TEXT_LIGHT)
        y += Inches(0.36)

    # Right — hyperparameters + comparison
    card(sl, Inches(6.6), Inches(1.5), Inches(6.2), Inches(2.3))
    add_textbox(sl, "⚙️  Actual Hyperparameters (model.pkl)",
                Inches(6.8), Inches(1.65), Inches(5.8), Inches(0.5),
                font_size=13, bold=True, color=ACCENT_AMBER)
    params = [
        ("n_estimators",     "100 trees"),
        ("max_depth",        "20 levels"),
        ("min_samples_leaf", "1"),
        ("min_samples_split","2"),
        ("random_state",     "42"),
        ("Total features",   "147"),
    ]
    for i, (k, v) in enumerate(params):
        y2 = Inches(2.1) + i * Inches(0.3)
        add_textbox(sl, k, Inches(6.8), y2, Inches(2.8), Inches(0.3),
                    font_size=11, color=TEXT_GRAY)
        add_textbox(sl, v, Inches(9.7), y2, Inches(2.8), Inches(0.3),
                    font_size=11, bold=True, color=ACCENT_AMBER)

    card(sl, Inches(6.6), Inches(4.0), Inches(6.2), Inches(3.0))
    add_textbox(sl, "📊  Model Comparison",
                Inches(6.8), Inches(4.15), Inches(5.8), Inches(0.4),
                font_size=13, bold=True, color=ACCENT_TEAL)
    headers = ["Model", "R²", "MAE (min)"]
    rows_data = [
        ("Linear Regression", "0.805", "—", TEXT_GRAY),
        ("Random Forest ★",   "0.834", "6.26", ACCENT_AMBER),
        ("LightGBM",          "0.853", "6.30", TEXT_GRAY),
    ]
    for ci, h in enumerate(headers):
        x3 = Inches(6.8) + ci * Inches(1.9)
        add_textbox(sl, h, x3, Inches(4.55), Inches(1.8), Inches(0.3),
                    font_size=10, bold=True, color=ACCENT_TEAL)
    for ri, (name, r2, mae, col) in enumerate(rows_data):
        y3 = Inches(4.85) + ri * Inches(0.5)
        bg_col = RGBColor(0x25, 0x35, 0x4A) if ri == 1 else CARD_BG
        add_rect(sl, Inches(6.65), y3, Inches(6.1), Inches(0.44), bg_col)
        vals = [name, r2, mae]
        for ci, v in enumerate(vals):
            x3 = Inches(6.8) + ci * Inches(1.9)
            add_textbox(sl, v, x3, y3 + Inches(0.06), Inches(1.8), Inches(0.35),
                        font_size=10.5, color=col,
                        bold=(ri == 1))
    add_textbox(sl, "★ RandomForest selected — best balance of accuracy and interpretability.",
                Inches(6.6), Inches(6.7), Inches(6.2), Inches(0.4),
                font_size=9, color=TEXT_GRAY, italic=True)
    return sl


def slide_08_training(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "HOW THE MODEL LEARNS")
    add_textbox(sl, "Training Workflow — From Data to model.pkl",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Horizontal pipeline
    steps2 = [
        ("📂", "Load CSVs",        "4 train CSVs from\nHuggingFace.\n127,610 rows."),
        ("🔧", "Preprocess",       "Filter, clean, fill\nmissing values,\nengineer features."),
        ("✂️", "Split 80/20",      "x_train, x_test,\ny_train, y_test\n(random_state=42)"),
        ("🌲", "Fit RF",           "100 trees trained\non x_train / y_train\n(max_depth=20)"),
        ("📏", "Evaluate",         "R²=0.834, MAE=6.26\non held-out\n20% test set"),
        ("💾", "Save",             "joblib.dump(model2,\n'model.pkl')\nfor inference"),
    ]
    box_w = Inches(2.0)
    for i, (icon, title, desc) in enumerate(steps2):
        x = Inches(0.4) + i * Inches(2.15)
        y = Inches(1.65)
        c = card(sl, x, y, box_w, Inches(2.4))
        add_textbox(sl, icon, x + Inches(0.65), y + Inches(0.1),
                    Inches(0.7), Inches(0.5), font_size=22)
        add_textbox(sl, title, x + Inches(0.1), y + Inches(0.6),
                    box_w - Inches(0.2), Inches(0.4),
                    font_size=11, bold=True, color=ACCENT_BLUE,
                    align=PP_ALIGN.CENTER)
        add_textbox(sl, desc, x + Inches(0.1), y + Inches(1.0),
                    box_w - Inches(0.2), Inches(1.2),
                    font_size=9.5, color=TEXT_LIGHT,
                    align=PP_ALIGN.CENTER)
        # Arrow
        if i < len(steps2) - 1:
            add_rect(sl, x + box_w + Pt(2), y + Inches(1.1),
                     Pt(10), Pt(2), ACCENT_BLUE)

    # What the model retains
    card(sl, Inches(0.5), Inches(4.3), Inches(12.3), Inches(2.7))
    add_textbox(sl, "What Is Stored in model.pkl (What the Model Remembers)?",
                Inches(0.7), Inches(4.45), Inches(11), Inches(0.45),
                font_size=14, bold=True, color=ACCENT_AMBER)

    learned = [
        ("100 Decision Trees", "Each tree is a hierarchy of if-else splits on feature thresholds.", ACCENT_BLUE),
        ("Split Points",        "Every node stores: which feature to split on and at what value.", ACCENT_TEAL),
        ("Leaf Values",         "Each leaf stores the average delay (in minutes) of training samples that reached it.", ACCENT_AMBER),
        ("feature_names_in_",  "147 feature names — model verifies input columns match training layout.", GREEN_OK),
    ]
    for i, (k, v, col) in enumerate(learned):
        x = Inches(0.7) + (i % 2) * Inches(6.2)
        y2 = Inches(4.95) + (i // 2) * Inches(0.72)
        add_textbox(sl, f"  ◆  {k}:", x, y2, Inches(2.3), Inches(0.42),
                    font_size=11, bold=True, color=col)
        add_textbox(sl, v, x + Inches(2.4), y2, Inches(3.7), Inches(0.42),
                    font_size=11, color=TEXT_LIGHT)
    return sl


def slide_09_inference(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "HOW PREDICTION WORKS")
    add_textbox(sl, "Inference Pipeline — Live Data to Delay Estimate",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # 7-step vertical flow on left
    steps3 = [
        ("①", "User selects train_no & station_code via UI", ACCENT_BLUE),
        ("②", "GET /live → IRCTC Live API + Timetable API fetched", ACCENT_TEAL),
        ("③", "Live stops matched to timetable by distance / name", ACCENT_AMBER),
        ("④", "Lag features computed: previous_delay, delay2, delay3, avg3", ACCENT_BLUE),
        ("⑤", "POST /predict → station_code → build DataFrame", ACCENT_TEAL),
        ("⑥", "One-hot encode station_code, reindex to 147 columns", ACCENT_AMBER),
        ("⑦", "model.predict(df) → minutes delay → compute arrival time", GREEN_OK),
    ]
    for i, (num, text, col) in enumerate(steps3):
        y = Inches(1.5) + i * Inches(0.72)
        c = card(sl, Inches(0.5), y, Inches(7.5), Inches(0.6))
        add_rect(sl, Inches(0.5), y, Pt(3), Inches(0.6), col)
        add_textbox(sl, num, Inches(0.65), y + Inches(0.1),
                    Inches(0.4), Inches(0.42),
                    font_size=13, bold=True, color=col)
        add_textbox(sl, text, Inches(1.15), y + Inches(0.1),
                    Inches(6.7), Inches(0.42),
                    font_size=12, color=TEXT_LIGHT)

    # Right — key notes
    card(sl, Inches(8.3), Inches(1.5), Inches(4.5), Inches(5.5))
    add_textbox(sl, "🔑  Key Design Decisions",
                Inches(8.5), Inches(1.65), Inches(4.1), Inches(0.5),
                font_size=14, bold=True, color=ACCENT_AMBER)
    notes = [
        ("Delay history not forward-filled",
         "Only stations already passed contribute delay history. "
         "No invented data for future stops."),
        ("Zero as default history",
         "If no previous stops observed yet, lag features default to 0 — "
         "matching training convention."),
        ("station_time_difference encoded",
         "The minutes-between-stations is mapped to one of 475 integer codes "
         "from preprocessing.json."),
        ("platform defaults to 1",
         "Live API provides no platform info; this matches training default."),
    ]
    for i, (title, body) in enumerate(notes):
        y2 = Inches(2.2) + i * Inches(1.1)
        add_textbox(sl, f"◆  {title}", Inches(8.5), y2,
                    Inches(4.1), Inches(0.4),
                    font_size=11, bold=True, color=ACCENT_TEAL)
        add_textbox(sl, body, Inches(8.5), y2 + Inches(0.38),
                    Inches(4.1), Inches(0.6),
                    font_size=10, color=TEXT_LIGHT)
    return sl


def slide_10_route_visual(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "ROUTE & SPATIAL TRACKING")
    add_textbox(sl, "Target Distance & Station Sequence Tracking",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Left side: Rendered high-res infographic image
    img_path = Path(__file__).parent / "route_distance_infographic.jpg"
    if img_path.exists():
        # Framed container card for the visual
        card(sl, Inches(0.5), Inches(1.5), Inches(7.6), Inches(5.4), fill=RGBColor(0x0A, 0x12, 0x24))
        sl.shapes.add_picture(str(img_path), Inches(0.6), Inches(1.6), width=Inches(7.4), height=Inches(4.16))
        # Caption bar below picture
        add_textbox(sl, "📍 Route Snapshot: Train at ERS (Ernakulam) projecting delay to TCR (Thrissur) ~366 km & 12 stops ahead",
                    Inches(0.7), Inches(5.85), Inches(7.2), Inches(0.8),
                    font_size=10.5, color=ACCENT_AMBER, italic=False)

    # Right side: How the ML model interprets spatial & distance features
    card(sl, Inches(8.3), Inches(1.5), Inches(4.5), Inches(5.4))
    add_textbox(sl, "🧠  How ML Interprets Distance",
                Inches(8.5), Inches(1.65), Inches(4.1), Inches(0.45),
                font_size=14, bold=True, color=ACCENT_TEAL)
    add_rect(sl, Inches(8.5), Inches(2.1), Inches(3.8), Pt(1.5), ACCENT_TEAL)

    spatial_notes = [
        ("Spatial Gap (previous_distance_diff)",
         "Computes exact kilometer distance between consecutive stops. Longer track stretches offer trains buffer time to make up delay or risk bottlenecks.",
         ACCENT_BLUE),
        ("Station Sequence (seq & halts_here)",
         "Stop sequence number (seq) and halt status (halts_here=1) indicate how many passenger boarding events remain before reaching the target.",
         ACCENT_AMBER),
        ("Lag Delay Momentum",
         "Observed arrival & departure delays at passed stations (previous_delay, last_three_delay_avg) propagate forward over this ~366 km span.",
         GREEN_OK),
        ("Scheduled vs Adjusted ETA",
         "The final RF prediction (e.g. +11 min) is added to the timetable scheduled arrival to calculate the exact real-time arrival clock time.",
         ACCENT_TEAL),
    ]

    for i, (heading, text, col) in enumerate(spatial_notes):
        y_pos = Inches(2.25) + i * Inches(1.15)
        add_textbox(sl, f"◆  {heading}", Inches(8.5), y_pos, Inches(4.1), Inches(0.35),
                    font_size=11, bold=True, color=col)
        add_textbox(sl, text, Inches(8.5), y_pos + Inches(0.32), Inches(4.1), Inches(0.75),
                    font_size=9.5, color=TEXT_LIGHT)

    return sl


def slide_11_walkthrough(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "PREDICTION WALKTHROUGH")
    add_textbox(sl, "Step-by-Step: Predicting Delay at Station TCR",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Scenario banner
    banner = card(sl, Inches(0.5), Inches(1.4), Inches(12.3), Inches(0.65),
                  fill=RGBColor(0x0C, 0x26, 0x52))
    add_textbox(sl, "🚂  Train 16346  |  Ernakulam–Mumbai Kamayani  |  Target: TCR (Thrissur)  |  Illustrative Example",
                Inches(0.7), Inches(1.5), Inches(11.9), Inches(0.45),
                font_size=11.5, color=ACCENT_AMBER, bold=True)

    # 5 cards
    steps4 = [
        ("INPUT",
         "train_no = 16346\nstation_code = TCR\nseq = 58",
         "Provided by user\nvia UI / API",
         ACCENT_BLUE),
        ("LIVE HISTORY\n(passed stops)",
         "ERS: delay = 0 min\nQLN: delay = 5 min\nKYJ: delay = 8 min",
         "Fetched from IRCTC API\nlive status endpoint",
         ACCENT_TEAL),
        ("LAG FEATURES\ncomputed",
         "previous_delay = 8\nprevious_delay2 = 5\nprevious_delay3 = 0\nlast_3_avg = 4.33",
         "Built from history,\nno forward fill",
         ACCENT_AMBER),
        ("MODEL INPUT\n(147 features)",
         "train_no=3, seq=58\ndist=366.2 km\nstation_TCR=1\ntime_diff=58.0→class 90\n...",
         "One-hot + reindex\nto match training",
         GREEN_OK),
        ("PREDICTION\noutput",
         "avg across 100 trees\n≈ 11 minutes",
         "Scheduled 09:45\n→ Predicted 09:56",
         RED_WARN),
    ]
    for i, (title, detail, note, col) in enumerate(steps4):
        x = Inches(0.5) + i * Inches(2.52)
        y = Inches(2.25)
        c = card(sl, x, y, Inches(2.35), Inches(4.5))
        add_rect(sl, x, y, Inches(2.35), Pt(3), col)
        add_textbox(sl, title, x + Inches(0.1), y + Inches(0.1),
                    Inches(2.1), Inches(0.55),
                    font_size=10, bold=True, color=col)
        add_textbox(sl, detail, x + Inches(0.1), y + Inches(0.65),
                    Inches(2.15), Inches(2.3),
                    font_size=10.5, color=TEXT_WHITE)
        add_rect(sl, x + Inches(0.1), y + Inches(3.1),
                 Inches(2.1), Pt(1), CARD_BORDER)
        add_textbox(sl, note, x + Inches(0.1), y + Inches(3.2),
                    Inches(2.15), Inches(1.0),
                    font_size=9.5, color=TEXT_GRAY, italic=True)
        # Arrow
        if i < 4:
            add_rect(sl, x + Inches(2.33), y + Inches(2.15),
                     Pt(10), Pt(2), ACCENT_BLUE)

    add_textbox(sl,
                "⚠️  Delay values and tree output shown are illustrative. "
                "Actual values depend on live API data at prediction time.",
                Inches(0.5), Inches(6.95), Inches(12.3), Inches(0.3),
                font_size=8.5, color=TEXT_GRAY, italic=True)
    return sl


def slide_11_evaluation(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "EVALUATION & RESULTS")
    add_textbox(sl, "Model Performance — What the Numbers Mean",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # Metric cards
    metrics = [
        ("R²  =  0.834",   "83.4% of variance in delay\nexplained by the model.\nHigher is better (max 1.0).", ACCENT_BLUE,  "RANDOM FOREST"),
        ("MAE  =  6.26",   "On average, predictions are\n6.26 minutes off from actual.\nIn minutes.", ACCENT_TEAL, "MEAN ABS. ERROR"),
        ("CV   =  0.699",  "5-fold cross-validated R².\nRepresents generalisation.\n~70% out-of-sample.", ACCENT_AMBER,  "CROSS-VALIDATION"),
    ]
    for i, (val, interp, col, label) in enumerate(metrics):
        x = Inches(0.5) + i * Inches(4.1)
        c = card(sl, x, Inches(1.5), Inches(3.8), Inches(2.2))
        add_rect(sl, x, Inches(1.5), Inches(3.8), Pt(3), col)
        add_textbox(sl, label, x + Inches(0.15), Inches(1.6),
                    Inches(3.5), Inches(0.3),
                    font_size=9, bold=True, color=col)
        add_textbox(sl, val, x + Inches(0.15), Inches(1.9),
                    Inches(3.5), Inches(0.75),
                    font_size=24, bold=True, color=col)
        add_textbox(sl, interp, x + Inches(0.15), Inches(2.65),
                    Inches(3.5), Inches(0.9),
                    font_size=11, color=TEXT_LIGHT)

    # Interpretation section
    card(sl, Inches(0.5), Inches(3.9), Inches(12.3), Inches(3.1))
    add_textbox(sl, "📌  Interpreting the Results",
                Inches(0.7), Inches(4.05), Inches(11), Inches(0.4),
                font_size=14, bold=True, color=ACCENT_AMBER)

    interps = [
        ("What R²=0.834 means",
         "The model correctly captures ~83% of delay variation — unusually strong for delay data "
         "where external shocks (signal failures, track issues) are inherently unpredictable.",
         ACCENT_BLUE),
        ("What MAE=6.26 min means",
         "In practice, predictions are within ~6 minutes on average. For a train that may run hours "
         "late, this gives actionable guidance.",
         ACCENT_TEAL),
        ("Gap: test R² (0.834) vs CV R² (0.699)",
         "The gap suggests mild overfitting to the test split or temporal leakage between "
         "training/test journeys. Use CV score as the conservative estimate.",
         RED_WARN),
    ]
    for i, (k, v, col) in enumerate(interps):
        y2 = Inches(4.5) + i * Inches(0.78)
        add_textbox(sl, f"  ◆  {k}:", Inches(0.7), y2, Inches(3.4), Inches(0.42),
                    font_size=11, bold=True, color=col)
        add_textbox(sl, v, Inches(4.2), y2, Inches(8.3), Inches(0.6),
                    font_size=10.5, color=TEXT_LIGHT)
    return sl


def slide_12_usage(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "REAL-WORLD USAGE")
    add_textbox(sl, "How a User Gets a Prediction",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    # User journey
    journey = [
        ("1", "Open App",         "Visit Streamlit dashboard\nor call REST API directly.", "🌐", ACCENT_BLUE),
        ("2", "Select Train",     "Choose from 4 trains:\n12625, 16306, 16325, 16346.", "🚆", ACCENT_TEAL),
        ("3", "Fetch Live",       "Click 'Fetch Live Data'.\n/live endpoint hits IRCTC.", "📡", ACCENT_AMBER),
        ("4", "Pick Station",     "Select the upcoming station\nyou want prediction for.", "📍", GREEN_OK),
        ("5", "Get Prediction",   "POST /predict returns delay\nin minutes + arrival time.", "🎯", RED_WARN),
    ]
    for i, (num, title, desc, icon, col) in enumerate(journey):
        x = Inches(0.5) + i * Inches(2.52)
        c = card(sl, x, Inches(1.5), Inches(2.35), Inches(2.5))
        add_textbox(sl, icon, x + Inches(0.9), Inches(1.6), Inches(0.6), Inches(0.6), font_size=26)
        add_textbox(sl, f"{num}. {title}", x + Inches(0.1), Inches(2.25),
                    Inches(2.15), Inches(0.42),
                    font_size=11, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(sl, desc, x + Inches(0.1), Inches(2.65),
                    Inches(2.15), Inches(1.1),
                    font_size=10, color=TEXT_LIGHT, align=PP_ALIGN.CENTER)

    # API endpoints
    card(sl, Inches(0.5), Inches(4.2), Inches(12.3), Inches(2.8))
    add_textbox(sl, "🔌  REST API Endpoints",
                Inches(0.7), Inches(4.35), Inches(11), Inches(0.4),
                font_size=14, bold=True, color=ACCENT_BLUE)
    endpoints = [
        ("GET  /live?train_no=16346",
         "Fetches live status + timetable, matches stops, computes lag features, returns JSON report."),
        ("POST /predict?station_code=TCR",
         "Reads latest live report from memory, runs model, returns predicted_delay_arrival_min + predict_time."),
        ("GET  /",
         "Serves embedded HTML+JS frontend for browser-based use."),
    ]
    for i, (ep, desc) in enumerate(endpoints):
        y2 = Inches(4.8) + i * Inches(0.65)
        add_textbox(sl, ep, Inches(0.7), y2, Inches(4.0), Inches(0.42),
                    font_size=10.5, bold=True, color=ACCENT_TEAL,
                    font_name="Courier New")
        add_textbox(sl, f"→  {desc}", Inches(4.9), y2, Inches(7.9), Inches(0.52),
                    font_size=10.5, color=TEXT_LIGHT)
    return sl


def slide_13_limitations(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "LIMITATIONS & CHALLENGES")
    add_textbox(sl, "Known Constraints and Reliability Considerations",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    items = [
        ("🔴", "Narrow Route Coverage",
         "Only 4 trains are supported. The model was trained exclusively on these routes — "
         "predictions for other trains are not possible without retraining."),
        ("🟡", "Timetable Dependency",
         "station_time_difference is derived from scheduled times. If timetables change or "
         "differ from the IRCTC API, feature values shift away from training distribution."),
        ("🟡", "No Platform Data",
         "The live API does not provide platform numbers. All predictions default platform=1, "
         "which may differ from actual platform used during training."),
        ("🔴", "Unpredictable Shocks",
         "Signal failures, track blockages, flooding, protests — events with no historical "
         "pattern cannot be predicted. These inflate real-world error."),
        ("🟡", "Test vs CV Gap (R² 0.834 vs 0.699)",
         "A 13-point gap between test and CV R² suggests possible temporal leakage. "
         "Records from the same journey may appear in both train and test splits."),
        ("🟡", "API Key Dependency",
         "Real-time predictions require a valid IRCTC API key. Without it, the system "
         "falls back to historical average estimates only."),
    ]
    for i, (dot, title, body) in enumerate(items):
        x = Inches(0.5) + (i % 2) * Inches(6.3)
        y = Inches(1.5) + (i // 2) * Inches(1.65)
        c = card(sl, x, y, Inches(6.0), Inches(1.5))
        add_textbox(sl, dot, x + Inches(0.15), y + Inches(0.15),
                    Inches(0.4), Inches(0.4), font_size=16)
        add_textbox(sl, title, x + Inches(0.65), y + Inches(0.15),
                    Inches(5.1), Inches(0.4),
                    font_size=12, bold=True, color=TEXT_WHITE)
        add_textbox(sl, body, x + Inches(0.15), y + Inches(0.6),
                    Inches(5.7), Inches(0.75),
                    font_size=10.5, color=TEXT_GRAY)
    return sl


def slide_14_improvements(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "POSSIBLE IMPROVEMENTS")
    add_textbox(sl, "Realistic Future Enhancements",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    improvements = [
        ("📈", "Expand to More Trains",
         "Re-collect data from additional trains on HuggingFace dataset and retrain on a larger corpus.",
         ACCENT_BLUE),
        ("🔧", "Fix Temporal Splits",
         "Use time-based train/test split (e.g., last N months as test) to prevent journey-level leakage.",
         ACCENT_TEAL),
        ("⚡", "Real-Time Retraining",
         "Collect new live observations daily and retrain periodically to adapt to timetable changes.",
         ACCENT_AMBER),
        ("📉", "RMSE-Optimised Objective",
         "LightGBM or XGBoost with Huber loss to reduce sensitivity to extreme delay outliers.",
         GREEN_OK),
        ("🗺️", "Graph-Based Features",
         "Model train-route topology as a graph — add upstream delay propagation as an explicit feature.",
         RED_WARN),
        ("📱", "Push Notifications",
         "Alert passengers 30–60 min before station arrival when predicted delay exceeds threshold.",
         ACCENT_BLUE),
    ]
    for i, (icon, title, body, col) in enumerate(improvements):
        x = Inches(0.5) + (i % 3) * Inches(4.1)
        y = Inches(1.5) + (i // 3) * Inches(2.1)
        c = card(sl, x, y, Inches(3.85), Inches(1.9))
        add_rect(sl, x, y, Pt(3), Inches(1.9), col)
        add_textbox(sl, icon, x + Inches(0.2), y + Inches(0.1),
                    Inches(0.5), Inches(0.5), font_size=20)
        add_textbox(sl, title, x + Inches(0.75), y + Inches(0.12),
                    Inches(2.9), Inches(0.42),
                    font_size=12, bold=True, color=col)
        add_textbox(sl, body, x + Inches(0.2), y + Inches(0.6),
                    Inches(3.5), Inches(1.1),
                    font_size=10.5, color=TEXT_LIGHT)
    return sl


def slide_15_takeaways(prs):
    sl = blank_slide(prs)
    full_bg(sl)
    section_header(sl, "KEY TAKEAWAYS")
    add_textbox(sl, "What This Project Demonstrates",
                Inches(0.6), Inches(0.6), Inches(10), Inches(0.7),
                font_size=28, bold=True, color=TEXT_WHITE)
    accent_line(sl)

    takeaways = [
        (ACCENT_BLUE,  "End-to-End ML System",
         "From raw historical CSV files through feature engineering, model training, evaluation, "
         "saved model, live API integration, and a production web interface."),
        (ACCENT_TEAL,  "Feature Engineering is Key",
         "Lag features (previous_delay, delay2, delay3, avg3) encode the momentum of a train's "
         "journey — these are the most informative signals the model has."),
        (ACCENT_AMBER, "Random Forest Excels Here",
         "RF handles mixed feature types (numeric lags + one-hot stations), is robust to "
         "outliers, and provides reliable predictions across diverse delay patterns."),
        (GREEN_OK,     "Preprocessing Consistency",
         "The same encoding (station_time_difference → 475 integer codes, station_code → one-hot, "
         "feature order) must match between training and inference — enforced via preprocessing.json."),
        (RED_WARN,     "Real Data Challenges",
         "API mismatch, missing platforms, timetable discrepancies, and temporal leakage are real "
         "engineering problems — not academic concerns. This project addresses all of them."),
        (ACCENT_BLUE,  "Actionable Predictions",
         "The output is not just a number — it is converted to an adjusted arrival time that "
         "passengers and operators can use directly."),
    ]
    for i, (col, title, body) in enumerate(takeaways):
        x = Inches(0.5) + (i % 2) * Inches(6.3)
        y = Inches(1.5) + (i // 2) * Inches(1.65)
        c = card(sl, x, y, Inches(6.0), Inches(1.5))
        add_rect(sl, x, y, Pt(3), Inches(1.5), col)
        add_textbox(sl, f"◆  {title}", x + Inches(0.2), y + Inches(0.1),
                    Inches(5.6), Inches(0.42),
                    font_size=12.5, bold=True, color=col)
        add_textbox(sl, body, x + Inches(0.2), y + Inches(0.55),
                    Inches(5.6), Inches(0.85),
                    font_size=10.5, color=TEXT_LIGHT)
    return sl


def slide_16_qanda(prs):
    sl = blank_slide(prs)
    full_bg(sl, BG_DARK)
    # Dark gradient panel
    add_rect(sl, 0, 0, SLIDE_W, SLIDE_H, RGBColor(0x0A, 0x17, 0x40))

    # Accent strip
    add_rect(sl, 0, Inches(3.4), SLIDE_W, Pt(3), ACCENT_BLUE)

    # Giant Q
    add_textbox(sl, "?", Inches(0.5), Inches(0.5), Inches(3), Inches(5),
                font_size=200, bold=True,
                color=RGBColor(0x1A, 0x2F, 0x60))

    add_textbox(sl, "Questions & Answers",
                Inches(3.5), Inches(1.6), Inches(9.0), Inches(1.4),
                font_size=52, bold=True, color=TEXT_WHITE)
    add_textbox(sl, "Thank you for watching.",
                Inches(3.5), Inches(3.0), Inches(9.0), Inches(0.7),
                font_size=20, color=ACCENT_TEAL)
    add_rect(sl, Inches(3.5), Inches(3.65), Inches(3.5), Pt(2), ACCENT_AMBER)
    add_textbox(sl, "Train Time Delay Prediction  ·  Random Forest  ·  127,610 Records  ·  R²=0.834",
                Inches(3.5), Inches(3.9), Inches(9.0), Inches(0.5),
                font_size=12, color=TEXT_GRAY)

    # Quick recap
    recap = [
        ("Data",       "4 Indian trains · 127,610 rows · HuggingFace"),
        ("Algorithm",  "Random Forest · 100 Trees · max_depth=20"),
        ("Accuracy",   "R²=0.834  ·  MAE=6.26 min"),
        ("Deployment", "FastAPI + Streamlit + HTML Frontend"),
    ]
    for i, (k, v) in enumerate(recap):
        y2 = Inches(4.6) + i * Inches(0.46)
        add_textbox(sl, k + ":", Inches(3.5), y2, Inches(1.5), Inches(0.4),
                    font_size=11, bold=True, color=ACCENT_BLUE)
        add_textbox(sl, v, Inches(5.1), y2, Inches(7.6), Inches(0.4),
                    font_size=11, color=TEXT_LIGHT)
    return sl


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    prs = new_prs()
    print("Building slides...")
    slide_01_title(prs)       ; print("  01/17  Title")
    slide_02_problem(prs)     ; print("  02/17  Problem")
    slide_03_objective(prs)   ; print("  03/17  Objective")
    slide_04_architecture(prs); print("  04/17  Architecture")
    slide_05_dataset(prs)     ; print("  05/17  Dataset")
    slide_06_preprocessing(prs);print("  06/17  Preprocessing")
    slide_07_algorithm(prs)   ; print("  07/17  Algorithm")
    slide_08_training(prs)    ; print("  08/17  Training")
    slide_09_inference(prs)   ; print("  09/17  Inference")
    slide_10_route_visual(prs); print("  10/17  Route & Distance Tracking")
    slide_11_walkthrough(prs) ; print("  11/17  Prediction Walkthrough")
    slide_11_evaluation(prs)  ; print("  12/17  Evaluation")
    slide_12_usage(prs)       ; print("  13/17  Usage")
    slide_13_limitations(prs) ; print("  14/17  Limitations")
    slide_14_improvements(prs); print("  15/17  Improvements")
    slide_15_takeaways(prs)   ; print("  16/17  Takeaways")
    slide_16_qanda(prs)       ; print("  17/17  Q&A")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    print(f"\n✅  Saved: {OUT_PATH}")
    return OUT_PATH


if __name__ == "__main__":
    main()
