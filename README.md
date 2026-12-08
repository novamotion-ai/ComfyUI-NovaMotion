# ComfyUI-NovaMotion

Official zero-dependency ComfyUI custom nodes for the **[Nova Motion Video API](https://novamotion.ai)** (operated by Jenyon Technology Limited, Hong Kong, UBI `81737872`).

Generate videos across **Seedance 2.5**, **Kling 4.0 4K HDR**, **HappyWan 45s**, **Wan 3.0**, and **MAGI-2** directly inside ComfyUI with pre-run USD cost estimates, 480p Draft-to-4K promotion, automatic MP4 download, and **$0.00 charged on failed renders**.

## Included Nodes

1. **Nova Motion Video Generator (`NovaMotionVideoGenerate`)**: Calls `POST https://api.novamotion.ai/v1/videos/generations` with `Idempotency-Key`, polls until completion, and saves the rendered MP4 locally (`video_path`, `video_url`, `task_id`, `estimated_usd`).
2. **Nova Motion Draft → 1080p/4K Promote (`NovaMotionDraftPromote`)**: Promotes an approved Seedance 2.5 `480p` draft (`$0.049/s`) directly to `1080p` (`$0.299/s`) or `4k` (`$0.499/s`).
3. **Nova Motion Pre-Run USD Estimator (`NovaMotionCostEstimate`)**: Offline calculator using verified Phase 1 catalog rates before spending a cent.

## Verified Phase 1 Retail Rates (Audited 2026-12-08)

| Model | Highlight Spec | Nova Motion | Official / fal.ai |
|---|---|---:|---:|
| `seedance-2.5` | 720p (4–30s, native audio) | **$0.119/s** | $0.2311 / $0.473/s (-74.8% vs fal) |
| `seedance-2.5` (Draft) | 480p fast blocking → 1080p/4K | **$0.049/s** | $0.1028 / N/A |
| `kling-4.0` | Native 4K + Free HDR + Free 3x Audio Ref | **$0.299/s** | $0.550 / $0.627/s (-52.3% vs fal HDR) |
| `kling-4.0` | 1080p + Free HDR | **$0.129/s** | $0.235 / $0.235/s |
| `happywan` | 480p / 720p / 1080p (4–45s, up to 70 refs) | **$0.025 / $0.050 / $0.100/s** | $0.050 / $0.100 / $0.200/s (-50.0% vs fal) |
| `happywan-prime` | 480p / 720p / 1080p (2–45s, audio-only, 0.60x ref) | **$0.049 / $0.099 / $0.199/s** | $0.068 / $0.140 / $0.280/s |
| `wan-3.0` | 480p / 720p / 1080p (2–30s) | **$0.029 / $0.058 / $0.115/s** | $0.050 / $0.100 / $0.200/s |
| `magi-2` | 1080p (4–30s, all ref media $0) | **$0.065/s** | $0.080 / N/A |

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

Import either workflow JSON from `workflows/` directly into ComfyUI:
- `workflows/seedance-2.5-draft-to-4k.json` — Estimate cost, block at `480p` draft (`$0.049/s`), and promote winners to `4k`.
- `workflows/kling-4.0-4k-hdr-commercial.json` — Native 4K HDR tabletop commercial with free audio reference support.

## Compliance & Support
- Reference media requires **Consented Character Continuity** (verifiable rights/consent for recognizable individuals).
- Docs: https://novamotion.ai/docs · Support: `support@novamotion.ai`
