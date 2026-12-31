# Sound Design, Mix Clarity, Safety & Provenance Guardrails

> _"Studio-grade Lyria 4 results combine concrete audio engineering language with strict safety compliance: describe sonic traits instead of real artists, supply original lyrics, keep audio uploads purely instrumental, and preserve SynthID and C2PA provenance."_

---

## 1. Professional Sound Engineering & Mix Vocabulary

Use precise studio mixing and spatial cues inside your prompt to elevate clarity, punch, and depth (avoid invented non-existent API sliders like CFG scale):

### Frequency Spectrum Cues

- **Sub-Bass (20-60 Hz)**: _"Tight, controlled 808 sub-bass with zero mud"_, _"deep warm upright bass resonance"_.
- **Low-Mids (200-500 Hz)**: _"Warm, woody acoustic guitar resonance"_, _"clean carved low-mids leaving room for lead vocals"_.
- **High-Mids (2-5 kHz)**: _"Smooth, articulate vocal presence without harsh sibilance"_, _"crisp electric guitar transient bite"_.
- **Air Band (10-20 kHz)**: _"Silky high-end sheen on brushed cymbals"_, _"intimate breath air on close-mic female vocals"_.

### Spatial & Dynamic Engineering

- **Stereo Imaging**: _"Wide stereo spread"_, _"hard-panned double-tracked rhythm guitars"_, _"mono-centered punchy kick and bass"_.
- **Acoustic Space**: _"Dry close-mic studio isolation"_, _"lush plate reverb"_, _"spacious scoring-stage hall reflections"_.
- **Dynamics & Analog Character**: _"Subtle analog tape saturation"_, _"cohesive bus compression with punchy drum transients"_, _"warm vinyl crackle texture"_.

---

## 2. Targeted Avoid / Negative Phrasing by Genre

While Lyria 4 does not expose a separate negative-prompt API field, concise inline avoid cues in your prompt steer the mix away from common artifacts:

- **Pop & Synthwave**: `Avoid muddy low-end, harsh vocal sibilance, distorted clipping, mono-collapsed mixes, and abrupt endings.`
- **Acoustic Folk & Singer-Songwriter**: `Avoid synthetic drums, electronic synths, heavy pitch-correction artifacts, harsh distortion, and flutter echo.`
- **Cinematic Orchestral**: `Avoid synthetic MIDI-sounding brass, modern 808 sub-bass, trap hi-hats, vocal chops, and abrupt transitions.`
- **Electronic / Dance (EDM)**: `Avoid weak kick drums, muddy sub-bass, flat transients, clashing lead melodies, and hollow drops.`
- **Strict Instrumental**: `Instrumental only, no vocals, no singing, no speech, no humming, and no vocal chops.`

---

## 3. Safety, Copyright & Responsible Use Rules

Lyria 4 screens prompts, uploaded audio references, and generated songs through safety and copyrighted-content filters. Follow these four rules to prevent blocked requests:

1. **Describe a Style, Never a Real Artist or Song**:
   - **Avoid (High Block Risk)**: _"Make a song in the style of Taylor Swift"_ or _"Sound like Freddie Mercury singing Bohemian Rhapsody"_.
   - **Compliant Rewrite**: _"Upbeat 2010s synth-pop anthem at 118 BPM in G major with bright acoustic guitar strumming, driving gated drums, and clear, expressive Female Soprano lead vocals."_
2. **Write Original Lyrics Only**:
   - Prompts containing copyrighted lyrics—including lightly paraphrased or reworded versions—can trigger `"recitation"` or `"prohibited_content"` blocks.
3. **Upload Only Purely Instrumental Audio You Own Rights To**:
   - Audio references must contain zero detected singing, speech, humming, or foreground human vocals (`"prohibited_content"` block otherwise).
4. **Never Imitate Real People's Voices**:
   - Generating or cloning real people's voices (including public figures and minors) is prohibited.

---

## 4. Handling Blocked Requests & Error Codes

Blocked requests return **no audio** and are **not billed**. Never blindly retry an identical blocked request—rephrase the prompt or replace the audio upload instead.

### Canonical Block Codes

| Block Code (Interactions API) | `generateContent` Equivalent | Likely Root Cause                                                                             | Remediation                                                                                    |
| :---------------------------- | :--------------------------- | :-------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------- |
| `"prohibited_content"`        | `PROHIBITED_CONTENT`         | Vocal/speech detected in audio upload, artist voice imitation, or prohibited policy violation | Strip vocals from uploaded audio (or chain via `previous_interaction_id`), remove artist names |
| `"recitation"`                | `RECITATION`                 | Copyrighted or lightly reworded existing song lyrics                                          | Replace with 100% original lyrics                                                              |
| `"safety"`                    | `SAFETY`                     | Harmful, explicit, or unsafe lyrical/prompt content                                           | Revise sensitive themes or phrasing                                                            |
| `"blocklist"`                 | `BLOCKLIST`                  | Restricted terms or protected entity triggers                                                 | Replace protected names with neutral genre/timbre terms                                        |
| `"content_blocked"`           | `OTHER` / blocked            | General policy or rights filter trigger                                                       | Rephrase prompt descriptively and regenerate                                                   |

### Error Delivery Shapes

- **Interactions API (Foreground)**: HTTP `400` with `error.code` and `error.message` (raises an SDK exception).
- **Interactions API (Background `background=True` / Polled `GET /interactions/{id}`)**: Returns `status: "failed"` with `interaction.errors[].code` and `interaction.errors[].message`.
- **Interactions API (Streaming `stream=True`)**: HTTP `400` with `error.code` before first chunk, or SSE `error` event with `error.code` after streaming starts.
- **`generateContent` API**: Inspect `response.prompt_feedback.block_reason` (e.g., `PROHIBITED_CONTENT`).

---

## 5. SynthID Watermarking & C2PA Provenance

- **SynthID Audio Watermark**: Imperceptibly embedded in every Lyria 4, Lyria 3.5, and Lyria 3 Clip waveform.
- **C2PA Content Credentials**: Automatically embedded in every `lyria-4` MP3 and WAV output.
- **Operational Responsibility**: Preserve C2PA metadata during transcoding or distribution pipelines, and clearly disclose to end users when audio is AI-generated.
