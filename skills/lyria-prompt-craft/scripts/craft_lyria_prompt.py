#!/usr/bin/env python3
"""
craft_lyria_prompt.py - Synthesize Lyria 4/3.5/Clip prompts and v1beta Gemini API payloads.

Generates structured 6-Dimensional Music Briefs, timestamped timelines, instrumental
audio-reference prompts, and Lyria 4 multi-turn editing prompts (inpainting, outpainting,
single-stem edits, covers, lyric translation) along with valid v1beta Interactions API
or generateContent JSON payloads.

Usage:
    python craft_lyria_prompt.py --genre "1980s Synthpop" --key "A minor" --bpm 112 --duration 120
    python craft_lyria_prompt.py --genre "Indie Folk" --structure folk --format wav --json-api
    python craft_lyria_prompt.py --mode inpaint --span "0:40-0:55" --edit-instruction "replace the synth lead with a soaring electric guitar solo" --previous-interaction-id "int_abc" --json-api
    python craft_lyria_prompt.py --mode prepend --delta-seconds 15 --edit-instruction "distant rain and solo Rhodes piano chords"
    python craft_lyria_prompt.py --mode stem-swap --stem "synth bass" --replacement "warm fingerpicked Motown electric bass"
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Literal, TypedDict

# Ensure safe UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


class ClientHttpOptions(TypedDict):
    api_version: Literal["v1beta"]
    timeout_ms: int


class InteractionsTextBlock(TypedDict):
    type: Literal["text"]
    text: str


class InteractionsAudioBlock(TypedDict):
    type: Literal["audio"]
    uri: str
    mime_type: str


class InteractionsResponseFormat(TypedDict):
    type: Literal["audio"]
    mime_type: Literal["audio/wav"]


class InteractionsBody(TypedDict, total=False):
    model: str
    input: str | list[InteractionsTextBlock | InteractionsAudioBlock]
    previous_interaction_id: str
    response_format: InteractionsResponseFormat


class InteractionsPayload(TypedDict):
    api: Literal["interactions"]
    endpoint: str
    headers: dict[str, str]
    client_http_options: ClientHttpOptions
    body: InteractionsBody


class FileDataRef(TypedDict):
    mime_type: str
    file_uri: str


class InlineAudioBlob(TypedDict):
    mime_type: str
    data: str


class GenerateContentPart(TypedDict, total=False):
    text: str
    file_data: FileDataRef
    inline_data: InlineAudioBlob
    thought_signature: str


class GenerateContentItem(TypedDict):
    parts: list[GenerateContentPart]


class AudioMimeConfig(TypedDict):
    mimeType: Literal["AUDIO_WAV"]


class ResponseFormatAudioConfig(TypedDict):
    audio: AudioMimeConfig


class GenerationConfigWav(TypedDict):
    responseFormat: ResponseFormatAudioConfig


class GenerateContentBody(TypedDict, total=False):
    contents: list[GenerateContentItem]
    generationConfig: GenerationConfigWav


class GenerateContentPayload(TypedDict):
    api: Literal["generateContent"]
    endpoint: str
    headers: dict[str, str]
    client_http_options: ClientHttpOptions
    body: GenerateContentBody


ApiPayload = InteractionsPayload | GenerateContentPayload


MODEL_DURATION_BOUNDS: dict[str, tuple[int, int]] = {
    "lyria-4": (45, 307),
    "lyria-3.5": (30, 180),
    "lyria-3-clip-preview": (30, 30),
}

EDIT_MODES: set[str] = {
    "style-ref",
    "arrange-ref",
    "inpaint",
    "extend",
    "prepend",
    "insert",
    "stem-isolate",
    "stem-remove",
    "stem-add",
    "stem-swap",
    "cover",
    "translate-lyrics",
}

STRUCTURE_TEMPLATES: dict[str, list[tuple[str, float, str]]] = {
    "pop": [
        (
            "Intro",
            0.09,
            "Atmospheric instrumental opening introducing the primary motif and space.",
        ),
        (
            "Verse 1",
            0.17,
            "Lead vocal enters over the core rhythmic pocket and harmonic progression.",
        ),
        (
            "Pre-Chorus",
            0.09,
            "Harmonic tension builds with rising percussion leading into the hook.",
        ),
        ("Chorus", 0.16, "Full band entrance, wide stereo energy, and layered vocal harmonies."),
        ("Verse 2", 0.14, "Core groove returns with added counter-melodies and rhythmic accents."),
        ("Pre-Chorus", 0.08, "Dynamic swell and brief pause for tension before the bridge."),
        (
            "Bridge",
            0.12,
            "Harmonic contrast with stripped-back instruments and intimate vocal focus.",
        ),
        ("Final Chorus", 0.10, "Maximum dynamic peak with soaring harmonies and full arrangement."),
        ("Outro", 0.05, "Rhythm drops back cleanly as the opening motif decays to silence."),
    ],
    "edm": [
        ("Intro", 0.12, "Filtered kick drum, atmospheric plucks, and subtle rhythmic hook."),
        ("Build-up", 0.16, "Accelerating snare roll and rising filter tension toward the drop."),
        ("Drop", 0.22, "Punchy four-on-the-floor kick, driving bassline, and sharp lead synth."),
        ("Breakdown", 0.16, "Beat drops out into emotional chords and spacious vocal texture."),
        ("Second Build-up", 0.14, "Intense percussion rush building maximum anticipation."),
        (
            "Second Drop",
            0.15,
            "Wider stereo peak with layered octave leads and full low-end punch.",
        ),
        ("Outro", 0.05, "Clean sub-bass tail and filter fade resolving smoothly."),
    ],
    "cinematic": [
        ("Intro", 0.15, "Solitary solo instrument motif echoing in a spacious scoring hall."),
        ("Theme Exposition", 0.20, "Cello and woodwinds introduce the central emotional melody."),
        ("Development", 0.20, "Strings swell in octave counterpoint as subtle percussion enters."),
        ("Grand Climax", 0.30, "Full orchestra, roaring brass fanfares, and sweeping dynamics."),
        ("Resolution", 0.15, "Smooth decrescendo returning to a quiet, resonant solo chord."),
    ],
    "folk": [
        ("Intro", 0.10, "Warm fingerpicked acoustic guitar setting tempo and intimate room tone."),
        ("Verse 1", 0.20, "Close-mic storytelling vocal enters over warm upright bass."),
        ("Chorus", 0.20, "Layered vocal harmonies enter with brushed snare and fiddle accents."),
        ("Verse 2", 0.20, "Second stanza adds subtle cello counter-melody and acoustic strumming."),
        ("Final Chorus", 0.18, "Full warm harmonies and expressive acoustic dynamics."),
        ("Outro", 0.12, "Delicate fingerpicking slowing cleanly into a natural ring-out."),
    ],
    "clip": [
        ("Intro Hook", 0.22, "Instant punchy drum fill and signature melodic riff."),
        ("Main Peak", 0.58, "Full-energy chorus hook with driving groove and memorable phrasing."),
        ("Outro", 0.20, "Tight final hit and clean spatial reverb tail."),
    ],
}

DEFAULT_AVOID_CUES: dict[str, str] = {
    "pop": "Avoid muddy low-end, harsh vocal sibilance, distorted clipping, mono-collapsed mixes, and abrupt endings.",
    "edm": "Avoid weak kick drums, muddy sub-bass, flat transients, clashing lead melodies, and hollow drops.",
    "cinematic": "Avoid synthetic MIDI-sounding brass, 808 bass, trap hi-hats, vocal chops, and abrupt transitions.",
    "folk": "Avoid electronic synths, heavy pitch-correction artifacts, synthetic drums, distortion, and flutter echo.",
    "default": "Avoid muddy low-end, harsh sibilance, distorted clipping, out-of-tune notes, and abrupt endings.",
}


def format_timestamp(seconds: float) -> str:
    """Format total seconds into M:SS string."""
    total = max(0, int(round(seconds)))
    minutes = total // 60
    rem_seconds = total % 60
    return f"{minutes}:{rem_seconds:02d}"


def build_timeline(structure_key: str, total_duration: int) -> list[str]:
    """Calculate and format contiguous [M:SS - M:SS] timeline items."""
    template = STRUCTURE_TEMPLATES.get(structure_key, STRUCTURE_TEMPLATES["pop"])
    timeline_lines: list[str] = []
    current_time = 0.0

    for idx, (section_name, fraction, desc) in enumerate(template):
        end_time = (
            float(total_duration)
            if idx == len(template) - 1
            else current_time + (fraction * total_duration)
        )
        start_str = format_timestamp(current_time)
        end_str = format_timestamp(end_time)
        timeline_lines.append(f"[{start_str} - {end_str}] {section_name}: {desc}")
        current_time = end_time

    return timeline_lines


def clamp_duration_for_model(model: str, duration: int) -> tuple[int, str | None]:
    """Validate requested duration against official model bounds."""
    low, high = MODEL_DURATION_BOUNDS[model]
    if duration < low:
        return (
            low,
            f"Requested duration {duration}s is below {model} minimum ({low}s); adjusted to {low}s.",
        )
    if duration > high:
        return (
            high,
            f"Requested duration {duration}s exceeds {model} maximum ({high}s); adjusted to {high}s.",
        )
    return duration, None


def craft_generation_prompt(
    genre: str,
    mood: str,
    bpm: int,
    key: str,
    meter: str,
    instruments: list[str],
    vocal_style: str,
    duration: int,
    structure: str,
    production: str,
    lyrics: str | None = None,
    avoid: str | None = None,
) -> str:
    """Assemble a structured 6-Dimensional Music Brief for Lyria generation."""
    is_instrumental = "instrumental" in vocal_style.lower()
    avoid_text = avoid or DEFAULT_AVOID_CUES.get(structure, DEFAULT_AVOID_CUES["default"])
    timeline = build_timeline(structure, duration)

    sections: list[str] = []
    if is_instrumental:
        sections.append("Instrumental only, no vocals, no singing, no speech, no vocal chops.")

    sections.append(f"[Genre & Era]: {genre}")
    sections.append(f"[Mood & Dynamic Arc]: {mood}")
    sections.append(f"[Instrumentation & Texture]: {', '.join(instruments)}")
    sections.append(f"[Tempo, Key & Groove]: {bpm} BPM in {key}, {meter} time signature")
    sections.append(f"[Vocal Architecture]: {vocal_style}")
    if production:
        sections.append(f"[Production & Space]: {production}")
    sections.append(f"[Target Duration]: {format_timestamp(duration)} ({duration} seconds)")

    sections.append("\n[Arrangement Timeline]:")
    sections.extend(timeline)

    if lyrics and not is_instrumental:
        sections.append("\nLyrics:")
        sections.append(lyrics.strip())

    sections.append(f"\n[Mix Guardrails]: {avoid_text}")
    return "\n".join(sections)


def craft_edit_prompt(
    mode: str,
    genre: str,
    bpm: int,
    key: str,
    instruments: list[str],
    vocal_style: str,
    duration: int,
    span: str | None,
    section: str | None,
    between: str | None,
    delta_seconds: int,
    stem: str | None,
    replacement: str | None,
    target_language: str | None,
    edit_instruction: str | None,
) -> str:
    """Assemble a canonical Lyria 4 audio-reference or multi-turn editing prompt."""
    inst_str = ", ".join(instruments)

    if mode == "style-ref":
        desc = (
            edit_instruction
            or f"compose a new {duration}-second {genre} track at {bpm} BPM in {key} with {inst_str} and {vocal_style}"
        )
        return (
            f"Using the tempo, harmonic texture, and rhythmic pocket of this purely instrumental "
            f"audio reference, {desc}."
        )

    if mode == "arrange-ref":
        desc = (
            edit_instruction
            or f"build a full {genre} arrangement around it with {inst_str} and {vocal_style}"
        )
        return f"Keep this uploaded instrumental recording intact on its exact timeline and {desc}."

    if mode == "inpaint":
        if span and "-" in span:
            start, end = (part.strip() for part in span.split("-", 1))
            action = edit_instruction or f"replace the lead instrument with {inst_str}"
            return (
                f"Between {start} and {end}, {action} while keeping everything before {start} "
                f"and after {end} completely unchanged."
            )
        target_sec = section or "the second Chorus"
        action = edit_instruction or f"drop the drums to half-time and introduce {inst_str}"
        return (
            f"In {target_sec}, {action} while keeping the lead vocal melody, lyrics, and all "
            f"other sections completely unchanged."
        )

    if mode == "extend":
        action = (
            edit_instruction
            or "drop into a stripped-back bridge, build into one bigger final chorus, and finish with a clean fade-out"
        )
        return f"Extend the end of this song by {delta_seconds} seconds: {action}."

    if mode == "prepend":
        action = (
            edit_instruction or "atmospheric intro with subtle room texture and solo Rhodes chords"
        )
        return (
            f"Prepend a {delta_seconds}-second {action} before the current track starts at 0:00, "
            f"keeping the existing song intact immediately after it."
        )

    if mode == "insert":
        location = between or "the second Chorus and the Outro"
        action = edit_instruction or "percussive instrumental breakdown"
        return (
            f"Insert a {delta_seconds}-second {action} between {location}, keeping all existing "
            f"sections intact on the updated timeline."
        )

    if mode == "stem-isolate":
        target_stem = stem or "drum kit and percussion"
        return f"Isolate only the {target_stem}."

    if mode == "stem-remove":
        target_stem = stem or "lead guitar"
        scope = section or "across the entire song"
        return (
            f"Remove the {target_stem} {scope} while keeping all other instruments and vocals "
            f"completely unchanged."
        )

    if mode == "stem-add":
        target_stem = stem or "warm cello counter-melody"
        scope = section or "starting in Verse 2 through the final Chorus"
        return (
            f"Add a {target_stem} {scope} while keeping the existing vocals, rhythm section, "
            f"and harmonic structure intact."
        )

    if mode == "stem-swap":
        target_stem = stem or "synth bass"
        new_stem = replacement or "warm, fingerpicked electric bass"
        scope = section or "across the entire song"
        return (
            f"Swap the {target_stem} for a {new_stem} {scope} while keeping all other stems "
            f"unchanged."
        )

    if mode == "cover":
        return (
            f"Re-arrange this entire song as a {genre} cover featuring {inst_str} while keeping "
            f"the exact melody, chord structure, and lyrics intact."
        )

    if mode == "translate-lyrics":
        target_sec = section or "the Chorus"
        lang = target_language or "Spanish"
        return (
            f"Translate {target_sec} into {lang} while keeping the exact same melody, tempo, "
            f"vocal timbre, and backing arrangement."
        )

    raise ValueError(f"Unsupported edit mode: {mode}")


def build_api_payload(
    api: str,
    model: str,
    prompt_text: str,
    audio_format: str,
    mode: str,
    previous_interaction_id: str | None = None,
    audio_ref_uri: str | None = None,
    audio_ref_mime: str = "audio/wav",
) -> ApiPayload:
    """Build an accurate v1beta Interactions API or generateContent payload."""
    is_audio_ref = mode in {"style-ref", "arrange-ref"} or bool(audio_ref_uri)

    if api == "interactions":
        input_payload: str | list[InteractionsTextBlock | InteractionsAudioBlock]
        if is_audio_ref:
            input_payload = [
                {"type": "text", "text": prompt_text},
                {
                    "type": "audio",
                    "uri": audio_ref_uri or "<FILES_API_URI_OR_USE_INLINE_BASE64_DATA>",
                    "mime_type": audio_ref_mime,
                },
            ]
        else:
            input_payload = prompt_text

        body: InteractionsBody = {
            "model": model,
            "input": input_payload,
        }
        if previous_interaction_id:
            body["previous_interaction_id"] = previous_interaction_id
        elif mode in EDIT_MODES - {"style-ref", "arrange-ref"}:
            body["previous_interaction_id"] = "<PRIOR_INTERACTION_ID>"

        if audio_format == "wav":
            body["response_format"] = {
                "type": "audio",
                "mime_type": "audio/wav",
            }

        return {
            "api": "interactions",
            "endpoint": "https://generativelanguage.googleapis.com/v1beta/interactions",
            "headers": {
                "Content-Type": "application/json",
                "Api-Revision": "2026-05-20",
                "x-goog-api-key": "$GEMINI_API_KEY",
            },
            "client_http_options": {
                "api_version": "v1beta",
                "timeout_ms": 300_000,
            },
            "body": body,
        }

    # generateContent REST payload
    parts: list[GenerateContentPart] = []
    if is_audio_ref:
        parts.append(
            {
                "file_data": {
                    "mime_type": audio_ref_mime,
                    "file_uri": audio_ref_uri or "<FILES_API_URI_OR_INLINE_DATA>",
                }
            }
        )
    elif mode in EDIT_MODES - {"style-ref", "arrange-ref"}:
        parts.append(
            {
                "inline_data": {
                    "mime_type": "audio/mpeg",
                    "data": "<PRIOR_TURN_AUDIO_PART_BASE64>",
                },
                "thought_signature": "<PRIOR_TURN_PART_THOUGHT_SIGNATURE>",
            }
        )
    parts.append({"text": prompt_text})

    gc_body: GenerateContentBody = {"contents": [{"parts": parts}]}
    if audio_format == "wav":
        gc_body["generationConfig"] = {
            "responseFormat": {
                "audio": {
                    "mimeType": "AUDIO_WAV",
                }
            }
        }

    return {
        "api": "generateContent",
        "endpoint": f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "headers": {
            "Content-Type": "application/json",
            "x-goog-api-key": "$GEMINI_API_KEY",
        },
        "client_http_options": {
            "api_version": "v1beta",
            "timeout_ms": 300_000,
        },
        "body": gc_body,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Craft structured Lyria 4/3.5/Clip music prompts, editing briefs, "
            "and valid v1beta Gemini API payloads."
        )
    )
    parser.add_argument(
        "--mode",
        choices=["generate", *sorted(EDIT_MODES)],
        default="generate",
        help="Prompt workflow mode (default: generate)",
    )
    parser.add_argument(
        "--model",
        choices=["lyria-4", "lyria-3.5", "lyria-3-clip-preview"],
        default="lyria-4",
        help="Target Lyria model ID (default: lyria-4)",
    )
    parser.add_argument(
        "--api",
        choices=["interactions", "generate-content"],
        default="interactions",
        help="Target Gemini API surface for --json-api (default: interactions)",
    )
    parser.add_argument(
        "--format",
        choices=["mp3", "wav"],
        default="mp3",
        help="Desired output audio format (default: mp3; wav requests 48 kHz 16-bit PCM WAV)",
    )
    parser.add_argument(
        "--genre",
        default="1980s Synthpop",
        help="Primary genre, subgenre, era, or fusion",
    )
    parser.add_argument(
        "--mood",
        default="Nostalgic and nocturnal, building into an uplifting, euphoric chorus",
        help="Emotional palette and dynamic arc",
    )
    parser.add_argument("--bpm", type=int, default=112, help="Numeric tempo in BPM")
    parser.add_argument("--key", default="A minor", help="Musical key and scale (e.g., 'G major')")
    parser.add_argument("--meter", default="4/4", help="Time signature / meter (default: 4/4)")
    parser.add_argument(
        "--instruments",
        default="Warm Analog Synth Pads, TR-909 Drum Machine, Rhodes Piano, Precision Bass",
        help="Comma-separated list of concrete instruments",
    )
    parser.add_argument(
        "--vocal-style",
        default="Female Alto with smoky, warm chest voice in verses and layered harmonies in chorus",
        help="Singer profile/vocal style OR 'Instrumental only'",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=120,
        help="Target track duration in seconds (lyria-4: 45-307, lyria-3.5: 30-180, clip: 30)",
    )
    parser.add_argument(
        "--structure",
        choices=["pop", "edm", "cinematic", "folk", "clip"],
        default="pop",
        help="Structural timeline preset for generate mode (default: pop)",
    )
    parser.add_argument(
        "--production",
        default="Wide stereo spread, subtle analog tape saturation, punchy drum transients, lush plate reverb",
        help="Acoustic space and mix engineering cues",
    )
    parser.add_argument(
        "--lyrics-file", default=None, help="Path to text file with verbatim lyrics"
    )
    parser.add_argument("--avoid", default=None, help="Custom inline mix guardrail / avoid string")

    # Editing and audio-reference arguments
    parser.add_argument(
        "--span",
        default=None,
        help="Timestamp range for inpaint mode (e.g., '0:32-0:48')",
    )
    parser.add_argument(
        "--section",
        default=None,
        help="Named section scope (e.g., 'the second Chorus', 'Verse 2')",
    )
    parser.add_argument(
        "--between",
        default=None,
        help="Boundary pair for insert mode (e.g., 'the second Chorus and the Outro')",
    )
    parser.add_argument(
        "--delta-seconds",
        type=int,
        default=30,
        help="Duration delta in seconds for extend/prepend/insert modes (default: 30)",
    )
    parser.add_argument(
        "--stem",
        default=None,
        help="Single target stem for stem-* modes (e.g., 'lead guitar', 'drum kit')",
    )
    parser.add_argument(
        "--replacement",
        default=None,
        help="Replacement instrument for stem-swap mode",
    )
    parser.add_argument(
        "--target-language",
        default=None,
        help="Target language for translate-lyrics mode (e.g., 'Spanish')",
    )
    parser.add_argument(
        "--edit-instruction",
        default=None,
        help="Specific musical instruction for edit/reference modes",
    )
    parser.add_argument(
        "--previous-interaction-id",
        default=None,
        help="Prior lyria-4 interaction.id for Interactions API multi-turn chaining",
    )
    parser.add_argument(
        "--audio-ref-uri",
        default=None,
        help="Files API URI for purely instrumental WAV/MP3 reference",
    )
    parser.add_argument(
        "--audio-ref-mime",
        choices=["audio/wav", "audio/mpeg"],
        default="audio/wav",
        help="MIME type of instrumental audio reference (default: audio/wav)",
    )
    parser.add_argument(
        "--json-api",
        action="store_true",
        help="Output valid v1beta Gemini API JSON payload instead of raw prompt text",
    )
    parser.add_argument("--output", default=None, help="Write output to specified file path")

    args = parser.parse_args()

    # Enforce model capability boundaries
    if args.mode in EDIT_MODES and args.model != "lyria-4":
        print(
            f"[ERROR] Mode '{args.mode}' requires model 'lyria-4' "
            f"('{args.model}' is single-turn only and does not support audio references or editing).",
            file=sys.stderr,
        )
        return 1

    if args.format == "wav" and args.model == "lyria-3-clip-preview":
        print(
            "[WARN] lyria-3-clip-preview outputs 44.1 kHz MP3 only; falling back to mp3.",
            file=sys.stderr,
        )
        audio_format = "mp3"
    else:
        audio_format = args.format

    duration, duration_warn = clamp_duration_for_model(args.model, args.duration)
    if duration_warn:
        print(f"[WARN] {duration_warn}", file=sys.stderr)

    structure_choice = (
        "clip"
        if (args.model == "lyria-3-clip-preview" and args.structure == "pop")
        else args.structure
    )

    lyrics_content: str | None = None
    if args.lyrics_file:
        lp = Path(args.lyrics_file)
        if lp.exists():
            lyrics_content = lp.read_text(encoding="utf-8", errors="replace")
        else:
            print(f"[WARN] Lyrics file not found: {args.lyrics_file}", file=sys.stderr)

    inst_list = [item.strip() for item in args.instruments.split(",") if item.strip()]

    if args.mode == "generate":
        prompt_text = craft_generation_prompt(
            genre=args.genre,
            mood=args.mood,
            bpm=args.bpm,
            key=args.key,
            meter=args.meter,
            instruments=inst_list,
            vocal_style=args.vocal_style,
            duration=duration,
            structure=structure_choice,
            production=args.production,
            lyrics=lyrics_content,
            avoid=args.avoid,
        )
    else:
        prompt_text = craft_edit_prompt(
            mode=args.mode,
            genre=args.genre,
            bpm=args.bpm,
            key=args.key,
            instruments=inst_list,
            vocal_style=args.vocal_style,
            duration=duration,
            span=args.span,
            section=args.section,
            between=args.between,
            delta_seconds=args.delta_seconds,
            stem=args.stem,
            replacement=args.replacement,
            target_language=args.target_language,
            edit_instruction=args.edit_instruction,
        )

    if args.json_api:
        payload = build_api_payload(
            api=args.api,
            model=args.model,
            prompt_text=prompt_text,
            audio_format=audio_format,
            mode=args.mode,
            previous_interaction_id=args.previous_interaction_id,
            audio_ref_uri=args.audio_ref_uri,
            audio_ref_mime=args.audio_ref_mime,
        )
        output_data = json.dumps(payload, indent=2)
    else:
        output_data = prompt_text

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_data, encoding="utf-8")
        print(f"[PASS] Exported Lyria prompt output to: {out_path}")
    else:
        print(output_data)

    return 0


if __name__ == "__main__":
    sys.exit(main())
