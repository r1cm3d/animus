from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

ModelId = Literal[
    "Wan-AI/Wan2.2-TI2V-5B-Diffusers",
    "Wan-AI/Wan2.1-I2V-14B-480P-Diffusers",
    "THUDM/CogVideoX-5b-I2V",
]

DEFAULT_MODEL: ModelId = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
DEFAULT_NEGATIVE_PROMPT = (
    "blurry, low quality, distorted, watermark, text, signature, deformed, ugly, bad anatomy"
)


@dataclass(frozen=True, slots=True)
class GenerationConfig:
    image_path: Path
    prompt: str
    output_path: Path
    model_id: ModelId = DEFAULT_MODEL
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT
    num_frames: int = 121
    num_inference_steps: int = 30
    guidance_scale: float = 5.0
    fps: int = 24
    width: int = 1280
    height: int = 704
    seed: int | None = None
    enable_cpu_offload: bool = False
    cache_dir: Path | None = field(default=None)

    def __post_init__(self) -> None:
        if not self.image_path.exists():
            raise FileNotFoundError(f"Input image not found: {self.image_path}")
        if not self.prompt.strip():
            raise ValueError("Prompt must not be empty")
        if self.num_frames < 1:
            raise ValueError(f"num_frames must be >= 1, got {self.num_frames}")
        if self.num_inference_steps < 1:
            raise ValueError(f"num_inference_steps must be >= 1, got {self.num_inference_steps}")
        if self.fps < 1:
            raise ValueError(f"fps must be >= 1, got {self.fps}")
        if self.guidance_scale < 0:
            raise ValueError(f"guidance_scale must be >= 0, got {self.guidance_scale}")
        if self.width % 8 != 0 or self.height % 8 != 0:
            raise ValueError(
                f"width and height must be multiples of 8, got {self.width}x{self.height}"
            )
