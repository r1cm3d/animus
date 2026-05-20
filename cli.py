from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

from animus import __version__
from animus.config import DEFAULT_MODEL, DEFAULT_NEGATIVE_PROMPT, GenerationConfig
from animus.pipeline import AnimusPipeline

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="animus",
        description="Generate short videos from an image and a prompt using local diffusion.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"animus {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    _add_generate_parser(subparsers)
    return parser


def _add_generate_parser(subparsers: argparse._SubParsersAction) -> None:
    generate = subparsers.add_parser(
        "generate",
        help="Generate a video from an image and a prompt",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    generate.add_argument("-i", "--image", type=Path, required=True, help="Path to the input image")
    generate.add_argument(
        "-p", "--prompt", type=str, required=True, help="Text prompt describing desired motion"
    )
    generate.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output.mp4"),
        help="Output video path (.mp4, .webm, .mov, .gif)",
    )
    generate.add_argument(
        "-n",
        "--negative-prompt",
        type=str,
        default=DEFAULT_NEGATIVE_PROMPT,
        help="Negative prompt to discourage unwanted elements",
    )
    generate.add_argument(
        "-m", "--model", type=str, default=DEFAULT_MODEL, help="Hugging Face model ID"
    )
    generate.add_argument(
        "--num-frames", type=int, default=121, help="Number of frames to generate"
    )
    generate.add_argument("--steps", type=int, default=30, help="Number of inference steps")
    generate.add_argument(
        "--guidance-scale",
        type=float,
        default=5.0,
        help="Classifier-free guidance strength",
    )
    generate.add_argument("--fps", type=int, default=24, help="Output video frames per second")
    generate.add_argument("--width", type=int, default=1280, help="Output width in pixels")
    generate.add_argument("--height", type=int, default=704, help="Output height in pixels")
    generate.add_argument("--seed", type=int, default=None, help="Seed for reproducibility")
    generate.add_argument(
        "--cpu-offload",
        action="store_true",
        help="Offload model parts to CPU to reduce VRAM (slower)",
    )
    generate.add_argument(
        "--cache-dir",
        type=Path,
        default=None,
        help="Directory to cache downloaded model weights",
    )
    generate.add_argument("-v", "--verbose", action="store_true", help="Enable verbose logging")


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def _run_generate(args: argparse.Namespace) -> int:
    _setup_logging(args.verbose)

    try:
        config = GenerationConfig(
            image_path=args.image,
            prompt=args.prompt,
            output_path=args.output,
            model_id=args.model,
            negative_prompt=args.negative_prompt,
            num_frames=args.num_frames,
            num_inference_steps=args.steps,
            guidance_scale=args.guidance_scale,
            fps=args.fps,
            width=args.width,
            height=args.height,
            seed=args.seed,
            enable_cpu_offload=args.cpu_offload,
            cache_dir=args.cache_dir,
        )
    except (FileNotFoundError, ValueError) as exc:
        logger.error("Invalid configuration: %s", exc)
        return 2

    pipeline = AnimusPipeline(
        model_id=config.model_id,
        cache_dir=config.cache_dir,
        enable_cpu_offload=config.enable_cpu_offload,
    )

    try:
        pipeline.load()
        pipeline.generate(config)
    except KeyboardInterrupt:
        logger.warning("Interrupted by user")
        return 130
    except Exception as exc:
        logger.exception("Generation failed: %s", exc)
        return 1

    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "generate":
        return _run_generate(args)

    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
