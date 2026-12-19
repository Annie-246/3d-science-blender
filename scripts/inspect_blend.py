"""
Inspect collections and mesh objects inside a .blend file.
Usage:
  blender -b Startup.blend --python inspect_blend.py -- --query "heart,valve,aorta" --limit 80
"""
import argparse
import sys
import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--query", default="", help="Comma-separated case-insensitive keywords")
    p.add_argument("--limit", type=int, default=80, help="Max objects to print")
    return p.parse_args(argv)


def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    center = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2))
    size = Vector((max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)))
    return center, size


def main():
    args = parse_args()
    keywords = [k.strip().lower() for k in args.query.split(",") if k.strip()]

    print(f"=== COLLECTIONS ({len(bpy.data.collections)}) ===")
    for c in bpy.data.collections:
        if not keywords or any(k in c.name.lower() for k in keywords):
            print(f"  [COL] {c.name} (objects={len(c.objects)})")

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    matched = [
        o for o in meshes
        if not keywords or any(k in o.name.lower() for k in keywords)
    ]
    print(f"\n=== MATCHED MESHES ({len(matched)} / {len(meshes)} total) ===")
    for o in matched[: args.limit]:
        center, size = world_bbox(o)
        cols = [c.name for c in o.users_collection]
        print(
            f"  [MESH] {o.name} | verts={len(o.data.vertices)} "
            f"| center=({center.x:.3f},{center.y:.3f},{center.z:.3f}) "
            f"| size=({size.x:.3f},{size.y:.3f},{size.z:.3f}) | cols={cols[:2]}"
        )
    if len(matched) > args.limit:
        print(f"  ... ({len(matched) - args.limit} more omitted; refine --query or raise --limit)")


if __name__ == "__main__":
    main()
