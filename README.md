# 3d-science-blender

Agent skill for creating accurate 3D science & medical animations with **Blender headless (`blender -b`) + Python (`bpy`) + Cycles GPU + Pillow + FFmpeg** — no AI pixel-diffusion, so anatomy, camera paths, and typography stay exact.

See [SKILL.md](SKILL.md) for the full 6-step workflow and [references/motion-patterns.md](references/motion-patterns.md) for camera/motion patterns and PBR studio recipes.

## Install

Clone or copy this folder into your agent skills directory:

- Antigravity / Codex / generic agents: `~/.agents/skills/3d-science-blender`
- Claude Code: `~/.claude/skills/3d-science-blender`

```bash
git clone https://github.com/Annie-246/3d-science-blender.git ~/.agents/skills/3d-science-blender
```

## Requirements

- **Blender** on `PATH` (or set `BLENDER=/path/to/blender`):
  - Blender 3.6–4.x for NVIDIA (`OPTIX`/`CUDA`), AMD RDNA (`HIP`), Intel Arc (`ONEAPI`), or CPU + OpenImageDenoise.
  - Blender 2.93 LTS for older OpenCL GPUs (`render_cycles.py` auto-detects `OPTIX → CUDA → HIP → ONEAPI → OPENCL → CPU`).
- **Python 3** with `Pillow` (`pip install Pillow`) for 2× supersampled callout/title overlays.
- **FFmpeg** on `PATH` for MP4 encoding.
- **3D Models (not included in this repo)**:
  - Human anatomy: [Z-Anatomy](https://github.com/Z-Anatomy/Models-of-human-anatomy) (`Startup.blend`, CC BY-SA 4.0 / derived from BodyParts3D).
  - Other science/engineering topics: CC0 / CC-BY models from NIH 3D, NASA 3D Resources, Sketchfab, or Poly Haven.

## Included Scripts

- `scripts/inspect_blend.py` — Inspect collections and individual mesh objects inside a `.blend` file before planning a shotlist.
- `scripts/render_cycles.py` — Resumable, atomic-write Cycles renderer with automatic GPU/OpenCL/CPU detection and OpenImageDenoise.
- `scripts/overlay_callout.py` — 2× supersampled Pillow helper for 3D-to-2D tracking callouts, end title cards, and attribution lines (supports Vietnamese & English).
