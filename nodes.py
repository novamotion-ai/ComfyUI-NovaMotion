import json
import math
import os
import tempfile
import time
import urllib.error
import urllib.request
import uuid

# Verified Standard Anchor USD/sec rates (synced with shared/catalog.json, checked 2026-12-16)
PHASE1_RATES = {
    "kling-4.5": {
        "no_ref": {"480p": 0.050, "1080p": 0.179},
        "with_ref": {"480p": 0.050, "1080p": 0.179},
        "formula_with_ref": "output_sec",
        "max_billable": 45,
    },
    "seedance-2.5": {
        "no_ref": {"480p": 0.072, "720p": 0.159, "1080p": 0.399, "4k": 0.649},
        "with_ref": {"480p": 0.045, "720p": 0.099, "1080p": 0.279, "4k": 0.439},
        "draft": {"480p": 0.059},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 50,
    },
    "seedance-2.5-flash": {
        "no_ref": {"480p": 0.048, "720p": 0.105},
        "with_ref": {"480p": 0.030, "720p": 0.066},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 50,
    },
    "seedance-2.0": {
        "no_ref": {"480p": 0.049, "720p": 0.105, "1080p": 0.259, "4k": 0.549},
        "with_ref": {"480p": 0.030, "720p": 0.064, "1080p": 0.159, "4k": 0.339},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 30,
    },
    "seedance-2.0-fast": {
        "no_ref": {"480p": 0.039, "720p": 0.079},
        "with_ref": {"480p": 0.024, "720p": 0.048},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 30,
    },
    "seedance-2.0-mini": {
        "no_ref": {"480p": 0.028, "720p": 0.052},
        "with_ref": {"480p": 0.019, "720p": 0.032},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 30,
    },
    "kling-4.0": {
        "no_ref": {"720p": 0.119, "1080p": 0.179, "4k": 0.399},
        "with_ref": {"720p": 0.119, "1080p": 0.179, "4k": 0.399},
        "formula_with_ref": "d_plus_max_d_ceil_ref",
        "max_billable": 60,
    },
    "kling-4.0-flash": {
        "no_ref": {"720p": 0.069},
        "with_ref": {"720p": 0.069},
        "formula_with_ref": "d_plus_max_d_ceil_ref",
        "max_billable": 40,
    },
    "happywan": {
        "no_ref": {"480p": 0.035, "720p": 0.070, "1080p": 0.140},
        "with_ref": {"480p": 0.035, "720p": 0.070, "1080p": 0.140},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 90,
    },
    "happywan-prime": {
        "no_ref": {"480p": 0.050, "720p": 0.099, "1080p": 0.199},
        "with_ref": {"480p": 0.050, "720p": 0.099, "1080p": 0.199},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 90,
    },
    "wan-3.0": {
        "no_ref": {"480p": 0.035, "720p": 0.069, "1080p": 0.139},
        "with_ref": {"480p": 0.035, "720p": 0.069, "1080p": 0.139},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 45,
    },
    "wan-3.0-prime": {
        "no_ref": {"480p": 0.049, "720p": 0.099, "1080p": 0.199},
        "with_ref": {"480p": 0.049, "720p": 0.099, "1080p": 0.199},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 45,
    },
    "magi-2": {
        "no_ref": {"1080p": 0.065},
        "with_ref": {"1080p": 0.065},
        "formula_with_ref": "output_plus_ceil_ref_sec",
        "max_billable": 60,
    },
}

ALL_MODELS = list(PHASE1_RATES.keys())


def estimate_phase1_usd(model, resolution, duration_sec, has_ref_video=False, ref_video_sec=0.0, draft=False):
    spec = PHASE1_RATES.get(model)
    if not spec:
        return 0.0, int(duration_sec), 0.0
    d = max(1, int(math.ceil(float(duration_sec))))
    r = max(0, int(math.ceil(float(ref_video_sec)))) if has_ref_video else 0

    if draft and "draft" in spec and resolution in spec["draft"]:
        rate = spec["draft"][resolution]
        billed = d
    elif has_ref_video and resolution in spec["with_ref"]:
        rate = spec["with_ref"][resolution]
        formula = spec["formula_with_ref"]
        if formula == "output_plus_ceil_ref_sec":
            billed = d + r
        elif formula == "d_plus_max_d_ceil_ref":
            billed = d + max(d, r) if r > 0 else d
        else:
            billed = d
        billed = min(billed, spec["max_billable"])
    else:
        rate = spec["no_ref"].get(resolution, next(iter(spec["no_ref"].values())))
        billed = d

    return round(billed * rate, 4), billed, rate


def _http_json(url, token, method="GET", payload=None, extra_headers=None, timeout=60):
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "User-Agent": "ComfyUI-NovaMotion/1.0.0",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            err = json.loads(raw).get("error", {})
            msg = err.get("message") or f"HTTP {e.code}"
            code = err.get("code") or "api_error"
            raise RuntimeError(f"Nova Motion API error [{code}] (HTTP {e.code}): {msg}") from e
        except json.JSONDecodeError:
            raise RuntimeError(f"Nova Motion API HTTP {e.code}: {raw[:240]}") from e


def _resolve_output_dir(custom_dir=""):
    if custom_dir and custom_dir.strip():
        out = os.path.abspath(custom_dir.strip())
        os.makedirs(out, exist_ok=True)
        return out
    try:
        import folder_paths  # Provided when running inside ComfyUI

        out = os.path.join(folder_paths.get_output_directory(), "novamotion")
        os.makedirs(out, exist_ok=True)
        return out
    except ImportError:
        out = os.path.join(tempfile.gettempdir(), "novamotion_comfyui")
        os.makedirs(out, exist_ok=True)
        return out


def _download_mp4(url, token, dest_path, send_auth=False):
    headers = {"User-Agent": "ComfyUI-NovaMotion/1.0.0"}
    if send_auth and token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=180) as resp, open(dest_path, "wb") as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            f.write(chunk)
    return dest_path


def _poll_native_generation(root, token, task_id, timeout_sec=900):
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        cur = _http_json(f"{root}/v1/videos/generations/{task_id}", token, method="GET", timeout=30)
        status = str(cur.get("status") or "").lower()
        if status in ("succeeded", "completed"):
            video_url = (cur.get("output") or {}).get("video_url") or cur.get("video_url") or ""
            billable_sec = cur.get("billable_seconds")
            return cur, video_url, billable_sec
        if status == "failed":
            err = (cur.get("error") or {}).get("message", "Generation failed ($0.00 charged; full refund issued)")
            raise RuntimeError(f"Nova Motion job {task_id} failed: {err}")
        time.sleep(3.0)
    raise TimeoutError(f"Timed out waiting for Nova Motion job {task_id}")


class NovaMotionCostEstimateNode:
    """Offline pre-run USD estimator matching Nova Motion Phase 1 verified catalog rates."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (ALL_MODELS, {"default": "seedance-2.5"}),
                "resolution": (["480p", "720p", "1080p", "4k"], {"default": "720p"}),
                "duration": ("INT", {"default": 5, "min": 2, "max": 30, "step": 1}),
                "has_reference_video": ("BOOLEAN", {"default": False}),
                "reference_video_sec": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 30.0, "step": 0.5}),
                "draft": ("BOOLEAN", {"default": False}),
            }
        }

    RETURN_TYPES = ("FLOAT", "INT", "STRING")
    RETURN_NAMES = ("estimated_usd", "billable_seconds", "summary")
    FUNCTION = "estimate"
    CATEGORY = "Nova Motion"

    def estimate(self, model, resolution, duration, has_reference_video, reference_video_sec, draft):
        est_usd, billed_sec, rate = estimate_phase1_usd(
            model=model,
            resolution=resolution,
            duration_sec=duration,
            has_ref_video=has_reference_video,
            ref_video_sec=reference_video_sec,
            draft=draft,
        )
        summary = f"{model} ({resolution}{', draft' if draft else ''}): {billed_sec}s × ${rate:.3f}/s = ${est_usd:.4f} USD"
        return (est_usd, billed_sec, summary)


class NovaMotionVideoGenerateNode:
    """Official ComfyUI node for Nova Motion native API (`POST /v1/videos/generations`)."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": (ALL_MODELS, {"default": "seedance-2.5"}),
                "prompt": ("STRING", {"multiline": True, "default": ""}),
                "resolution": (["480p", "720p", "1080p", "4k"], {"default": "720p"}),
                "aspect_ratio": (["16:9", "9:16", "1:1", "4:3", "3:4", "21:9", "adaptive"], {"default": "16:9"}),
                "duration": ("INT", {"default": 5, "min": 2, "max": 30, "step": 1}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "hdr": ("BOOLEAN", {"default": False}),
                "draft": ("BOOLEAN", {"default": False}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "api_key": ("STRING", {"default": ""}),
                "base_url": ("STRING", {"default": "https://api.novamotion.ai"}),
                "reference_image_url": ("STRING", {"default": ""}),
                "reference_video_url": ("STRING", {"default": ""}),
                "reference_audio_url": ("STRING", {"default": ""}),
                "output_dir": ("STRING", {"default": ""}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_path", "video_url", "task_id", "estimated_usd")
    FUNCTION = "generate"
    CATEGORY = "Nova Motion"

    def generate(
        self,
        model,
        prompt,
        resolution,
        aspect_ratio,
        duration,
        generate_audio,
        hdr,
        draft,
        download_mp4,
        api_key="",
        base_url="https://api.novamotion.ai",
        reference_image_url="",
        reference_video_url="",
        reference_audio_url="",
        output_dir="",
    ):
        token = api_key.strip() or os.environ.get("NOVAMOTION_API_KEY", "").strip()
        if not token:
            raise RuntimeError("Set api_key input or NOVAMOTION_API_KEY environment variable.")

        payload = {
            "model": model,
            "prompt": prompt,
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
            "duration": int(duration),
        }
        if model != "kling-4.0-flash":
            payload["generate_audio"] = bool(generate_audio)
        if hdr and model == "kling-4.0":
            payload["hdr"] = True
        if draft and model == "seedance-2.5":
            payload["draft"] = True
            payload["resolution"] = "480p"

        has_ref_video = False
        if reference_image_url.strip():
            payload["reference_images"] = [u.strip() for u in reference_image_url.split(",") if u.strip()]
        if reference_video_url.strip():
            payload["reference_videos"] = [u.strip() for u in reference_video_url.split(",") if u.strip()]
            has_ref_video = len(payload["reference_videos"]) > 0
        if reference_audio_url.strip():
            payload["reference_audios"] = [u.strip() for u in reference_audio_url.split(",") if u.strip()]

        root = base_url.rstrip("/")
        job = _http_json(
            f"{root}/v1/videos/generations",
            token,
            method="POST",
            payload=payload,
            extra_headers={"Idempotency-Key": str(uuid.uuid4())},
            timeout=60,
        )
        task_id = job["id"]
        _, video_url, billable_sec = _poll_native_generation(root, token, task_id)

        est_usd, _, _ = estimate_phase1_usd(
            model=model,
            resolution=payload["resolution"],
            duration_sec=billable_sec or duration,
            has_ref_video=has_ref_video,
            draft=bool(payload.get("draft")),
        )

        local_path = ""
        if download_mp4 and video_url:
            out_folder = _resolve_output_dir(output_dir)
            safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in str(task_id))
            local_path = os.path.join(out_folder, f"{model}_{safe_id}.mp4")
            _download_mp4(video_url, token, local_path, send_auth=False)

        return (local_path, video_url, str(task_id), f"${est_usd:.4f}")


class NovaMotionDraftPromoteNode:
    """Promote an approved Seedance 2.5 480p draft task_id directly to 1080p or 4K master."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "draft_task_id": ("STRING", {"default": ""}),
                "target_resolution": (["1080p", "4k"], {"default": "4k"}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "api_key": ("STRING", {"default": ""}),
                "base_url": ("STRING", {"default": "https://api.novamotion.ai"}),
                "output_dir": ("STRING", {"default": ""}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_path", "video_url", "task_id")
    FUNCTION = "promote"
    CATEGORY = "Nova Motion"

    def promote(
        self,
        draft_task_id,
        target_resolution,
        download_mp4,
        api_key="",
        base_url="https://api.novamotion.ai",
        output_dir="",
    ):
        token = api_key.strip() or os.environ.get("NOVAMOTION_API_KEY", "").strip()
        if not token:
            raise RuntimeError("Set api_key input or NOVAMOTION_API_KEY environment variable.")
        if not draft_task_id.strip():
            raise RuntimeError("draft_task_id from a completed Seedance 2.5 480p draft is required.")

        root = base_url.rstrip("/")
        payload = {
            "model": "seedance-2.5",
            "mode": "draft_promote",
            "draft_task_id": draft_task_id.strip(),
            "resolution": target_resolution,
        }
        job = _http_json(
            f"{root}/v1/videos/generations",
            token,
            method="POST",
            payload=payload,
            extra_headers={"Idempotency-Key": str(uuid.uuid4())},
            timeout=60,
        )
        task_id = job["id"]
        _, video_url, _ = _poll_native_generation(root, token, task_id)

        local_path = ""
        if download_mp4 and video_url:
            out_folder = _resolve_output_dir(output_dir)
            safe_id = "".join(c if c.isalnum() or c in "-_" else "_" for c in str(task_id))
            local_path = os.path.join(out_folder, f"seedance-2.5_{target_resolution}_{safe_id}.mp4")
            _download_mp4(video_url, token, local_path, send_auth=False)

        return (local_path, video_url, str(task_id))


NODE_CLASS_MAPPINGS = {
    "NovaMotionVideoGenerate": NovaMotionVideoGenerateNode,
    "NovaMotionDraftPromote": NovaMotionDraftPromoteNode,
    "NovaMotionCostEstimate": NovaMotionCostEstimateNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "NovaMotionVideoGenerate": "Nova Motion Video Generator",
    "NovaMotionDraftPromote": "Nova Motion Draft → 1080p/4K Promote",
    "NovaMotionCostEstimate": "Nova Motion Pre-Run USD Estimator",
}
