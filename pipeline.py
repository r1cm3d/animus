from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Any

import torch
from diffusers.utils import export_to_video, load_image

from animus.config import GenerationConfig

if TYPE_CHECKING:
    from PIL.Image import Image

logger = logging.getLogger(__name__)


class AnimusPipeline:
    def __init__(
        self,
        model_id: str,
        device: str | None = None,
        dtype: torch.dtype = torch.bfloat16,
        cache_dir: Path | None = None,
        enable_cpu_offload: bool = False,
    ) -> None:
        self.model_id = model_id
        self.device = device or self._detect_device()
        self.dtype = dtype
        self.cache_dir = cache_dir
        self.enable_cpu_offload = enable_cpu_offload
        self._pipeline: Any = None

    @staticmethod
    def _detect_device() -> str:
        if torch.cuda.is_available():
            return "cuda"
        if torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    def load(self) -> None:
        from diffusers import DiffusionPipeline

        logger.info("Loading model '%s' on %s", self.model_id, self.device)

        kwargs: dict[str, Any] = {"torch_dtype": self.dtype}
        if self.cache_dir is not None:
            kwargs["cache_dir"] = str(self.cache_dir)

        pipeline = DiffusionPipeline.from_pretrained(self.model_id, **kwargs)

        if self.enable_cpu_offload and self.device == "cuda":
            logger.info("Enabling CPU offload to reduce VRAM usage")
            pipeline.enable_model_cpu_offload()
        else:
            pipeline = pipeline.to(self.device)

        pipeline.set_progress_bar_config(disable=False)
        self._pipeline = pipeline
        logger.info("Model loaded successfully")

    def generate(self, config: GenerationConfig) -> None:
        if self._pipeline is None:
            raise RuntimeError("Pipeline not loaded. Call load() first.")

        image = self._prepare_image(config.image_path, config.width, config.height)
        generator = self._build_generator(config.seed)

        logger.info("Generating %d frames at %dx%d", config.num_frames, config.width, config.height)
        result = self._pipeline(
            image=image,
            prompt=config.prompt,
            negative_prompt=config.negative_prompt,
            num_frames=config.num_frames,
            num_inference_steps=config.num_inference_steps,
            guidance_scale=config.guidance_scale,
            width=config.width,
            height=config.height,
            generator=generator,
        )

        frames = result.frames[0]
        self._export(frames, config.output_path, config.fps)
        logger.info("Saved video to %s", config.output_path)

    @staticmethod
    def _prepare_image(path: Path, width: int, height: int) -> Image:
        image = load_image(str(path))
        return image.resize((width, height))

    def _build_generator(self, seed: int | None) -> torch.Generator | None:
        if seed is None:
            return None
        generator_device = "cpu" if self.enable_cpu_offload else self.device
        return torch.Generator(device=generator_device).manual_seed(seed)

    @staticmethod
    def _export(frames: list[Image], output_path: Path, fps: int) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        suffix = output_path.suffix.lower()
        if suffix in {".mp4", ".webm", ".mov"}:
            export_to_video(frames, str(output_path), fps=fps)
        elif suffix == ".gif":
            AnimusPipeline._export_gif(frames, output_path, fps)
        else:
            raise ValueError(
                f"Unsupported output format '{suffix}'. Use .mp4, .webm, .mov, or .gif"
            )

    @staticmethod
    def _export_gif(frames: list[Image], output_path: Path, fps: int) -> None:
        import imageio

        duration_ms = int(1000 / fps)
        imageio.mimsave(
            str(output_path),
            frames,
            duration=duration_ms,
            loop=0,
        )
