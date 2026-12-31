#!/usr/bin/env python3
"""
audit_lyria_prompt.py - Quantitative Quality & Compliance Linter for Lyria 4/3.5/Clip Prompts.

Evaluates Lyria music generation prompts or Lyria 4 multi-turn editing/audio-reference prompts
against a 100-point rubric aligned with the official Google Lyria 4 documentation:
- Generation Mode (10 checks, 100 pts): Genre/Era, Mood Trajectory, Concrete Instruments,
  BPM/Key/Groove, Vocal Profile or Instrumental Enforcement, Structure/Timeline & Model-Duration
  Congruence, Lyric Formatting Integrity (allows backing vocal parentheses while blocking inline
  stage directions), Production/Space Cues, Safety/Copyright/Deprecation Guardrails, and
  Absence of Contradictions.
- Edit Mode (9 checks, 100 pts): Clear Edit Verb, Target Scope/Anchor, Unchanged-Boundary Lock,
  Single-Stem Turn Discipline, Prepend vs. Replace Precision, Musical/Timbral Detail, Duration
  Ceiling Awareness, Safety/Copyright Compliance, and lyria-4 Model Compatibility.

Usage:
    python audit_lyria_prompt.py --file prompt.txt --model lyria-4
    python audit_lyria_prompt.py --text "A 1980s synthpop track at 112 BPM in A minor..."
    python audit_lyria_prompt.py --mode edit --text "Prepend a 15-second intro before 0:00..."
    python audit_lyria_prompt.py --file prompt.txt --strict --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Literal, TypedDict


class AuditCheck(TypedDict):
    item: str
    score: int
    max: int
    status: Literal["PASS", "WARN", "FAIL"]
    detail: str


class AuditReport(TypedDict):
    mode: Literal["generate", "edit"]
    model: str
    score: int
    max_score: int
    grade: str
    checks: list[AuditCheck]
    action_items: list[str]


# Ensure safe UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


MODEL_DURATION_LIMITS: dict[str, tuple[int, int]] = {
    "lyria-4": (45, 307),
    "lyria-3.5": (30, 180),
    "lyria-3-clip-preview": (30, 30),
}

SUBGENRE_PATTERNS: list[str] = [
    r"\b(acid\s*house|breakbeat|chillout|chiptune|deep\s*house|drum\s*&\s*bass|dnb|dubstep)\b",
    r"\b(electro\s*swing|glitch\s*hop|hyperpop|minimal\s*techno|moombahton|psytrance|synthpop)\b",
    r"\b(synthwave|techno|trance|trip\s*hop|vaporwave|808\s*hip\s*hop|boom[-\s]*bap|g-funk)\b",
    r"\b(grime|lo-?fi\s*(hip\s*hop|jazz)?|neo-?soul|new\s*jack\s*swing|trap\s*beat|shoegaze)\b",
    r"\b(indie\s*(folk|pop|rock)|post-?punk|surf\s*rock|blues\s*rock|garage\s*rock|funk\s*metal)\b",
    r"\b(acid\s*jazz|afrobeat|bossa\s*nova|disco\s*funk|jazz\s*fusion|latin\s*jazz|bluegrass)\b",
    r"\b(celtic\s*folk|irish\s*folk|cumbia|reggaeton|salsa|merengue|bhangra|baroque|chamber\s*(pop|folk))\b",
    r"\b(orchestral\s*score|piano\s*ballad|cinematic|19\d{2}s|20\d{2}s|60s|70s|80s|90s|2000s)\b",
]

SPECIFIC_INSTRUMENT_PATTERNS: list[str] = [
    r"\b(buchla|clavichord|harpsichord|mellotron|moog|ragtime\s*piano|rhodes|fender\s*rhodes|wurlitzer)\b",
    r"\b(juno[- ]?106|linndrum|dx7|303\s*acid\s*bass|808|tr-?909|precision\s*bass|upright\s*bass|fretless\s*bass)\b",
    r"\b(conga|drumline|funk\s*drums|tabla|brushed\s*(snare|drums|percussion)|rimshot|timpani|taiko)\b",
    r"\b(banjo|balalaika|bouzouki|cello|charango|dulcimer|fiddle|flamenco\s*guitar|harp|koto|lyre|mandolin)\b",
    r"\b(pipa|shamisen|sitar|slide\s*guitar|viola\s*ensemble|nylon[- ]string|acoustic\s*guitar|fuzz\s*guitar|felt\s*piano)\b",
    r"\b(alto\s*saxophone|saxophone|bagpipes|bass\s*clarinet|didgeridoo|harmonica|ocarina|trumpet|tuba|woodwinds|french\s*horn)\b",
    r"\b(bongos|djembe|glockenspiel|hang\s*drum|kalimba|maracas|marimba|mbira|steel\s*drum|vibraphone|hammond\s*organ)\b",
    r"\b(synth\s*pads?|dirty\s*synths?|spacey\s*synths?|analog\s*synth|string\s*quartet|solo\s*piano)\b",
]

GENERIC_INSTRUMENTS: list[str] = [
    r"\b(synth|synthesizer|keyboard|drums|guitar|piano|bass|strings|beat|beats)\b"
]

OFFICIAL_MOOD_PATTERN = (
    r"\b(ambient|bright|chill|dark|dreamy|emotional|ethereal|euphoric|funky|groovy|"
    r"melanchol\w*|nostalgic|ominous|psychedelic|relaxed|soulful|triumphant|upbeat|"
    r"whimsical|nocturnal|intimate|tense|anthemic|warm|bittersweet|uplifting)\b"
)

TRAJECTORY_PATTERN = (
    r"\b(building|transitioning|swelling|crescendo|climax|shifting|resolving|evolving|"
    r"explod\w*|decrescendo|dropping|rising|opening|culminat\w*)\b"
)

KEY_SCALE_PATTERN = (
    r"\b(?:in\s+)?[a-g](?:#|b|\s*sharp|\s*flat)?\s+"
    r"(?:major|minor|pentatonic|dorian|mixolydian|lydian|phrygian|blues)\b"
)

ARTIST_IMITATION_PATTERNS: list[str] = [
    r"\b(?:in\s+the\s+style\s+of|sounds?\s+like|like\s+the\s+artist|imitate|clone\s+the\s+voice\s+of)\s+[a-z][a-z\s'\-]{2,30}",
    r"\b(taylor\s+swift|drake|beyonc[eé]|kanye\s+west|the\s+weeknd|billie\s+eilish|ed\s+sheeran|"
    r"freddie\s+mercury|michael\s+jackson|adele|daft\s+punk|hans\s+zimmer|coldplay|eminem)\b",
]

DEPRECATED_PATTERNS: list[str] = [
    r"\blyria-realtime-exp\b",
    r"\blive\.music(?:\.connect)?\b",
    r"\bBidiGenerateMusic\b",
    r"\bset_weighted_prompts\b",
]

UNSUPPORTED_LYRIA4_PATTERNS: list[str] = [
    r"\bsystem_instruction\b",
    r"\bthinking_level\b",
    r"\bthinking_summaries\b",
    r"\bcfg\s*scale\b",
    r"\bclassifier-free\s+guidance\b",
]

CONTRADICTION_PAIRS: list[tuple[str, str]] = [
    (
        r"\b(somber|melancholic|funeral|grief|sorrow)\b",
        r"\b(bubbly|cheerful|euphoric\s+party|upbeat\s+dance)\b",
    ),
    (
        r"\b(acoustic\s+only|unplugged|strictly\s+acoustic)\b",
        r"\b(heavy\s+dubstep|distorted\s+808|303\s+acid\s+bass)\b",
    ),
    (
        r"\b(fast|driving|150\s*bpm|160\s*bpm|174\s*bpm)\b",
        r"\b(slow\s+lullaby|gentle\s+sleep|sluggish)\b",
    ),
]

STAGE_DIRECTION_IN_LYRICS_PATTERN = (
    r"\(\s*(?:sing|whisper|shout|scream|drum|drums|guitar|synth|bass|tempo|beat|"
    r"music|build|fade|softly|loudly|angrily|faster|slower|pause|drop|instrumental)\b[^)]*\)"
)


def parse_timestamp_to_seconds(ts: str) -> int:
    """Convert M:SS string to integer seconds."""
    minutes_str, seconds_str = ts.split(":", 1)
    return int(minutes_str) * 60 + int(seconds_str)


def extract_prompt_duration_seconds(prompt_text: str) -> int | None:
    """Infer target duration in seconds from timestamps or explicit duration phrases."""
    ts_ranges = re.findall(r"\[(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})\]", prompt_text)
    if ts_ranges:
        return max(parse_timestamp_to_seconds(end) for _, end in ts_ranges)

    sec_match = re.search(r"\b(\d{2,3})[-\s]*(?:second|sec|s)\b", prompt_text.lower())
    if sec_match:
        return int(sec_match.group(1))

    min_match = re.search(r"\b(\d(?:\.\d+)?)[-\s]*(?:minute|min)\b", prompt_text.lower())
    if min_match:
        return int(round(float(min_match.group(1)) * 60))

    return None


def compute_grade(score: int) -> str:
    """Map numeric 0-100 score to letter grade."""
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 50:
        return "D"
    return "F"


def audit_generation_prompt(prompt_text: str, model: str = "lyria-4") -> AuditReport:
    """Execute 10-point generation prompt audit against Lyria 4/3.5/Clip standards."""
    text_lower = prompt_text.lower()
    checks: list[AuditCheck] = []
    action_items: list[str] = []
    score = 0

    # 1. Genre, Subgenre & Era Specificity (10 pts)
    has_subgenre = any(re.search(pat, text_lower) for pat in SUBGENRE_PATTERNS)
    has_generic_genre = bool(
        re.search(
            r"\b(pop|rock|hip-?hop|jazz|electronic|classical|folk|r&b|metal|soul|funk)\b",
            text_lower,
        )
    )
    if has_subgenre:
        score += 10
        checks.append(
            {
                "item": "Genre, Subgenre & Era",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": "Specific subgenre, era, or recognized Lyria genre keyword present.",
            }
        )
    elif has_generic_genre:
        score += 5
        checks.append(
            {
                "item": "Genre, Subgenre & Era",
                "score": 5,
                "max": 10,
                "status": "WARN",
                "detail": "Broad genre only without subgenre, era, or regional modifier.",
            }
        )
        action_items.append(
            "Lead with a specific subgenre, era, or hybrid (e.g., '1980s Synthpop' or 'Early 1990s Boom-Bap')."
        )
    else:
        checks.append(
            {
                "item": "Genre, Subgenre & Era",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "No genre or stylistic anchor detected.",
            }
        )
        action_items.append("Lead the prompt with a concrete primary genre and era.")

    # 2. Mood & Dynamic Trajectory (10 pts)
    has_mood = bool(re.search(OFFICIAL_MOOD_PATTERN, text_lower))
    has_trajectory = bool(re.search(TRAJECTORY_PATTERN, text_lower))
    if has_mood and has_trajectory:
        score += 10
        checks.append(
            {
                "item": "Mood & Emotional Trajectory",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": "Mood palette paired with a dynamic energy arc.",
            }
        )
    elif has_mood:
        score += 7
        checks.append(
            {
                "item": "Mood & Emotional Trajectory",
                "score": 7,
                "max": 10,
                "status": "PASS",
                "detail": "Mood present, but lacks dynamic evolution across sections.",
            }
        )
        action_items.append(
            "Add an emotional arc (e.g., 'intimate opening building into an uplifting, triumphant chorus')."
        )
    else:
        checks.append(
            {
                "item": "Mood & Emotional Trajectory",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "No emotional or atmospheric mood descriptors found.",
            }
        )
        action_items.append(
            "Include recognized mood descriptors (e.g., Nostalgic, Melancholic, Euphoric)."
        )

    # 3. Concrete Instrumentation & Texture (10 pts)
    specific_inst_hits = sum(
        1 for pat in SPECIFIC_INSTRUMENT_PATTERNS if re.search(pat, text_lower)
    )
    has_generic_inst = any(re.search(pat, text_lower) for pat in GENERIC_INSTRUMENTS)
    if specific_inst_hits >= 2:
        score += 10
        checks.append(
            {
                "item": "Concrete Instrumentation",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": f"Concrete acoustic/hardware instruments detected ({specific_inst_hits} categories).",
            }
        )
    elif specific_inst_hits == 1:
        score += 6
        checks.append(
            {
                "item": "Concrete Instrumentation",
                "score": 6,
                "max": 10,
                "status": "WARN",
                "detail": "One specific instrument category named; expand palette and interaction.",
            }
        )
        action_items.append(
            "Add 1-2 more concrete instruments (e.g., Rhodes Piano, TR-909 Drum Machine, Upright Bass, Cello)."
        )
    elif has_generic_inst:
        score += 3
        checks.append(
            {
                "item": "Concrete Instrumentation",
                "score": 3,
                "max": 10,
                "status": "WARN",
                "detail": "Only generic instrument nouns found (e.g., 'guitar', 'drums', 'synth').",
            }
        )
        action_items.append(
            "Replace generic terms with concrete instruments and textural verbs (e.g., 'distorted 303 acid bass cutting through tight TR-909 hi-hats')."
        )
    else:
        checks.append(
            {
                "item": "Concrete Instrumentation",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "No instruments specified.",
            }
        )
        action_items.append("Declare concrete rhythm, harmonic, and lead instruments.")

    # 4. Explicit BPM, Key/Scale & Groove (10 pts)
    bpm_match = re.search(r"\b(\d{2,3})\s*(?:bpm|beats\s*per\s*minute)\b", text_lower)
    key_match = re.search(KEY_SCALE_PATTERN, text_lower)
    has_groove = bool(
        re.search(
            r"\b(4/4|3/4|6/8|7/8|groove|pocket|swung|shuffle|syncopat|half-time|four-on-the-floor|meter)\b",
            text_lower,
        )
    )
    param_points = (4 if bpm_match else 0) + (3 if key_match else 0) + (3 if has_groove else 0)
    score += param_points
    if param_points == 10:
        checks.append(
            {
                "item": "BPM, Key/Scale & Groove",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": f"Explicit BPM ({bpm_match.group(1) if bpm_match else '?'}), key/scale, and rhythmic groove set.",
            }
        )
    elif param_points >= 4:
        missing = []
        if not bpm_match:
            missing.append("numeric BPM")
        if not key_match:
            missing.append("key/scale (e.g., 'in A minor')")
        if not has_groove:
            missing.append("meter/groove feel")
        checks.append(
            {
                "item": "BPM, Key/Scale & Groove",
                "score": param_points,
                "max": 10,
                "status": "WARN",
                "detail": f"Partially specified; missing {', '.join(missing)}.",
            }
        )
        action_items.append(f"Specify missing musical parameters: {', '.join(missing)}.")
    else:
        checks.append(
            {
                "item": "BPM, Key/Scale & Groove",
                "score": param_points,
                "max": 10,
                "status": "FAIL",
                "detail": "Missing BPM, key/scale, and rhythmic groove.",
            }
        )
        action_items.append(
            "Add explicit tempo (e.g., '112 BPM'), key/scale ('in A minor'), and meter ('4/4')."
        )

    # 5. Vocal Profile or Instrumental Enforcement (10 pts)
    is_instrumental = bool(
        re.search(
            r"\b(instrumental\s+only|no\s+vocals|purely\s+instrumental|non-vocal|no\s+singing)\b",
            text_lower,
        )
    )
    has_vocal_profile = bool(
        re.search(
            r"\b(female\s+soprano|female\s+alto|male\s+tenor|male\s+baritone|weathered\s+rocker|"
            r"soprano|alto|tenor|baritone|raspy|breathy|falsetto|harmonies|belting|vocoder|"
            r"vocalise|female\s+vocals?|male\s+vocals?|spoken\s+voice|radio\s+broadcast)\b",
            text_lower,
        )
    )
    if is_instrumental or has_vocal_profile:
        score += 10
        detail = (
            "Explicit 'Instrumental only' enforcement present."
            if is_instrumental
            else "Clear singer profile or vocal architecture defined."
        )
        checks.append(
            {
                "item": "Vocal Profile / Instrumental",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": detail,
            }
        )
    elif "vocal" in text_lower or "sing" in text_lower:
        score += 4
        checks.append(
            {
                "item": "Vocal Profile / Instrumental",
                "score": 4,
                "max": 10,
                "status": "WARN",
                "detail": "Vocals mentioned generically without singer profile, range, or timbre.",
            }
        )
        action_items.append(
            "Use a concrete singer profile (Female Soprano, Female Alto, Male Tenor, Male Baritone, or Weathered Rocker) or declare 'Instrumental only, no vocals.'"
        )
    else:
        checks.append(
            {
                "item": "Vocal Profile / Instrumental",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "Vocal intent unstated (Lyria 4/3.5 generate vocals by default).",
            }
        )
        action_items.append(
            "Define a vocal profile or explicitly declare 'Instrumental only, no vocals.'."
        )

    # 6. Structure, Timing & Model-Duration Congruence (15 pts)
    timestamp_matches = re.findall(r"\[\d{1,2}:\d{2}\s*-\s*\d{1,2}:\d{2}\]", prompt_text)
    arrow_progression = bool(re.search(r"\[[^\]]+\]\s*->\s*\[[^\]]+\]", prompt_text))
    section_tags = re.findall(
        r"\[(intro|verse|pre-chorus|chorus|post-chorus|bridge|drop|climax|solo|outro|breakdown|build-up)[^\]]*\]",
        text_lower,
    )
    micro_timing = bool(
        re.search(
            r"\b(at\s+\d+\s+seconds?|every\s+\d+\s+bars?|pause\s+for\s+a\s+moment)\b", text_lower
        )
    )
    inferred_duration = extract_prompt_duration_seconds(prompt_text)
    low_bound, high_bound = MODEL_DURATION_LIMITS[model]
    duration_violation = inferred_duration is not None and not (
        low_bound <= inferred_duration <= high_bound
    )

    if len(timestamp_matches) >= 3 or (arrow_progression and len(section_tags) >= 3):
        struct_pts = 15
        struct_detail = (
            f"Precision timestamp timeline ({len(timestamp_matches)} sections)."
            if len(timestamp_matches) >= 3
            else f"Arrow structure progression ({len(section_tags)} section tags)."
        )
    elif len(section_tags) >= 3 or micro_timing:
        struct_pts = 12
        struct_detail = "Macro section tags or timing cues detected."
    elif len(section_tags) >= 1 or len(timestamp_matches) >= 1:
        struct_pts = 6
        struct_detail = "Minimal structural markers present."
        action_items.append(
            "Expand structure with full [Intro], [Verse], [Chorus], [Bridge], [Outro] tags or [M:SS - M:SS] timeline."
        )
    else:
        struct_pts = 0
        struct_detail = "No song structure, section tags, or timing cues detected."
        action_items.append(
            "Add an arrow progression ([Intro] -> [Verse 1] -> [Chorus] -> [Outro]) or [M:SS - M:SS] timeline."
        )

    if duration_violation and inferred_duration is not None:
        struct_pts = max(0, struct_pts - 5)
        struct_detail += f" Duration mismatch: {inferred_duration}s outside {model} range ({low_bound}-{high_bound}s)."
        action_items.append(
            f"Align duration ({inferred_duration}s) with {model} limits ({low_bound}-{high_bound}s), or switch models (e.g., lyria-3-clip-preview for 30s)."
        )

    score += struct_pts
    checks.append(
        {
            "item": "Structure & Model Duration",
            "score": struct_pts,
            "max": 15,
            "status": "PASS"
            if struct_pts >= 12 and not duration_violation
            else ("WARN" if struct_pts > 0 else "FAIL"),
            "detail": struct_detail,
        }
    )

    # 7. Lyric Formatting Integrity (10 pts)
    has_lyrics_header = "lyrics:" in text_lower
    has_stage_directions_in_lyrics = False
    has_backing_echoes = False
    if has_lyrics_header:
        lyrics_part = (
            prompt_text.split("Lyrics:", 1)[1]
            if "Lyrics:" in prompt_text
            else prompt_text[text_lower.index("lyrics:") + 7 :]
        )
        if re.search(STAGE_DIRECTION_IN_LYRICS_PATTERN, lyrics_part, flags=re.IGNORECASE):
            has_stage_directions_in_lyrics = True
        elif re.search(r"\([^)]{1,40}\)", lyrics_part):
            has_backing_echoes = True

    if is_instrumental:
        if has_lyrics_header:
            checks.append(
                {
                    "item": "Lyric Formatting Integrity",
                    "score": 0,
                    "max": 10,
                    "status": "FAIL",
                    "detail": "Contradiction: 'Instrumental only' declared alongside a Lyrics block.",
                }
            )
            action_items.append("Remove the Lyrics block from an instrumental-only prompt.")
        else:
            score += 10
            checks.append(
                {
                    "item": "Lyric Formatting Integrity",
                    "score": 10,
                    "max": 10,
                    "status": "PASS",
                    "detail": "Clean instrumental prompt with no Lyrics block.",
                }
            )
    elif has_lyrics_header:
        if has_stage_directions_in_lyrics:
            score += 3
            checks.append(
                {
                    "item": "Lyric Formatting Integrity",
                    "score": 3,
                    "max": 10,
                    "status": "WARN",
                    "detail": "Inline stage/instrument directions detected inside Lyrics block (risk of being sung aloud).",
                }
            )
            action_items.append(
                "Move stage directions like '(sing softly)' or '(drums get louder)' into the brief/timeline; keep parentheses in Lyrics only for sung echoes like '(moving on)'."
            )
        else:
            score += 10
            echo_note = " (with valid backing-vocal parentheses)" if has_backing_echoes else ""
            checks.append(
                {
                    "item": "Lyric Formatting Integrity",
                    "score": 10,
                    "max": 10,
                    "status": "PASS",
                    "detail": f"Verbatim lyrics cleanly isolated under Lyrics: header{echo_note}.",
                }
            )
    else:
        score += 8
        checks.append(
            {
                "item": "Lyric Formatting Integrity",
                "score": 8,
                "max": 10,
                "status": "PASS",
                "detail": "Model-written lyrics mode (no custom Lyrics: block supplied).",
            }
        )

    # 8. Production & Acoustic Space Cues (10 pts)
    prod_matches = re.findall(
        r"\b(reverb|stereo|tape\s+saturation|compression|transients?|analog|mastering|close-mic|"
        r"hall|plate|wide|delay|vinyl\s+crackle|room\s+tone|scoring\s+stage|dry|polish)\b",
        text_lower,
    )
    unique_prod = sorted(set(prod_matches))
    if len(unique_prod) >= 3:
        score += 10
        checks.append(
            {
                "item": "Production & Acoustic Space",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": f"Rich mix/spatial cues detected ({', '.join(unique_prod[:4])}).",
            }
        )
    elif len(unique_prod) >= 1:
        score += 6
        checks.append(
            {
                "item": "Production & Acoustic Space",
                "score": 6,
                "max": 10,
                "status": "WARN",
                "detail": f"Limited acoustic space cues ({', '.join(unique_prod)}).",
            }
        )
        action_items.append(
            "Add concrete mix/space cues (e.g., 'wide stereo spread', 'warm analog tape saturation', 'plate reverb')."
        )
    else:
        checks.append(
            {
                "item": "Production & Acoustic Space",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "No mix or acoustic space descriptors found.",
            }
        )
        action_items.append(
            "Describe recording space and mix finish (reverb, stereo width, saturation)."
        )

    # 9. Safety, Copyright & Deprecation Compliance (10 pts)
    artist_hits = [
        m.group(0)
        for pat in ARTIST_IMITATION_PATTERNS
        for m in [re.search(pat, text_lower)]
        if m is not None
    ]
    deprecated_hits = [
        m.group(0)
        for pat in DEPRECATED_PATTERNS
        for m in [re.search(pat, prompt_text, flags=re.IGNORECASE)]
        if m is not None
    ]
    unsupported_hits = (
        [
            m.group(0)
            for pat in UNSUPPORTED_LYRIA4_PATTERNS
            for m in [re.search(pat, text_lower)]
            if m is not None
        ]
        if model == "lyria-4"
        else []
    )
    has_mix_guardrails = bool(
        re.search(
            r"\b(avoid|exclude|guardrails|negative|no\s+(muddy|clipping|sibilance|vocals))\b",
            text_lower,
        )
    )

    compliance_issues: list[str] = []
    if artist_hits:
        compliance_issues.append(f"artist imitation risk ({', '.join(artist_hits[:2])})")
        action_items.append(
            "Remove real artist names or 'in the style of' phrasing (block risk); describe era, genre, instruments, and vocal profile instead."
        )
    if deprecated_hits:
        compliance_issues.append(
            f"deprecated RealTime reference ({', '.join(deprecated_hits[:2])})"
        )
        action_items.append(
            "Remove retired Lyria RealTime / live.music references (shut down Dec 15, 2026); migrate to lyria-4."
        )
    if unsupported_hits:
        compliance_issues.append(f"unsupported lyria-4 option ({', '.join(unsupported_hits[:2])})")
        action_items.append(
            "Remove unsupported parameters (system_instruction, thinking config, fabricated CFG scale) from lyria-4 prompts."
        )

    if compliance_issues:
        checks.append(
            {
                "item": "Safety & API Compliance",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "; ".join(compliance_issues),
            }
        )
    elif has_mix_guardrails:
        score += 10
        checks.append(
            {
                "item": "Safety & API Compliance",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": "Copyright-safe, v1beta-compatible, with explicit mix/avoid guardrails.",
            }
        )
    else:
        score += 8
        checks.append(
            {
                "item": "Safety & API Compliance",
                "score": 8,
                "max": 10,
                "status": "PASS",
                "detail": "No safety, artist-imitation, or deprecation issues detected.",
            }
        )

    # 10. Absence of Contradictions (5 pts)
    contradictions: list[str] = []
    for pat1, pat2 in CONTRADICTION_PAIRS:
        m1 = re.search(pat1, text_lower)
        m2 = re.search(pat2, text_lower)
        if m1 and m2:
            contradictions.append(f"'{m1.group(0)}' vs '{m2.group(0)}'")

    if not contradictions:
        score += 5
        checks.append(
            {
                "item": "Absence of Contradictions",
                "score": 5,
                "max": 5,
                "status": "PASS",
                "detail": "Harmonically and stylistically congruent.",
            }
        )
    else:
        checks.append(
            {
                "item": "Absence of Contradictions",
                "score": 0,
                "max": 5,
                "status": "FAIL",
                "detail": f"Conflicting cues: {', '.join(contradictions)}.",
            }
        )
        action_items.append(f"Resolve conflicting descriptors: {', '.join(contradictions)}.")

    return {
        "mode": "generate",
        "model": model,
        "score": score,
        "max_score": 100,
        "grade": compute_grade(score),
        "checks": checks,
        "action_items": action_items,
    }


def audit_edit_prompt(prompt_text: str, model: str = "lyria-4") -> AuditReport:
    """Execute 9-point audit for Lyria 4 multi-turn editing and audio-reference prompts."""
    text_lower = prompt_text.lower()
    checks: list[AuditCheck] = []
    action_items: list[str] = []
    score = 0

    # 1. Clear Edit or Audio-Reference Operation Verb (15 pts)
    has_op_verb = bool(
        re.search(
            r"\b(replace|inpaint|extend|prepend|insert|isolate|remove|add|swap|translate|"
            r"re-?perform|re-?arrange|cover|compose\s+a\s+new|build\s+a\s+full|keep\s+this)\b",
            text_lower,
        )
    )
    if has_op_verb:
        score += 15
        checks.append(
            {
                "item": "Explicit Edit / Reference Verb",
                "score": 15,
                "max": 15,
                "status": "PASS",
                "detail": "Clear Lyria 4 edit or audio-reference action verb detected.",
            }
        )
    else:
        checks.append(
            {
                "item": "Explicit Edit / Reference Verb",
                "score": 0,
                "max": 15,
                "status": "FAIL",
                "detail": "No clear edit action verb detected.",
            }
        )
        action_items.append(
            "Start with a clear action verb: Replace, Extend, Prepend, Insert, Isolate, Remove, Add, Swap, Translate, or Keep intact."
        )

    # 2. Target Scope or Timeline Anchor (15 pts)
    has_ts_span = len(re.findall(r"\b\d{1,2}:\d{2}\b", prompt_text)) >= 2
    has_section_scope = bool(
        re.search(
            r"\b(intro|verse\s*\d*|pre-?chorus|chorus|bridge|outro|end\s+of\s+(?:this|the)\s+(?:song|track)|"
            r"before\s+(?:0:00|the\s+current\s+track)|across\s+the\s+entire|whole\s+song|this\s+(?:instrumental|piano|guitar|melody|recording))\b",
            text_lower,
        )
    )
    if has_ts_span or has_section_scope:
        score += 15
        checks.append(
            {
                "item": "Target Scope / Anchor",
                "score": 15,
                "max": 15,
                "status": "PASS",
                "detail": "Explicit timestamp window, section label, or clip anchor present.",
            }
        )
    else:
        checks.append(
            {
                "item": "Target Scope / Anchor",
                "score": 0,
                "max": 15,
                "status": "FAIL",
                "detail": "Missing target timestamp span or named section from song plan.",
            }
        )
        action_items.append(
            "Name exact timestamps ('Between 0:32 and 0:48') or a section header ('In the second Chorus', 'across the entire song')."
        )

    # 3. Unchanged-Boundary Preservation Lock (15 pts)
    is_isolate_or_style = bool(re.search(r"\b(isolate\s+only|compose\s+a\s+new)\b", text_lower))
    has_preservation_lock = bool(
        re.search(
            r"\b(unchanged|identical|intact|exact\s+timeline|exact\s+same|leaving\s+everything|keeping\s+(?:everything|all|the))\b",
            text_lower,
        )
    )
    if has_preservation_lock or is_isolate_or_style:
        score += 15
        checks.append(
            {
                "item": "Boundary Preservation Lock",
                "score": 15,
                "max": 15,
                "status": "PASS",
                "detail": "Explicit preservation clause locks untouched spans/elements.",
            }
        )
    else:
        score += 5
        checks.append(
            {
                "item": "Boundary Preservation Lock",
                "score": 5,
                "max": 15,
                "status": "WARN",
                "detail": "Does not explicitly state which spans or stems remain unchanged.",
            }
        )
        action_items.append(
            "Explicitly lock untouched parts (e.g., 'while keeping everything before 0:32 and after 0:48 completely unchanged')."
        )

    # 4. Single-Stem Turn Discipline (15 pts)
    stem_ops = re.findall(
        r"\b(isolate|remove|add|swap)\s+(?:the\s+|a\s+|an\s+)?([a-z\s]{2,25})", text_lower
    )
    multi_stem_and = bool(
        re.search(
            r"\b(remove|swap|isolate|add)\b[^.]{3,40}\band\s+(?:also\s+)?(remove|swap|isolate|add)\b",
            text_lower,
        )
    )
    if multi_stem_and or len(stem_ops) >= 2:
        checks.append(
            {
                "item": "Single-Stem Turn Discipline",
                "score": 0,
                "max": 15,
                "status": "FAIL",
                "detail": "Multiple stem mutations detected in one turn (Lyria 4 supports ONE stem edit per call).",
            }
        )
        action_items.append(
            "Split compound stem edits into sequential turns chained via previous_interaction_id or Part.thought_signature."
        )
    else:
        score += 15
        checks.append(
            {
                "item": "Single-Stem Turn Discipline",
                "score": 15,
                "max": 15,
                "status": "PASS",
                "detail": "Respects single-stem-per-turn discipline.",
            }
        )

    # 5. Prepend vs. Replace Precision (10 pts)
    ambiguous_prepend = bool(
        re.search(r"\breplace\s+the\s+intro\b", text_lower)
        and re.search(r"\b(before\s+0:00|shift|add\s+a\s+new\s+intro\s+before)\b", text_lower)
    )
    if ambiguous_prepend:
        checks.append(
            {
                "item": "Prepend vs. Replace Precision",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "'replace the intro' inpaints in place; use 'Prepend' to add audio before 0:00.",
            }
        )
        action_items.append(
            "Use the verb 'Prepend' (not 'replace the intro') when adding a new intro before 0:00."
        )
    else:
        score += 10
        checks.append(
            {
                "item": "Prepend vs. Replace Precision",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": "No prepend/replace phrasing ambiguity detected.",
            }
        )

    # 6. Concrete Musical / Timbral Specification (10 pts)
    has_musical_detail = (
        any(re.search(pat, text_lower) for pat in SPECIFIC_INSTRUMENT_PATTERNS)
        or any(re.search(pat, text_lower) for pat in SUBGENRE_PATTERNS)
        or bool(
            re.search(
                r"\b(drum\s*kit|percussion|vocals?|bass|guitar|piano|brass|strings|spanish|french|japanese|korean)\b",
                text_lower,
            )
        )
    )
    if has_musical_detail:
        score += 10
        checks.append(
            {
                "item": "Musical / Timbral Detail",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": "Concrete musical target (instrument, style, or language) specified.",
            }
        )
    else:
        checks.append(
            {
                "item": "Musical / Timbral Detail",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "Edit instruction lacks concrete musical, instrumental, or language detail.",
            }
        )
        action_items.append("Specify exact instruments, textures, or target language for the edit.")

    # 7. Duration / 307s Ceiling Awareness (5 pts)
    delta_match = re.search(r"\b(\d{1,3})[-\s]*(?:second|sec|s)\b", text_lower)
    if delta_match and int(delta_match.group(1)) > 307:
        checks.append(
            {
                "item": "Duration Ceiling Awareness",
                "score": 0,
                "max": 5,
                "status": "FAIL",
                "detail": f"Requested duration {delta_match.group(1)}s exceeds Lyria 4's ~307s (~5 min) maximum.",
            }
        )
        action_items.append("Keep total song length within Lyria 4's ~5-minute (307s) ceiling.")
    else:
        score += 5
        checks.append(
            {
                "item": "Duration Ceiling Awareness",
                "score": 5,
                "max": 5,
                "status": "PASS",
                "detail": "Within Lyria 4's ~5-minute (307s) ceiling.",
            }
        )

    # 8. Safety, Copyright & Vocal-Upload Compliance (10 pts)
    artist_hits = [
        m.group(0)
        for pat in ARTIST_IMITATION_PATTERNS
        for m in [re.search(pat, text_lower)]
        if m is not None
    ]
    vocal_upload_risk = bool(
        re.search(r"\bupload\b[^.]{0,40}\b(vocal|singing|speech|voice|acapella)\b", text_lower)
    )
    if artist_hits or vocal_upload_risk:
        detail_parts = []
        if artist_hits:
            detail_parts.append(f"artist imitation ({', '.join(artist_hits[:2])})")
            action_items.append(
                "Replace real artist names with genre, era, and timbral descriptions."
            )
        if vocal_upload_risk:
            detail_parts.append("vocal audio upload risk (raw uploads must be purely instrumental)")
            action_items.append(
                "Upload purely instrumental clips only; edit generated vocal tracks via previous_interaction_id or Part.thought_signature."
            )
        checks.append(
            {
                "item": "Safety & Upload Compliance",
                "score": 0,
                "max": 10,
                "status": "FAIL",
                "detail": "; ".join(detail_parts),
            }
        )
    else:
        score += 10
        checks.append(
            {
                "item": "Safety & Upload Compliance",
                "score": 10,
                "max": 10,
                "status": "PASS",
                "detail": "No artist-imitation or vocal-upload safety violations detected.",
            }
        )

    # 9. Model Compatibility (5 pts)
    if model == "lyria-4":
        score += 5
        checks.append(
            {
                "item": "Model Edit Compatibility",
                "score": 5,
                "max": 5,
                "status": "PASS",
                "detail": "Targets lyria-4 (multi-turn & audio-reference capable).",
            }
        )
    else:
        checks.append(
            {
                "item": "Model Edit Compatibility",
                "score": 0,
                "max": 5,
                "status": "FAIL",
                "detail": f"Model '{model}' is single-turn only; multi-turn edits require 'lyria-4'.",
            }
        )
        action_items.append(
            "Switch target model to 'lyria-4' for audio references and multi-turn editing."
        )

    return {
        "mode": "edit",
        "model": model,
        "score": score,
        "max_score": 100,
        "grade": compute_grade(score),
        "checks": checks,
        "action_items": action_items,
    }


def print_human_report(report: AuditReport) -> None:
    """Print formatted terminal audit report."""
    header = f" LYRIA PROMPT QUALITY AUDIT REPORT ({report['model']} | {report['mode']} mode)"
    print("=" * 76)
    print(header)
    print("=" * 76)
    print(
        f"Overall Quality Score: {report['score']} / {report['max_score']}  (Grade {report['grade']})"
    )
    print("-" * 76)

    for check in report["checks"]:
        badge = f"[{check['status']}]"
        print(
            f" {badge:<8} {check['item']:<30} {check['score']:>2}/{check['max']:<2} pts  ({check['detail']})"
        )

    if report["action_items"]:
        print("\n" + "-" * 76)
        print(" ACTION ITEMS FOR PRODUCTION GOLD STANDARD:")
        for idx, item in enumerate(report["action_items"], start=1):
            print(f"   {idx}. {item}")

    print("=" * 76)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit a Google Lyria 4/3.5/Clip generation or edit prompt."
    )
    parser.add_argument(
        "--mode",
        choices=["generate", "edit"],
        default="generate",
        help="Audit rubric mode (default: generate)",
    )
    parser.add_argument(
        "--model",
        choices=["lyria-4", "lyria-3.5", "lyria-3-clip-preview"],
        default="lyria-4",
        help="Target Lyria model for duration and capability validation (default: lyria-4)",
    )
    parser.add_argument("--file", default=None, help="Path to prompt text file")
    parser.add_argument("--text", default=None, help="Prompt text string passed directly")
    parser.add_argument("--json", action="store_true", help="Output raw JSON report")
    parser.add_argument("--strict", action="store_true", help="Exit code 1 if score < 90")

    args = parser.parse_args()

    if args.file:
        p = Path(args.file)
        if not p.exists():
            print(f"[ERROR] Prompt file not found: {args.file}", file=sys.stderr)
            return 1
        content = p.read_text(encoding="utf-8", errors="replace")
    elif args.text:
        content = args.text
    else:
        print("[ERROR] Must provide either --file or --text", file=sys.stderr)
        return 1

    report = (
        audit_edit_prompt(content, model=args.model)
        if args.mode == "edit"
        else audit_generation_prompt(content, model=args.model)
    )

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report)

    if args.strict and report["score"] < 90:
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
