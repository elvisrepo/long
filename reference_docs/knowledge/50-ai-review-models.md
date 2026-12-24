# AI Review Models

Decision record for which NVIDIA models the AI review offers, and why.
Code: `SUPPORTED_MODELS` in `backend/apps/metrics/ai_insights.py`.

## Current choice — 2026-12-24

| Model | UI label | Request settings | Timeout |
|---|---|---|---|
| `nvidia/nemotron-3.5-super-vl-120b-a12b` (default) | Nemotron 3.5 Super VL (fast) | thinking off, temperature 1.0 | 90 s |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | Nemotron 3 Nano Omni (thorough, ~1 min) | `reasoning_budget: 3000` | 150 s |

All requests keep `max_tokens: 8000`. The Celery task allows 170 s soft / 180 s
hard so the slowest model can answer and still save its result. Staging runs one
worker (`--concurrency=1`), so a thorough review delays other queued reviews.

## How the models were chosen

Each candidate received the real system prompt, a 13.5 KB snapshot built by
`build_weekly_snapshot` from a synthetic user (14 days of HRV, resting HR, sleep,
steps, weight and respiration; no diet/workout/stretching logs), and the real
validator. The synthetic user lived in a rolled-back transaction; no account data
was sent. Results with the project's NVIDIA key:

| Candidate | Outcome |
|---|---|
| Nemotron 3.5 Super VL, thinking off | ~5 s alone; failed 10/15 before the parsing/dropping fixes below, 5/5 after |
| Nemotron 3.5 Super VL, thinking on | 110 s — exceeds the timeout |
| Nemotron 3 Nano Omni reasoning, no budget | 35–97 s, but ~1 in 6 runs thinks until `max_tokens` (`finish=length`, empty answer, ~136 s) |
| Nemotron 3 Nano Omni reasoning, `reasoning_budget: 3000` | 6/6 valid, 40–63 s, all `finish=stop` |
| Nemotron 3 Nano Omni, thinking off | 1/4 valid (malformed JSON) |
| Nemotron 3.5 Lightning 30B, thinking off / on | 2/5 valid / 224 s with no answer |
| Nemotron 3 Ultra 550B | HTTP 404 "Function not found for account" although listed in `/v1/models` |
| Kimi K3.1 Pro, GLM 5.3 Flash | no response within 240 s |
| MiniMax M3.1 Flash | HTTP 502 |
| DeepSeek V4.1 Flash, Nemotron 3 Super 120B | no longer in NVIDIA's model list |

`reasoning_budget` works as a top-level body field (and inside
`chat_template_kwargs`); `thinking_budget` returns 400. `reasoning_effort: "low"`
did not shorten Nano Omni's reasoning.

## Validation behaviour that made the fast model reliable

- `first_json_object` decodes the first complete JSON object, so Markdown fences,
  a preamble, a stray trailing `}` or a second object no longer fail the review.
- Suggestions that cite unknown keys, only trackers without records, or have
  malformed text are dropped individually (logged as a count only). The review
  fails only when no supported suggestion remains. Typical drop: a "start logging
  diet/stretching" suggestion citing empty trackers.

## Re-checking models

NVIDIA's free catalog changes; listed models can be unavailable to an account.
Before changing `SUPPORTED_MODELS`, list `/v1/models` with the key, then run the
real prompt several times per candidate with synthetic data and record latency,
`finish_reason`, reasoning length and validator outcome. Run requests mostly
sequentially: eight parallel requests on the free endpoint queued for ~75 s before
the first token. If the staging default model changes, follow the host-bundle
process in `23-production-deployment.md`.

The project NVIDIA key is a local-development fallback (`backend/.env`, gitignored).
Staging remains bring-your-own-key until per-user review limits exist, because any
Stripe-test Pro account there would otherwise spend the shared key.
