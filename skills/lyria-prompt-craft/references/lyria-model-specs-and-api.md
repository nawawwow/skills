# Lyria 4 Model Specifications, API Reference & Migration Guide

> _"Lyria 4 (`lyria-4`) transitions generative music from one-shot clips into iterative studio co-production: 48 kHz stereo full-length songs up to 5 minutes, instrumental audio references, localized inpainting, outpainting, and single-stem edits."_

---

## 1. Model Family Comparison Matrix

| Property                | Lyria 4 (`lyria-4`)                                             | Lyria 3.5 (`lyria-3.5`)        | Lyria 3 Clip (`lyria-3-clip-preview`)        | Lyria RealTime (`lyria-realtime-exp`)      |
| :---------------------- | :-------------------------------------------------------------- | :----------------------------- | :------------------------------------------- | :----------------------------------------- |
| **Status**              | **Stable (Default)**                                            | Available                      | Preview                                      | **Shut down (Dec 15, 2026)**               |
| **Primary Use Case**    | Full songs, audio refs, multi-turn & stem edits                 | Full songs from text or images | 30 s clips, hooks, loops from text or images | Retired WebSocket streaming (no rerouting) |
| **Audio Fidelity**      | **48 kHz stereo** MP3 (192 kbps CBR default) or 16-bit PCM WAV  | 44.1 kHz stereo MP3 or WAV     | 44.1 kHz stereo MP3                          | N/A                                        |
| **Duration Range**      | **~45 s to 5 min** (~307 s max)                                 | Up to ~3 min                   | **30 s**                                     | N/A                                        |
| **Inputs**              | Text + 1 purely instrumental audio clip (WAV/MP3, 3 s–~5 min)   | Text + up to 10 images         | Text + images                                | N/A                                        |
| **Image Input**         | Not supported (`400 INVALID_ARGUMENT`)                          | Supported (up to 10 images)    | Supported                                    | N/A                                        |
| **Multi-Turn Editing**  | **Yes** (`previous_interaction_id` or `Part.thought_signature`) | Single-turn only               | Single-turn only                             | N/A                                        |
| **Provenance**          | SynthID watermark + C2PA metadata                               | SynthID watermark              | SynthID watermark                            | N/A                                        |
| **Pricing (Paid Tier)** | **`$0.10` per request** (including each edit/branch turn)       | `$0.08` per song               | Paid / preview tier                          | N/A                                        |

### `lyria-4` Technical Limits & Capabilities

- **Model ID**: `lyria-4` (Stable, updated December 2026).
- **Token Limits**: Input limit `1,048,576` tokens; output limit `65,536` tokens. Note: `usage.total_output_tokens` / `usage_metadata` reports `0` output tokens for `lyria-4`; billing is a flat `$0.10` per successful request.
- **Supported Capability**: Audio generation (48 kHz stereo MP3/WAV) + interleaved text output (labeled song plan and lyrics).
- **Unsupported Features & Parameters** (do NOT pass to `lyria-4`):
  - `system_instruction` -> returns `400 INVALID_ARGUMENT`
  - Image inputs -> returns `400 INVALID_ARGUMENT` (route image-to-music to `lyria-3.5`)
  - Unsupported audio MIME types (e.g., `audio/l16`) -> returns `400 INVALID_ARGUMENT`
  - Thinking configuration (`generation_config.thinking_level`, `generation_config.thinking_summaries`)
  - Function calling / tools, code execution, file search, URL context, structured outputs
  - Google Search / Maps grounding, context caching, image generation, Live API
  - Batch API, Flex inference, Priority inference
- **Streaming Behavior**: `stream=True` buffers until full song generation completes rather than emitting incremental audio chunks.
- **Determinism**: Outputs vary across runs even with identical prompts.

---

## 2. Critical Client Configuration Requirements

1. **Pin `api_version="v1beta"`**: Music generation endpoints currently serve on `v1beta`. Recent Google Gen AI SDKs default to `v1`, which triggers `404` errors if `v1beta` is not pinned explicitly.
2. **Set a Generous Timeout**: Full-length 48 kHz song synthesis takes significant compute; set `timeout=300_000` (300 seconds in Python/JS/Java/C#, `300 * time.Second` in Go, `--max-time 300` in cURL).
3. **Interactions API Header (REST)**: Include `-H "Api-Revision: 2026-05-20"` when calling `POST https://generativelanguage.googleapis.com/v1beta/interactions`.

---

## 3. Interactions API (Recommended for Stateful Multi-Turn & Typed WAV)

### Basic Full-Length Generation (Python)

```python
import base64
from google import genai
from google.genai import types

client = genai.Client(
    http_options=types.HttpOptions(api_version="v1beta", timeout=300_000)
)

interaction = client.interactions.create(
    model="lyria-4",
    input=(
        "A 2-minute nocturnal 1980s synthpop track at 112 BPM in A minor "
        "with Roland Juno-106 arpeggios, TR-909 drums, and warm male baritone vocals."
    ),
)

generated_audio = interaction.output_audio
if generated_audio and generated_audio.data:
    mime_type = generated_audio.mime_type or "audio/mpeg"
    ext = "wav" if mime_type == "audio/wav" else "mp3"
    with open(f"song.{ext}", "wb") as f:
        f.write(base64.b64decode(generated_audio.data))

if interaction.output_text:
    print(f"Song Plan & Lyrics:\n{interaction.output_text}")
```

### Opt-In Uncompressed 48 kHz WAV Output

Default output is 48 kHz stereo 192 kbps CBR MP3 (`audio/mpeg`). Request uncompressed 48 kHz 16-bit PCM WAV via `response_format`:

```python
interaction = client.interactions.create(
    model="lyria-4",
    input="A 90-second solo acoustic piano nocturne in D minor. Instrumental only.",
    response_format={"type": "audio", "mime_type": "audio/wav"},
)
```

### Reading All Interleaved Blocks (`interaction.steps`)

Convenience properties (`output_audio`, `output_text`) return only the last audio or text block. To capture every interleaved text and audio block reliably:

```python
lyrics_blocks: list[str] = []
audio_bytes: bytes | None = None

for step in interaction.steps:
    if step.type == "model_output":
        for block in step.content:
            if block.type == "audio" and block.data:
                audio_bytes = base64.b64decode(block.data)
            elif block.type == "text" and block.text:
                lyrics_blocks.append(block.text)
```

### REST & CLI Quick Reference

```bash
# REST (Interactions API, opt-in WAV)
curl -sS -X POST "https://generativelanguage.googleapis.com/v1beta/interactions" \
  -H "Content-Type: application/json" \
  -H "Api-Revision: 2026-05-20" \
  -H "x-goog-api-key: $GEMINI_API_KEY" \
  --max-time 300 \
  -d '{
    "model": "lyria-4",
    "input": "A 90-second acoustic piano nocturne in D minor. Instrumental only.",
    "response_format": {"type": "audio", "mime_type": "audio/wav"}
  }' > song_response.json

jq -r '.steps[] | select(.type=="model_output") | .content[] | select(.type=="audio") | .data' \
  song_response.json | base64 -d > song.wav

# Gemini API CLI
gemini-api music "A 90-second acoustic piano nocturne in D minor. Instrumental only." \
  -m lyria-4 \
  --body '{"response_format":{"type":"audio","mime_type":"audio/wav"}}' \
  --out song.wav
```

---

## 4. `generateContent` API (Stateless Multi-Turn Passback)

Use `generateContent` when you want stateless editing without server-side interaction storage. `lyria-4` attaches an encrypted `Part.thought_signature` to the returned audio `Part` (scales up to ~5 MB for 5-minute tracks, with no separate 48-hour/55-day server expiration).

```python
from google import genai
from google.genai import types

client = genai.Client(
    http_options=types.HttpOptions(api_version="v1beta", timeout=300_000)
)

response = client.models.generate_content(
    model="lyria-4",
    contents="Create a 90-second indie-pop track at 120 BPM in G major with acoustic guitar and female alto vocals.",
)

audio_part = None
for part in response.parts:
    if part.text is not None:
        print(part.text)
    elif part.inline_data is not None:
        audio_part = part  # Carries encrypted Part.thought_signature for follow-up edits
        with open("song.mp3", "wb") as f:
            f.write(part.inline_data.data)
```

> **Note on WAV with `generateContent`**: `responseFormat` overrides on `generateContent` are REST-only (`"generationConfig": {"responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}`). For typed SDK WAV selection, use the Interactions API.

---

## 5. Pricing, Billing & Retention Model

- **Flat Per-Request Billing**: `$0.10` per successful `lyria-4` request on the Paid Tier, regardless of duration (~45 s to 5 min).
- **Every Edit Turn Counts**: Generating a song, inpainting a span, extending the ending, translating a chorus, or swapping a stem each bill `$0.10`. A 3-turn session costs `$0.30`.
- **Branching Costs Per Turn**: Creating multiple variations from the same `previous_interaction_id` or `Part.thought_signature` bills `$0.10` per branch call.
- **Blocked Requests Are Free**: Safety or copyright blocks that return no audio are **not billed**.
- **State Retention**:
  - Interactions API (`store=True` default): **55-day** Paid Tier retention for `previous_interaction_id`. **Caveat**: If an earlier turn used a Files API audio reference, follow-up turns fail after the uploaded file expires at **48 hours** — pass inline base64 `data` for edit chains that must remain active up to 55 days.
  - `generateContent`: Stateless; `Part.thought_signature` carries inline state with no separate short expiry.

---

## 6. Migration Checklists

### Migrating from `lyria-3.5` to `lyria-4`

1. Switch model ID from `lyria-3.5` to `lyria-4`.
2. Keep `api_version="v1beta"` pinned in client initialization.
3. Keep image-to-music workflows routed to `lyria-3.5` (up to 10 images) or `lyria-3-clip-preview` (`lyria-4` rejects images).
4. Raise client timeout to `300_000` ms (300 s).
5. Remove unsupported parameters (`system_instruction`, thinking config).
6. Respect minimum song duration (~45 s on `lyria-4`); route 30-second clip needs to `lyria-3-clip-preview`.
7. Update budget modeling from `$0.08`/song to `$0.10`/request including multi-turn edits.

### Migrating Off Retired `Lyria RealTime` (`lyria-realtime-exp`)

`lyria-realtime-exp` and `BidiGenerateMusic` (`live.music.connect`) were shut down on **December 15, 2026** with no automatic rerouting:

1. Remove all `live.music.connect` WebSocket calls and `types.WeightedPrompt` streaming loops.
2. Translate weighted prompt blends (e.g., `ambient synth pads (0.8)` + `lo-fi drums (0.6)`) into prose balance descriptions (e.g., `"lush ambient synth pads leading the mix over subtle, recessed lo-fi hip-hop drums"`).
3. Replace live weight transitions with timestamped timelines (`[0:00 - 0:30]`, `[0:30 - 1:00]`) or multi-turn `lyria-4` outpainting/inpainting calls.
