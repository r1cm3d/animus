# 🎬 Animus

> *"What is the Animus? It's a window into your past. It uses your DNA to recreate memories... it allows you to relive them."* — Assassin's Creed

A minimal command-line tool that brings still images to life. Provide an image and a text prompt describing the desired motion, and Animus generates a short video using state-of-the-art open-source diffusion models running locally on your GPU.

## ✨ Features

- 🖼 **Image + prompt → video** in a single command
- 🦾 Powered by **Wan 2.2** (default) and other modern image-to-video models
- 🔌 Pluggable model backend via Hugging Face `diffusers`
- 💻 Runs **fully offline** after the initial model download — no API keys, no rate limits
- 📦 Single-binary CLI experience via `pip install -e .`
- 🎯 Output as `.mp4`, `.webm`, `.mov`, or `.gif`

## 🚀 Requirements

- Python 3.10 or newer
- NVIDIA GPU with at least **12 GB VRAM** (16 GB recommended)
- CUDA 12.x with a recent NVIDIA driver
- ~25 GB of free disk space for model weights and cache

> 💡 Animus has been developed and tested on an **NVIDIA RTX 4080 Super (16 GB)**. Lower-VRAM cards can use `--cpu-offload` at the cost of generation speed.

## 📦 Installation

```bash
git clone https://github.com/r1cm3d/animus.git
cd animus
python -m venv .venv
source .venv/bin/activate
make install
```

For development:

```bash
make install-dev
```

## 🎯 Usage

The simplest invocation:

```bash
animus generate \
    --image path/to/photo.jpg \
    --prompt "the woman slowly turns her head and smiles"
```

A more complete example:

```bash
animus generate \
    --image inputs/landscape.jpg \
    --prompt "wind blows through the trees, clouds drift slowly across the sky" \
    --output out/landscape.mp4 \
    --seed 42 \
    --steps 30 \
    --fps 24 \
    --num-frames 121
```

Run `animus generate --help` to see every available option.

### 🔧 Useful flags

| Flag | Purpose |
|------|---------|
| `--seed` | Make generations reproducible |
| `--cpu-offload` | Lower VRAM use at the cost of speed |
| `--model` | Pick a different Hugging Face model |
| `--cache-dir` | Where to store downloaded weights |
| `--steps` | Trade quality for speed (lower = faster) |

## 🧠 Supported Models

Any image-to-video pipeline available in `diffusers` should work. Confirmed working:

| Model | HF ID | VRAM | Notes |
|-------|-------|------|-------|
| **Wan 2.2 TI2V-5B** (default) | `Wan-AI/Wan2.2-TI2V-5B-Diffusers` | ~14 GB | 720p, image + text |
| Wan 2.1 I2V-14B 480P | `Wan-AI/Wan2.1-I2V-14B-480P-Diffusers` | ~12 GB | Lightweight |
| CogVideoX-5B I2V | `THUDM/CogVideoX-5b-I2V` | ~12 GB | Mature ecosystem |

## 🏗 Project Layout

```
animus/
├── pyproject.toml          # build config, dependencies, ruff & mypy settings
├── Makefile                # common dev tasks
├── README.md
├── src/
│   └── animus/
│       ├── __init__.py     # public API
│       ├── __main__.py     # python -m animus entrypoint
│       ├── cli.py          # argparse CLI
│       ├── config.py       # GenerationConfig dataclass with validation
│       └── pipeline.py     # AnimusPipeline wrapper around diffusers
└── examples/
    └── basic.sh
```

## 🛠 Development

```bash
make lint       # run ruff
make format     # auto-format
make typecheck  # run mypy in strict mode
make test       # run pytest
make clean      # remove build artifacts
```

## 📋 Limitations

- Output clips are short (~5 seconds at 24 fps with default settings)
- Quality of generated motion varies widely by prompt
- Complex multi-subject actions and fine-grained text instructions often fail
- First run downloads tens of gigabytes of model weights

## 🪪 License

MIT. See `LICENSE` for details.

## 🙏 Acknowledgements

- [Hugging Face `diffusers`](https://github.com/huggingface/diffusers) — the library that does the actual work
- [Alibaba Wan](https://github.com/Wan-Video) — open-source video diffusion models
- Ubisoft's **Assassin's Creed** series — for naming inspiration 🗡
