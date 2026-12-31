# Song Structure, Duration & Timestamp Timelines

> _"Lyria 4 generates full songs from ~45 seconds to 5 minutes using an internal structural planner. Clear section maps, transition verbs, and precision timestamps turn open-ended prompts into cohesive studio arrangements."_

---

## 1. Duration Boundaries by Model

Guide song length inside your prompt text (e.g., `"Create a 2-minute song"` or explicit `[M:SS - M:SS]` windows). There is no API `duration_seconds` parameter.

| Model                      | Supported Duration                                         | Recommended Prompting Style                          |
| :------------------------- | :--------------------------------------------------------- | :--------------------------------------------------- |
| **`lyria-4`**              | **~45 s to 5 min** (hard cap ~307 s including outpainting) | Full section progression or `[M:SS - M:SS]` timeline |
| **`lyria-3.5`**            | Up to **~3 min**                                           | Section progression or `[M:SS - M:SS]` timeline      |
| **`lyria-3-clip-preview`** | **30 s** fixed clip                                        | Condensed 3-part hook timeline (`0:00` to `0:30`)    |

---

## 2. Four Official Ways to Direct Structure & Timing

### A. Arrow Progression (Fast Macro Blueprint)

Ideal when you want Lyria 4 to control exact section lengths organically while following a strict form:

```text
Structure: [Intro] -> [Verse 1] -> [Pre-Chorus] -> [Chorus] -> [Verse 2] -> [Chorus] -> [Bridge] -> [Final Chorus] -> [Outro]
```

### B. Precision Timestamp Timeline (`[M:SS - M:SS]`)

Best for locking exact instrument entries, dynamic shifts, and total duration:

1. Start at `[0:00 - ...]` and terminate cleanly at the target track length (e.g., `... - 2:30]`).
2. Keep segments contiguous with no overlaps or gaps.
3. Describe concrete instrumentation changes, vocal intensity, and mix width inside each window.

```text
[0:00 - 0:10] Intro: Soft lo-fi beat with muffled vinyl crackle and distant rain.
[0:10 - 0:30] Verse 1: Warm Fender Rhodes piano melody enters with gentle vocals singing about a rainy morning.
[0:30 - 0:50] Chorus: Full band with upbeat drums, deep bass, and soaring synth leads. Hopeful and uplifting energy.
[0:50 - 1:00] Outro: Drums cut out, fading out with the solo Rhodes melody alone.
```

### C. Energy Dynamics & Transition Cues

Explicitly choreograph tension, silence, and dynamic contrast between sections:

- _"Start with a quiet piano intro, build into an energetic verse, pause for a moment of silence, then explode into the chorus."_
- _"Build tension through the pre-chorus, then drop to silence before an explosive chorus."_
- _"Gradual crescendo throughout the song, adding one instrument per section."_
- _"A sudden stop after the bridge, followed by an a cappella chorus."_

### D. Micro Timing Markers (Seconds & Bars)

Pinpoint individual musical events when exact hit points matter:

- _"Build to a beat drop at 12 seconds."_
- _"Vocal sample repeats every 4 bars."_
- _"The chorus kicks in at 22 seconds."_
- _"A saxophone solo enters during the bridge."_

---

## 3. Section Tag Taxonomy

Use square brackets `[...]` for both structural plans and `Lyrics:` blocks:

| Tag                                     | Energy Level        | Arrangement Role                                                         |
| :-------------------------------------- | :------------------ | :----------------------------------------------------------------------- |
| `[Intro]`                               | Low-Medium          | Establishes tempo, key, primary motif, and acoustic space.               |
| `[Verse 1]` / `[Verse 2]`               | Medium              | Introduces narrative, core pocket, and progressive layer additions.      |
| `[Pre-Chorus]`                          | Rising              | Builds harmonic tension, drum fills, or synth swells into the hook.      |
| `[Chorus]`                              | High / Peak         | Delivers central melodic hook, full rhythm section, and vocal harmonies. |
| `[Post-Chorus]`                         | Sustained Peak      | Instrumental riff, dance hook, or vocal chop extension.                  |
| `[Bridge]`                              | Contrast            | Shifts chord progression, drops percussion, or pivots emotionally.       |
| `[Guitar Solo]` / `[Sax Solo]`          | Expressive Peak     | Featured instrumental solo over rhythm accompaniment.                    |
| `[Build-up]` / `[Drop]` / `[Breakdown]` | Electronic Contrast | Tension risers, low-end drop, and stripped atmospheric resets.           |
| `[Final Chorus]` / `[Climax Chorus]`    | Maximum Peak        | Widest stereo spread, octave harmonies, or key lift.                     |
| `[Outro]` / `[Fade Out]`                | Declining           | Strips back layers cleanly to resolve the harmonic theme.                |

---

## 4. Production Arrangement Blueprints

### Blueprint A: Full-Length Synthpop / Indie Pop (`lyria-4`, 3:00)

```text
[0:00 - 0:15] Intro: Shimmering analog synth arpeggio in A minor with subtle tape hiss.
[0:15 - 0:45] Verse 1: Driving bassline and punchy 80s drums enter under close-mic female alto vocals.
[0:45 - 1:00] Pre-Chorus: Tom fill and swelling synth pads build tension, pausing for a half-beat of silence.
[1:00 - 1:30] Chorus: Wide anthemic synth brass, doubled vocal harmonies, and crisp snare transients.
[1:30 - 1:55] Verse 2: Core groove returns with added muted electric guitar counter-melody and 16th hi-hats.
[1:55 - 2:10] Pre-Chorus: Rising white-noise sweep and layered backing harmonies.
[2:10 - 2:30] Bridge: Drums drop to half-time; intimate Rhodes chords and reverb-soaked lead vocal.
[2:30 - 2:50] Final Chorus: Maximum energy explosion with soaring saxophone counter-lines and stacked harmonies.
[2:50 - 3:00] Outro: Rhythm drops out, leaving the opening synth arpeggio decaying cleanly to silence.
```

### Blueprint B: Electronic / Dance Festival Track (`lyria-4`, 2:30)

```text
[0:00 - 0:20] Intro: Filtered kick drum, atmospheric synth plucks, and echoing vocal chop every 4 bars.
[0:20 - 0:45] Build-up: Accelerating snare roll from 8th to 32nd notes with rising pitch tension.
[0:45 - 1:15] Drop: Massive distorted 303 acid bass, punchy four-on-the-floor kick, and sharp lead synth.
[1:15 - 1:40] Breakdown: Beat drops out completely; warm emotional piano chords and whispered vocal hook.
[1:40 - 2:00] Second Build-up: Aggressive percussion rush with filtered brass stabs.
[2:00 - 2:20] Second Drop: Maximum stereo width, layered octave synths, and driving sub-bass pocket.
[2:20 - 2:30] Outro: Clean sub-bass decay and high-pass filter fade to silence.
```

### Blueprint C: Cinematic Orchestral Suite (`lyria-4`, 4:00)

```text
[0:00 - 0:30] Intro: Solitary solo piano motif in D minor echoing in a wide scoring hall.
[0:30 - 1:15] Theme Exposition: Solo cello enters with a warm melancholic melody over quiet double bass drones.
[1:15 - 2:00] Development: Viola ensemble and woodwinds weave counterpoint as violins swell in octaves.
[2:00 - 2:45] Tension March: Deep cinematic timpani and low brass establish an urgent driving ostinato.
[2:45 - 3:30] Grand Climax: Full orchestra, roaring brass fanfares, and sweeping strings at maximum dynamic range.
[3:30 - 4:00] Resolution: Orchestra decrescendos smoothly into a final lingering solo piano chord.
```

### Blueprint D: 30-Second Social Hook (`lyria-3-clip-preview`, 0:30)

```text
[0:00 - 0:06] Intro Hook: Instant punchy drum fill and signature bright synth riff.
[0:06 - 0:24] Main Chorus: Full high-energy groove, memorable vocal hook, and wide stereo mix.
[0:24 - 0:30] Outro: Tight final drum hit and clean reverb tail.
```

---

## 5. Leveraged Song Plans for Multi-Turn Editing

Every `lyria-4` generation returns a labeled song plan and lyrics in `interaction.output_text` (or text `Part`s in `generateContent`). Inspect those exact section headers and timestamps before issuing follow-up inpainting, insertion, or lyric-revision turns so your edit instructions reference the actual rendered structure.
