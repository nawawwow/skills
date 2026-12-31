---
name: lyria-prompt-craft
description: Architect high-fidelity music prompts, song structures, timestamped timelines, verbatim lyrics, instrumental audio-reference briefs, and multi-turn editing workflows (inpainting, outpainting, single-stem edits, covers) for Google's Lyria 4 (lyria-4), Lyria 3.5 (lyria-3.5), and Lyria 3 Clip (lyria-3-clip-preview) models via the Gemini Interactions API and generateContent (v1beta). Use when crafting or auditing AI music prompts, configuring 48 kHz MP3/WAV music payloads, chaining multi-turn song edits, or migrating away from deprecated Lyria RealTime.
---

# Lyria 4 Prompt Craft

This skill provides an authoritative, production-grade prompt engineering and studio co-production framework for **Google's Lyria music generation family**, led by **Lyria 4 (`lyria-4`)** alongside **`lyria-3.5`** and **`lyria-3-clip-preview`**. Lyria 4 plans musical structure internally before synthesizing **48 kHz stereo** audio (~45 seconds to 5 minutes) alongside a labeled song plan and lyrics, and supports instrumental audio references plus multi-turn iterative editing (inpainting, outpainting, single-stem edits, covers, and lyric revisions).

> **Deprecation Notice**: `Lyria RealTime` (`lyria-realtime-exp`) and the Live Music API (`BidiGenerateMusic` / `live.music.connect`) were shut down on **December 15, 2026** with no automatic rerouting. Migrate all music generation workflows to `lyria-4`, `lyria-3.5`, or `lyria-3-clip-preview`.

---

## The 6-Step Lyria 4 Prompting & Co-Production Flow

```text
+-----------------------------------------------------------------------+
|              LYRIA 4 PROMPTING & STUDIO EDITING FLOW                  |
+-----------------------------------------------------------------------+
| 1. Model, API & Format Selection  -> lyria-4 | 3.5 | clip (v1beta)    |
| 2. 6-Dimensional Music Brief      -> Genre, Mood, Instruments, BPM/Key|
| 3. Song Structure & Timing        -> Tags, arrows, or [M:SS - M:SS]   |
| 4. Lyrics, Vocals & Language      -> Verbatim Lyrics: vs instrumental |
| 5. Audio Refs & Multi-Turn Edits  -> Style/arrange, inpaint, stems    |
| 6. Mix Vocabulary & Safety Gates  -> Original lyrics, style-not-artist|
+-----------------------------------------------------------------------+
```

### Step 1: Model, API & Format Selection

Select the right model, endpoint, and audio format for the task:

- **`lyria-4` (Default / Recommended — Paid Tier, `$0.10`/request)**: 48 kHz stereo songs (~45 s to 5 min), default 192 kbps CBR MP3 (`audio/mpeg`) or opt-in uncompressed 48 kHz 16-bit PCM WAV (`audio/wav`). Supports text + one purely instrumental audio reference (WAV/MP3, 3 s to ~5 min) and multi-turn editing. **Does not accept image inputs.**
- **`lyria-3.5` (Paid Tier, `$0.08`/song)**: Full songs up to ~3 min (44.1 kHz MP3/WAV), single-turn only. Use when **image-to-music** (up to 10 images) is required.
- **`lyria-3-clip-preview`**: Fast **30-second** clips and loops (44.1 kHz MP3) from text or images, single-turn only.
- **API Version & Timeout**: Always pin **`api_version="v1beta"`** (recent Google Gen AI SDKs default to `v1` and fail with `404` on Lyria) and set a generous client timeout (e.g., `timeout=300_000` ms / 300 s).
- **API Choice**: Prefer the **Interactions API** (`client.interactions.create`) for stateful multi-turn editing (`previous_interaction_id`) and typed WAV format selection (`response_format={"type": "audio", "mime_type": "audio/wav"}`), or **`generateContent`** (`client.models.generate_content`) for stateless multi-turn passback via `Part.thought_signature`.

_Deep dive_: [lyria-model-specs-and-api.md](references/lyria-model-specs-and-api.md).

### Step 2: The 6-Dimensional Music Brief

Both concise natural-language phrases and structured briefs work well; for commercial-grade determinism, cover all six musical dimensions:

1. **Genre, Subgenre & Era**: Lead with the primary genre, hybrid fusion, era, or regional variant (e.g., _Early 1990s East Coast Boom-Bap_, _1980s Synthpop_, _Chamber Folk_, _Berlin Minimal Techno_).
2. **Mood & Emotional Trajectory**: Combine recognized mood adjectives (`Melancholic`, `Euphoric`, `Nocturnal`, `Triumphant`) with a dynamic arc across the song.
3. **Instrumentation & Acoustic Texture**: Name concrete instruments and how they interact (e.g., _distorted 303 acid bass cutting through tight TR-909 hi-hats_, _warm Rhodes piano beneath brushed acoustic drums_).
4. **Tempo, Key/Scale & Groove**: Specify exact numeric **BPM**, **Key and Scale** (e.g., `112 BPM in A minor`, `122 BPM in G major`), meter (`4/4`, `6/8`), and rhythmic pocket.
5. **Vocal Architecture (or Instrumental Enforcement)**: Lyria 4 and 3.5 generate vocals by default. Define a singer profile (**Female Soprano**, **Female Alto**, **Male Tenor**, **Male Baritone**, **Weathered Rocker**), harmonies, or non-lyrical FX — or explicitly declare **`Instrumental only, no vocals.`**
6. **Production & Acoustic Space**: Specify studio environment, stereo width, reverb character, and mix clarity (e.g., _dry close-mic isolation, warm analog tape saturation, lush hall reverb_).

_Deep dive_: [prompt-engineering-framework.md](references/prompt-engineering-framework.md).

### Step 3: Song Structure, Duration & Timing Control

Guide duration directly inside the prompt (e.g., `"Create a 2-minute song"` or timestamp bounds — there is no `duration_seconds` API parameter):

- **Arrow Progression**: `[Intro] -> [Verse 1] -> [Chorus] -> [Verse 2] -> [Chorus] -> [Bridge] -> [Outro]`
- **Timestamp Timeline (`[M:SS - M:SS]`)**: Use for precise instrumental entries and dynamic peaks:

  ```text
  [0:00 - 0:10] Intro: Soft lo-fi beat with muffled vinyl crackle and distant rain.
  [0:10 - 0:35] Verse 1: Warm Fender Rhodes chords enter with intimate female alto vocals.
  [0:35 - 1:05] Chorus: Full band swells with crisp drums, upright bass, and layered vocal harmonies.
  [1:05 - 1:30] Bridge: Stripped-back piano chords, brief silence, then building snare roll.
  [1:30 - 1:50] Final Chorus: Peak energy with muted trumpet counter-melody and soaring vocals.
  [1:50 - 2:00] Outro: Drums drop out, leaving solo Rhodes fading into warm room reverb.
  ```

- **Micro Timing Cues**: Direct exact transitions such as `"Build to a beat drop at 12 seconds"`, `"Vocal sample repeats every 4 bars"`, or `"The chorus kicks in at 22 seconds"`.

_Deep dive_: [song-structure-and-timestamp-timelines.md](references/song-structure-and-timestamp-timelines.md).

### Step 4: Lyrics, Vocal Direction & Multilingual Prompting

- **Custom Lyrics**: Place verbatim lyrics beneath a `Lyrics:` header using section tags (`[Intro]`, `[Verse 1]`, `[Chorus]`, `[Bridge]`).
- **Backing Vocals vs. Stage Directions**: Parentheses inside lyric lines are supported **only for sung backing vocals, echoes, or ad-libs** (e.g., `We keep moving on (moving on)`). Never place production or performance directions like `(drums get louder)` or `(whisper softly)` inline inside lyric lines — keep all musical directions in the brief or timeline.
- **Model-Written Lyrics**: Describe the story, emotional arc, or repeating dance hook (e.g., `"Feel the rhythm all night long."`).
- **Multilingual Songs**: Write the prompt in the target language (e.g., French, Spanish, Japanese, Indonesian); Lyria 4 adapts lyrics, vocal style, and pronunciation automatically.

_Deep dive_: [lyrics-and-vocal-direction.md](references/lyrics-and-vocal-direction.md).

### Step 5: Audio References & Multi-Turn Studio Editing (`lyria-4`)

Lyria 4 turns generation into iterative studio co-production. Chain turns with `previous_interaction_id` (Interactions API) or pass back the signed audio `Part` carrying `Part.thought_signature` (`generateContent`):

1. **Instrumental Audio References** (WAV/MP3, 3 s min, up to ~5 min / 307 s, 1 clip per call, **strictly vocal-free**):
   - _Style Conditioning (~30 s window, unlocked timeline)_: `"Using the warm analog texture and 92 BPM pocket of this instrumental reference, compose a new 2-minute neo-soul track..."`
   - _Direct Arrangement (timeline-locked)_: `"Keep this piano progression intact on its exact timeline and build a full indie-pop band around it..."`
2. **Localized Inpainting**: Target exact timestamps (`Between 0:32 and 0:48, replace...`) or named sections from `interaction.output_text` (`In the second Chorus...`), and explicitly state what remains unchanged.
3. **Outpainting (Extend, Prepend, Insert)** (up to ~5 min / 307 s total):
   - Use **`Extend`** to append after the ending, **`Prepend`** to add an intro before `0:00` (never say `"replace the intro"`, which inpaints in place), and **`Insert`** to add a section between existing parts.
4. **Single-Stem Edits & Covers**: Request **one stem operation per turn** — **Isolate**, **Remove**, **Add**, or **Swap** — and chain turns for multi-stem workflows.

_Deep dive_: [audio-references-and-multi-turn-editing.md](references/audio-references-and-multi-turn-editing.md).

### Step 6: Mix Clarity, Safety & Provenance Guardrails

- **Style, Not Artist**: Never request imitation of a specific artist, voice, or copyrighted song; describe era, genre, instruments, BPM, key, and vocal timbre instead.
- **Original Lyrics Only**: Avoid copyrighted or lightly reworded lyrics (prevents `"recitation"` / `"prohibited_content"` blocks).
- **Vocal-Free Uploads Only**: Raw uploaded audio must contain zero singing, speech, or humming; edit generated vocal tracks via `previous_interaction_id` or `Part.thought_signature`.
- **SynthID & C2PA Provenance**: Every Lyria 4 MP3/WAV automatically embeds SynthID watermarking and C2PA metadata — preserve provenance metadata on distribution.

_Deep dive_: [sound-design-and-safety-guardrails.md](references/sound-design-and-safety-guardrails.md).

---

## Core Invariants for Lyria 4 Prompts

1. **Pin `v1beta` & 300 s Timeout**: Every SDK or REST payload must target API version `v1beta` and a >= 300 s timeout for full-length songs.
2. **No Unsupported API Parameters**: Never pass `system_instruction`, thinking config (`thinking_level` / `thinking_summaries`), CFG scale, or image inputs to `lyria-4` (returns `400 INVALID_ARGUMENT` or fails). Route image-to-music to `lyria-3.5`.
3. **Model-Duration Congruence**: Target `45–300 s` (max ~307 s) for `lyria-4`, up to `180 s` for `lyria-3.5`, and `30 s` for `lyria-3-clip-preview`.
4. **Strict Separation of Stage Directions and Lyrics**: Keep musical/mix instructions in the brief or timeline; allow parentheses inside `Lyrics:` only for sung echoes/ad-libs like `(moving on)`.
5. **Explicit Instrumental Declaration**: Always include `"Instrumental only, no vocals."` when vocals are unwanted, since Lyria 4 and 3.5 generate vocals by default.
6. **One Stem Edit per Turn**: Never combine multiple stem removals/swaps/additions in a single `lyria-4` edit call; chain turns via `previous_interaction_id` or `Part.thought_signature`.
7. **Prepend vs. Replace Precision**: Use `"Prepend"` to add audio before `0:00`; `"replace the intro"` edits in place.
8. **Zero Artist Imitation & Zero Vocal Uploads**: Describe sonic traits rather than real artists, and upload purely instrumental references only.

---

## Zero-Dependency Python Automation Tools

Standalone Python 3.10+ CLI tools in `scripts/`:

1. **[`craft_lyria_prompt.py`](scripts/craft_lyria_prompt.py)**:
   - Synthesizes Lyria 4/3.5/Clip generation briefs, instrumental audio-reference prompts, multi-turn editing prompts (inpaint, extend, prepend, insert, single-stem, cover, lyric translation), and valid `v1beta` **Interactions API** or **`generateContent`** JSON payloads.

   ```bash
   # Full-length Lyria 4 generation brief + Interactions API JSON payload (48 kHz WAV)
   python scripts/craft_lyria_prompt.py --genre "1980s Synthpop" --key "A minor" --bpm 112 --duration 120 --format wav --json-api

   # Multi-turn localized inpainting prompt chained to a previous interaction
   python scripts/craft_lyria_prompt.py --mode inpaint --span "0:40-0:55" --edit-instruction "replace the synth lead with a soaring electric guitar solo" --previous-interaction-id "int_123" --json-api

   # Single-stem swap prompt
   python scripts/craft_lyria_prompt.py --mode stem-swap --stem "synth bass" --replacement "warm fingerpicked Motown electric bass"
   ```

2. **[`audit_lyria_prompt.py`](scripts/audit_lyria_prompt.py)**:
   - Evaluates any Lyria generation or editing prompt against a **10-Point Quality & Compliance Rubric (0–100 score)**, catching missing BPM/key, generic instruments, duration/model mismatches, inline stage directions, artist-imitation copyright risks, deprecated `lyria-realtime-exp` usage, and multi-stem single-turn violations.

   ```bash
   python scripts/audit_lyria_prompt.py --file prompt.txt --model lyria-4
   python scripts/audit_lyria_prompt.py --mode edit --text "Prepend a 15-second atmospheric intro before 0:00..."
   ```
