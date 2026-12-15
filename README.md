# ComfyUI-NovaMotion

Official zero-dependency ComfyUI custom nodes for the **[Nova Motion Video API](https://novamotion.ai)** (operated by Jenyon Technology Limited, Hong Kong, UBI `81737872`).

Generate videos across **Kling 4.5 (45s)**, **Seedance 2.5**, **Kling 4.0 4K HDR**, **HappyWan 45s**, **Wan 3.0**, and **MAGI-2** directly inside ComfyUI with pre-run USD cost estimates, 480p Draft-to-4K promotion, automatic MP4 download, and **$0.00 charged on failed renders**.

## Included Nodes

1. **Nova Motion Video Generator (`NovaMotionVideoGenerate`)**: Calls `POST https://api.novamotion.ai/v1/videos/generations` with `Idempotency-Key`, polls until completion, and saves the rendered MP4 locally (`video_path`, `video_url`, `task_id`, `estimated_usd`).
2. **Nova Motion Draft → 1080p/4K Promote (`NovaMotionDraftPromote`)**: Promotes an approved Seedance 2.5 `480p` draft (`$0.0531/s` Launch / `$0.059/s` Std) directly to `1080p` (`$0.3591/s` Launch / `$0.399/s` Std) or `4k` (`$0.5841/s` Launch / `$0.649/s` Std).
3. **Nova Motion Pre-Run USD Estimator (`NovaMotionCostEstimate`)**: Offline calculator using verified catalog rates before spending a cent.

## Verified Launch & Standard Retail Rates (Audited 2026-12-16)

> Global Launch Event saves 10%–20% through **2027-01-07 00:00 UTC**, then automatically reverts to Standard rates.

| Model | Highlight Spec | Launch (to Jan 7 UTC) | Standard | Official / fal.ai |
|---|---|---:|---:|---:|
| `kling-4.5` | 1080p (3–45s, native audio) | **$0.1432/s** | $0.179/s | $0.246 / $0.197/s |
| `seedance-2.5` | 720p (4–30s, native audio) | **$0.1431/s** | $0.159/s | $0.2311 / $0.473/s |
| `seedance-2.5` (Draft) | 480p fast blocking → 1080p/4K | **$0.0531/s** | $0.059/s | $0.1028 / N/A |
| `kling-4.0` | Native 4K + Free HDR + Free 3x Audio Ref | **$0.3192/s** | $0.399/s | $0.550 / $0.627/s |
| `kling-4.0` | 1080p + Free HDR | **$0.1432/s** | $0.179/s | $0.235 / $0.235/s |
| `happywan` | 480p / 720p / 1080p (4–45s, up to 70 refs) | **$0.028 / $0.056 / $0.112/s** | $0.035 / $0.070 / $0.140/s | $0.050 / $0.100 / $0.200/s |
| `happywan-prime` | 480p / 720p / 1080p (2–45s, unified D+R billing) | **$0.0425 / $0.08415 / $0.16915/s** | $0.050 / $0.099 / $0.199/s | $0.068 / $0.140 / $0.280/s |
| `wan-3.0` | 480p / 720p / 1080p (2–30s) | **$0.028 / $0.0552 / $0.1112/s** | $0.035 / $0.069 / $0.139/s | $0.050 / $0.100 / $0.200/s |
| `magi-2` | 1080p (4–30s, unified D+R video billing) | **$0.065/s** | $0.065/s | $0.080 / N/A |

## Installation

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/novamotion-ai/ComfyUI-NovaMotion.git
```

Set your API key from `https://console.novamotion.ai`:

```bash
export NOVAMOTION_API_KEY="sk-your-key"
```

## Starter Workflows

Import any workflow JSON from `workflows/` directly into ComfyUI:
- `workflows/kling-4.5-45s-frames2video.json` — Kling 4.5 1080p native-audio starter (`$0.1432/s` Launch / `$0.179/s` Std, supports `text2video` and `frames2video`).
- `workflows/seedance-2.5-draft-to-4k.json` — Estimate cost, block at `480p` draft (`$0.0531/s` Launch / `$0.059/s` Std), and promote winners to `4k`.
- `workflows/kling-4.0-4k-hdr-commercial.json` — Native 4K HDR tabletop commercial with free audio reference support.

## Compliance & Support
- Reference media requires **Consented Character Continuity** (verifiable rights/consent for recognizable individuals).
- Docs: https://novamotion.ai/docs · Support: `support@novamotion.ai`
