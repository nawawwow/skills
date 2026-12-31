# The 6-Dimensional Music Brief & Official Lyria Keyword Banks

> _"Lyria responds strongly to both concise musical phrases and detailed production briefs. Leading with genre, pairing concrete instruments with textural verbs, and anchoring tempo and key transform generic audio into studio-grade music."_

---

## 1. Concise Phrases vs. Structured 6D Music Briefs

Choose prompt density based on creative intent:

- **Concise Phrase (Fast Exploration / High Creative Freedom)**:

  ```text
  A folk song about cute cats avoiding puddles, female vocals, acoustic guitar, sound of rain.
  ```

- **Structured Description (Commercial Clarity & Genre Precision)**:

  ```text
  A 1980s-style synth-pop track with a driving beat, shimmering synthesizers, and a catchy, anthemic chorus. Retro-futuristic feel with modern production polish. Upbeat tempo around 120 BPM in G major, clear verse-chorus structure, and a memorable instrumental hook. The lyrics describe getting ready for a party.
  ```

- **Full 6-Dimensional Music Brief (Deterministic Production & Multi-Section Control)**:
  Explicitly specifies Genre/Era, Mood Arc, Concrete Instruments, BPM/Key/Groove, Vocal Architecture, Production Space, and Structural Timeline.

---

## 2. The 6 Orthogonal Musical Dimensions

### Dimension 1: Genre, Subgenre, Era & Hybrid Fusion

Always **lead your prompt with the primary genre**. Layer historical eras, regional scenes, or deliberate cross-genre hybrids:

- **Hybrid Fusions**: _A fusion of metal and hip-hop_, _Death metal combined with operatic vocals_, _Classical chamber music with dark electronic drone elements_, _Modern EDM mixed with Europop_.
- **Era & Regional Specificity**: _Early 1990s boom-bap hip-hop_, _1960s French yé-yé pop_, _1980s post-punk and new wave_, _2000s mainstream R&B_, _Berlin minimal techno_, _Bay Area hyphy_.

#### Official Recognized Genre Keywords

- **Electronic & Dance**: `Acid House`, `Breakbeat`, `Chillout`, `Chiptune`, `Deep House`, `Drum & Bass`, `Dubstep`, `EDM`, `Electro Swing`, `Glitch Hop`, `Hyperpop`, `Minimal Techno`, `Moombahton`, `Psytrance`, `Synthpop`, `Techno`, `Trance`, `Trip Hop`, `Vaporwave`
- **Hip-Hop & R&B**: `808 Hip Hop`, `Boom-Bap`, `Contemporary R&B`, `G-funk`, `Grime`, `Lo-Fi Hip Hop`, `Neo-Soul`, `New Jack Swing`, `Trap Beat`
- **Rock & Alternative**: `Alternative Country`, `Blues Rock`, `Classic Rock`, `Funk Metal`, `Garage Rock`, `Indie Folk`, `Indie Pop`, `Post-Punk`, `60s Psychedelic Rock`, `Shoegaze`, `Surf Rock`
- **Jazz, Soul & Funk**: `Acid Jazz`, `Afrobeat`, `Bossa Nova`, `Disco Funk`, `Funk`, `Jazz Fusion`, `Latin Jazz`
- **Folk & Traditional**: `Bengal Baul`, `Bhangra`, `Bluegrass`, `Celtic Folk`, `Cumbia`, `Indian Classical`, `Irish Folk`, `Merengue`, `Polka`, `Reggae`, `Reggaeton`, `Renaissance Music`, `Salsa`
- **Classical & Acoustic**: `Baroque`, `Orchestral Score`, `Piano Ballad`

### Dimension 2: Mood & Atmospheric Trajectory

Combine recognized emotional adjectives with an explicit trajectory so the arrangement evolves rather than loops flatly:

- **Official Mood Keywords**: `Ambient`, `Bright`, `Chill`, `Dark`, `Dreamy`, `Emotional`, `Ethereal`, `Euphoric`, `Funky`, `Groovy`, `Melancholic`, `Nostalgic`, `Ominous`, `Psychedelic`, `Relaxed`, `Soulful`, `Triumphant`, `Upbeat`, `Whimsical`.
- **Dynamic Arc Examples**:
  - _"Opens in quiet, melancholic solitude before swelling through the bridge into a triumphant, euphoric finale."_
  - _"Tense, ominous verses bursting into a wide, cathartic, anthemic chorus."_

### Dimension 3: Instrumentation & Textural Interaction

Lyria automatically infers genre-appropriate instruments, so declare specific instruments and **describe how they interact**:

- _"A distorted 303 acid bassline cutting through crisp, tight TR-909 hi-hats."_
- _"Warm analog synth pads swelling beneath a dry, intimate acoustic guitar."_
- _"A wall of sound built from layered fuzz guitars with distant, reverb-soaked vocals."_

#### Official Recognized Instrument Keywords

- **Keyboards & Synths**: `Buchla Synths`, `Clavichord`, `Dirty Synths`, `Harpsichord`, `Mellotron`, `Moog Oscillations`, `Ragtime Piano`, `Rhodes Piano`, `Smooth Pianos`, `Spacey Synths`, `Synth Pads`
- **Bass & Drums**: `303 Acid Bass`, `808 Hip Hop Beat`, `Boomy Bass`, `Conga Drums`, `Drumline`, `Funk Drums`, `Precision Bass`, `Tabla`, `TR-909 Drum Machine`
- **Guitars & Strings**: `Banjo`, `Balalaika`, `Bouzouki`, `Cello`, `Charango`, `Dulcimer`, `Fiddle`, `Flamenco Guitar`, `Guitar`, `Harp`, `Koto`, `Lyre`, `Mandolin`, `Pipa`, `Shamisen`, `Shredding Guitar`, `Sitar`, `Slide Guitar`, `Viola Ensemble`, `Warm Acoustic Guitar`
- **Wind & Brass**: `Alto Saxophone`, `Bagpipes`, `Bass Clarinet`, `Didgeridoo`, `Harmonica`, `Ocarina`, `Trumpet`, `Tuba`, `Woodwinds`
- **Percussion**: `Bongos`, `Djembe`, `Glockenspiel`, `Hang Drum`, `Kalimba`, `Maracas`, `Marimba`, `Mbira`, `Steel Drum`, `Vibraphone`

### Dimension 4: Tempo, Key/Scale, Meter & Groove

Anchor harmonic and rhythmic structure explicitly:

- **Tempo (BPM)**: Exact numeric BPM (`72 BPM`, `92 BPM`, `118 BPM`, `160 BPM`).
- **Key & Scale**: Root note and tonality (`in G major`, `in D minor`, `in A minor`, `in C pentatonic`, `in F# Dorian`).
- **Meter & Pocket**: `4/4` default; specify `3/4` (waltz), `6/8` (ballad sway), `7/8` (progressive), plus groove feel (`four-on-the-floor kick`, `swung boom-bap pocket`, `syncopated off-beat hi-hats`, `half-time breakdown`).

### Dimension 5: Vocal Architecture or Instrumental Suppression

- Specify one of the 5 core singer profiles (`Female Soprano`, `Female Alto`, `Male Tenor`, `Male Baritone`, `Weathered Rocker`), phrasing, harmonies, language, or non-lyrical FX.
- If no vocals are desired, state **`Instrumental only, no vocals.`** explicitly — Lyria 4 and 3.5 default to generating vocal songs.

### Dimension 6: Production & Acoustic Space

Guide spatial placement and mix finish:

- **Space**: _Dry close-mic studio isolation_, _warm wooden room tone_, _lush hall reverb_, _wide stereo scoring stage_.
- **Mix Character**: _Warm analog tape saturation_, _punchy transient drums_, _mono-centered sub-bass_, _crisp vocal presence_, _vintage vinyl crackle_.

---

## 3. Image-to-Music Prompting (`lyria-3.5` & `lyria-3-clip-preview` Only)

> **Model Boundary**: Image inputs are supported **only** on `lyria-3.5` (up to 10 images) and `lyria-3-clip-preview`. Sending images to `lyria-4` returns `400 INVALID_ARGUMENT`.

When prompting with images on `lyria-3.5`:

- State which visual attributes should map to musical choices (color palette -> harmonic tonality, motion -> tempo/groove, setting -> acoustic space).
- Combine visual conditioning with concrete musical anchors (BPM, key, instruments) so the composition stays focused:

```text
An atmospheric ambient orchestral piece in D minor at 74 BPM inspired by the warm twilight colors and vast horizon in this image. Solo cello melody over swelling synth pads, subtle felt piano arpeggios, and spacious hall reverb. Instrumental only, no vocals.
```

---

## 4. Standard 6D Music Brief Template

```text
[Genre & Era]: <Primary genre, subgenre, era, or regional fusion>
[Mood & Dynamic Arc]: <Emotional palette and energy trajectory from intro to outro>
[Instrumentation & Texture]: <Concrete instruments and how they interact in the mix>
[Tempo, Key & Groove]: <Numeric BPM, key/scale, time signature, rhythmic pocket>
[Vocal Architecture]: <Singer profile, timbre, harmonies, language OR "Instrumental only, no vocals.">
[Production & Space]: <Acoustic environment, stereo imaging, mix finish>
[Target Duration]: <Explicit length aligned with model: e.g., 2:00 for lyria-4, 0:30 for lyria-3-clip-preview>

[Arrangement Timeline]:
[0:00 - 0:15] Intro: <Instrumental hook and space>
[0:15 - 0:45] Verse 1: <Core groove and vocal/melodic entry>
[0:45 - 1:15] Chorus: <Peak hook, harmonies, full instrumentation>
[1:15 - 1:40] Bridge: <Harmonic or rhythmic contrast>
[1:40 - 2:00] Final Chorus & Outro: <Climax and clean resolution>

Lyrics:
[Verse 1]
...
[Chorus]
...
```
