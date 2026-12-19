"""
Resumable, atomic-write Cycles renderer with automatic GPU/OpenCL/CPU detection.
Usage:
  blender -b clean_scene.blend --python render_cycles.py -- <out_dir> <res_pct> <samples> <frames>
Example:
  blender -b clean_scene.blend --python render_cycles.py -- frames_raw 100 24 1-510
  blender -b clean_scene.blend --python render_cycles.py -- previews 50 12 30,135,225,315,420
"""
import os
import sys
import time
import bpy


def parse_frames(spec):
    frames = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            s, e = part.split("-", 1)
            frames.extend(range(int(s), int(e) + 1))
        else:
            frames.append(int(part))
    return frames


def setup_device(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev_type in ("OPTIX", "CUDA", "HIP", "ONEAPI", "OPENCL"):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == dev_type]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == dev_type)
                scene.cycles.device = "GPU"
                if dev_type == "OPENCL":
                    try:
                        import _cycles
                        scene.cycles.debug_opencl_mem_limit = 1500
                        _cycles.debug_flags_update(scene.as_pointer())
                    except Exception:
                        pass
                print(f"[CYCLES] Using GPU ({dev_type}): {[d.name for d in devs]}", flush=True)
                return dev_type
        except Exception:
            continue

    prefs.compute_device_type = "NONE"
    scene.cycles.device = "CPU"
    print("[CYCLES] Fallback to CPU + OpenImageDenoise", flush=True)
    return "CPU"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out_dir = argv[0]
    res_pct = int(argv[1])
    samples = int(argv[2])
    frames = parse_frames(argv[3])

    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_percentage = res_pct
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 15

    dev = setup_device(scene)
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass

    if dev == "OPENCL" and hasattr(scene.render, "tile_x"):
        scene.render.tile_x = 360
        scene.render.tile_y = 384

    t_start = time.time()
    for idx, f in enumerate(frames, 1):
        out_path = os.path.join(out_dir, f"{f:04d}.png")
        if os.path.exists(out_path):
            continue
        t0 = time.time()
        scene.frame_set(f)
        scene.cycles.seed = f
        tmp_path = out_path + ".tmp.png"
        scene.render.filepath = tmp_path
        bpy.ops.render.render(write_still=True)
        os.replace(tmp_path, out_path)
        print(f"FRAME {f:04d} ({idx}/{len(frames)}) {time.time() - t0:.1f}s", flush=True)

    print(f"ALLDONE in {time.time() - t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()
