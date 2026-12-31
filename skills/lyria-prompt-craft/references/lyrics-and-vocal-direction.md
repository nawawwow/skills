# Lyrics, Vocal Profiles & Multilingual Direction in Lyria 4

> _"Lyria 4 and Lyria 3.5 generate vocal tracks with lyrics by default. Clean separation between arrangement cues and verbatim lyrics, balanced syllable prosody, and explicit singer profiles unlock natural, expressive studio vocals."_

---

## 1. Custom Lyrics & The Separation Invariant

Place verbatim lyrics under an explicit `Lyrics:` header with square-bracket section tags (`[Intro]`, `[Verse 1]`, `[Chorus]`, `[Bridge]`).

### Crucial Distinction: Backing Vocals vs. Stage Directions

- **ALLOWED inside lyric lines**: Parentheses used strictly for **sung backing vocals, echoes, or ad-libs**, e.g. `We keep moving on (moving on)`.
- **FORBIDDEN inside lyric lines**: Performance, instrument, or mix directions in parentheses such as `(sing softly)`, `(drums get louder)`, or `(guitar solo enters)`. Lyria may literally attempt to sing those stage instructions. Always place musical and vocal delivery cues in the main brief or timeline.

#### Anti-Pattern (Stage Directions Mixed into Lyrics)

```text
Lyrics:
[Verse 1]
(whisper softly) Early morning rain on the window pane
(drums get louder) City lights wash away the pain
```

#### Gold Standard (Directions in Brief, Backing Echoes in Lyrics)

```text
Vocal Architecture: Warm, smoky Female Alto with intimate close-mic phrasing in verses, expanding into belted chest voice with echoing backing harmonies in the chorus.

Lyrics:

[Intro]
Ooooh, yeah

[Verse 1]
Early morning rain on the window pane
City lights wash away the pain
Walking down this empty street again

[Chorus]
We keep moving on (moving on)
Until the morning light
Everything will be alright
```

---

## 2. Directing Model-Written Lyrics

When you want Lyria 4 or Lyria 3.5 to compose original lyrics automatically, describe the narrative, emotional arc, and any signature hook phrases:

- **Narrative & Emotional Brief**:

  ```text
  The lyrics describe driving down the Pacific Coast Highway at sunset. The mood is nostalgic and reflective. Include an uplifting, anthemic chorus about second chances and starting over.
  ```

- **Electronic / Dance Repeating Hook**:

  ```text
  An upbeat dance-pop track at 124 BPM with a repetitive, high-energy vocal hook: "Feel the rhythm all night long."
  ```

---

## 3. Official Lyria Singer Profiles

Use these five tested vocal profiles (or combine timbre + register traits) in your prompt brief:

| Singer Profile       | Vocal Range & Timbre                                                                                           | Best Musical Context                                   |
| :------------------- | :------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------- |
| **Female Soprano**   | Clear, crystalline timbre with an agile, soaring delivery; bright tone capable of airy, breathy textures.      | Pop, cinematic ballads, shoegaze, orchestral crossover |
| **Female Alto**      | Rich, warm, and husky lower range; smoky timbre with a soulful, resonant chest voice.                          | Neo-soul, indie folk, jazz-pop, trip-hop               |
| **Male Tenor**       | Bright, piercing, and energetic; youthful timbre with high belting power that cuts through dense mixes.        | Synthpop, indie rock, arena anthems, contemporary R&B  |
| **Male Baritone**    | Deep, velvet-smooth chest voice with a warm, soothing, crooning delivery.                                      | Post-punk, synthwave, acoustic ballads, jazz standards |
| **Weathered Rocker** | Raspy, gritty timbre reminiscent of 1990s alternative rock; raw emotional intensity with strained upper notes. | Grunge, blues rock, garage rock, alternative country   |

---

## 4. Non-Lyrical Vocal Effects & Sampling

Lyria 4 also supports expressive non-lyrical vocal textures:

- **Spoken / Broadcast Intro**: _"A vintage radio broadcast voice introduces the song before the beat kicks in."_
- **Pre-Drop Whisper**: _"A spoken voice whispers right before the drop, followed by high-energy synths."_
- **Chopped Vocal Instrument**: _"Chopped, pitch-shifted vocal samples looping as an instrumental rhythm element."_
- **Ethereal Vocalise**: _"An ethereal wordless female vocalise swelling during the orchestral climax."_

---

## 5. Syllable Counting & Meter Prosody

Matching syllable counts across paired lines prevents rushed, slurred, or truncated vocal phrasing:

| Tempo Range                            | Recommended Syllables per Line | Phrasing Character                                                |
| :------------------------------------- | :----------------------------- | :---------------------------------------------------------------- |
| **Slow Ballad (60-80 BPM)**            | 10-14 syllables                | Sustained legato notes, natural breath pauses, expressive vibrato |
| **Mid-Tempo Pop / Rock (90-120 BPM)**  | 7-10 syllables                 | Natural conversational cadence aligned to strong downbeats        |
| **Fast Dance / Hip-Hop (125-150 BPM)** | 4-8 syllables                  | Staccato rhythmic phrasing, crisp plosive consonants              |

---

## 6. Multilingual Songs & Lyric Translation (`lyria-4`)

Lyria 4 and Lyria 3.5 generate lyrics in the language of your prompt and adapt pronunciation and vocal phrasing natively:

- **Direct Multilingual Generation**: Write the prompt in the desired language (e.g., French, Spanish, Japanese, Korean, Indonesian):

  ```text
  Crée une chanson pop romantique en français sur un coucher de soleil à Paris. Utilise du piano et de la guitare acoustique.
  ```

- **Targeted Multi-Turn Lyric Translation (`lyria-4`)**: On a follow-up turn via `previous_interaction_id` or `Part.thought_signature`, translate specific sections while preserving the original melody, vocal timbre, and backing arrangement:

  ```text
  Translate the Chorus into Spanish while keeping the exact same melody, tempo, vocal timbre, and backing arrangement.
  ```

---

## 7. Strict Instrumental-Only Enforcement

Because Lyria 4 and Lyria 3.5 generate vocals by default, enforce three rules whenever vocals are unwanted:

1. Declare **`Instrumental only, no vocals.`** explicitly in the prompt (ideally near the beginning or end as a clear constraint).
2. Omit any `Lyrics:` header or vocal-delivery descriptors.
3. Reinforce in avoid cues: `Avoid vocals, singing, speech, humming, and vocal chops.`
