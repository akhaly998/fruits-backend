"""
=============================================================================
 Freshness Analyzer — Qwen3-VL via DashScope API
 Sends a produce image to the Alibaba Cloud DashScope API and returns
 the raw text response for downstream parsing.
=============================================================================
"""

import base64
import io
import time

from openai import OpenAI
from PIL import Image

import config
from core.prompts import build_freshness_prompt


def _resize_image(img: Image.Image, max_side: int = 1280) -> Image.Image:
    """Resize image so the longest side <= max_side (saves bandwidth)."""
    w, h = img.size
    if max(w, h) <= max_side:
        return img
    scale = max_side / max(w, h)
    return img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)


def _pil_to_base64(img: Image.Image) -> str:
    """Convert a PIL Image to a base64-encoded JPEG string."""
    img = _resize_image(img)
    if img.mode == "RGBA":
        img = img.convert("RGB")
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def analyze(image: Image.Image) -> dict:
    """
    Run freshness analysis on a single produce image via DashScope Qwen3-VL API.

    Args:
        image: A PIL Image object.

    Returns:
        dict with keys:
          - raw_response (str): The model's raw text output.
          - latency_ms (float): Inference time in milliseconds.
    """
    if not config.DASHSCOPE_API_KEY:
        raise RuntimeError(
            "DASHSCOPE_API_KEY is not set. "
            "Please add it to your .env file."
        )

    client = OpenAI(
        api_key=config.DASHSCOPE_API_KEY,
        base_url=config.DASHSCOPE_BASE_URL,
        timeout=60,
    )

    img_b64 = _pil_to_base64(image)
    system_prompt, user_prompt = build_freshness_prompt()

    messages = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{img_b64}",
                    },
                },
                {"type": "text", "text": user_prompt},
            ],
        },
    ]

    start = time.perf_counter()

    try:
        response = client.chat.completions.create(
            model=config.QWEN_MODEL,
            messages=messages,
            max_tokens=config.MAX_TOKENS,
            temperature=config.TEMPERATURE,
        )
        raw = response.choices[0].message.content
    except Exception as exc:
        err = str(exc)
        if "401" in err or "invalid" in err.lower() and "key" in err.lower():
            raise RuntimeError(
                "Invalid DashScope API key. Check your DASHSCOPE_API_KEY in .env"
            ) from exc
        if "429" in err or "rate" in err.lower():
            raise RuntimeError(
                "DashScope rate limit exceeded. Please wait and try again."
            ) from exc
        if "timed out" in err.lower() or "timeout" in err.lower():
            raise RuntimeError(
                "DashScope API request timed out. Please try again."
            ) from exc
        raise

    elapsed = (time.perf_counter() - start) * 1000

    return {
        "raw_response": raw,
        "latency_ms": round(elapsed, 1),
    }
