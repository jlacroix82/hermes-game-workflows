#!/usr/bin/env python3
"""Check the shipped generator and actual binary keyframe values."""
import json, struct, os, sys, subprocess, tempfile, hashlib
from pathlib import Path

from harbor import generate_harbor

def assert_seeds_identical():
    """Assert 32 seeds identical on repeat, 32 distinct json."""
    results = {}
    for seed in range(32):
        r1 = generate_harbor(seed)
        r2 = generate_harbor(seed)
        assert r1 == r2, f"Seed {seed} not identical on repeat"
        results[seed] = json.dumps(r1, sort_keys=True)
    hashes = set(v for v in results.values())
    assert len(hashes) == 32, f"Expected 32 distinct json, got {len(hashes)}"
    print("✓ 32 seeds identical on repeat, 32 distinct json")

def assert_boxes_valid():
    """Assert boxes [x,y,z,width,height,depth,color,glow] len<480, no overlap, bounds."""
    for seed in range(32):
        data = generate_harbor(seed)
        boxes = data
        assert len(boxes) < 480, f"Seed {seed}: box count {len(boxes)} >= 480"
        for b in boxes:
            x, y, z, w, h, d, color, glow = b
            assert len(b) == 8, f"Box must have 8 fields"
            assert not (abs(x)<7+w/2 and abs(z)<3+d/2 and y+h/2>.001 and y-h/2<2.4), (seed,b)
    print("✓ boxes valid: len<480, bounds ok, no overlap")

def parse_glb_json_chunk(path, offset=12):
    """Parse GLB json chunk at offset 20."""
    with open(path, 'rb') as f:
        magic = struct.unpack('<I', f.read(4))[0]
        assert magic == 0x46546C67, "Not a GLB file"
        version = struct.unpack('<I', f.read(4))[0]
        length = struct.unpack('<I', f.read(4))[0]
        # First chunk header at offset 12, but we parse json chunk at offset 20
        f.seek(offset)
        chunk_length = struct.unpack('<I', f.read(4))[0]
        chunk_type = struct.unpack('<I', f.read(4))[0]
        assert chunk_type == 0x4E4F534A, "Chunk is not JSON"
        json_data = json.loads(f.read(chunk_length))
    return json_data

def assert_glb_structure(glb_path):
    """Assert skins and at least 5 joints and animations."""
    glb_json = parse_glb_json_chunk(glb_path)
    assert "skins" in glb_json, "No skins in GLB"
    skin = glb_json["skins"][0]
    joints = skin.get("joints", [])
    assert len(joints) >= 5, f"Expected >=5 joints, got {len(joints)}"
    assert "animations" in glb_json, "No animations in GLB"
    assert len(glb_json["animations"]) >= 1, "No animation entries"
    print(f"✓ GLB: skins present, {len(joints)} joints, {len(glb_json['animations'])} animations")
    return glb_json

def get_rotation_accessor_data(glb_path, glb_json):
    """Extract rotation accessor binary slices from GLB."""
    with open(glb_path, 'rb') as f:
        # Find BIN chunk
        f.seek(12)
        chunk_len = struct.unpack('<I', f.read(4))[0]
        chunk_type = struct.unpack('<I', f.read(4))[0]
        f.seek(20 + chunk_len)
        chunk_len, chunk_type = struct.unpack('<II', f.read(8))
        assert chunk_type == 0x004E4942
        bin_data = f.read(chunk_len)

    # Get first animation's rotation channels
    anim = glb_json["animations"][0]
    rot_indices = []
    for ch in anim["channels"]:
        if "rotation" in ch["target"].get("path", ""):
            anim_sampler = anim["samplers"][ch["sampler"]]
            rot_indices.append(anim_sampler["output"])

    slices = []
    for acc_idx in rot_indices:
        acc = glb_json["accessors"][acc_idx]
        bv = acc["bufferView"]
        byte_offset = glb_json["bufferViews"][bv].get("byteOffset", 0)
        count = acc["count"]
        assert acc["type"]=="VEC4" and acc["componentType"]==5126
        comp_size = 16
        start = byte_offset + acc.get("byteOffset", 0)
        end = start + count * comp_size
        slices.append(bin_data[start:end])
    return slices

def run_courier_in_tempdir():
    """Run courier.py in tempdir via subprocess with blender."""
    courier_path = Path(os.path.abspath("courier.py"))
    assert courier_path.exists(), f"courier.py not found at {courier_path}"
    with tempfile.TemporaryDirectory() as tempdir:
        result = subprocess.run(
            ['blender', '-t', '3', '-b', '--factory-startup',
             '--python-exit-code', '1', '-P', str(courier_path),
             '--', '[[1,5,-5,-10,10],[12,-5,5,10,-10],[24,5,-5,-10,10]]'],
            cwd=tempdir, check=True, timeout=40
        )
        # Find generated GLB in tempdir
        glb_files = list(Path(tempdir).glob("*.glb"))
        assert len(glb_files) > 0, "No GLB generated in tempdir"
        return glb_files[0].read_bytes()

def main():
    assert_seeds_identical()
    assert_boxes_valid()

    # Parse cwd courier.glb
    courier_glb = Path("courier.glb")
    assert courier_glb.exists(), "courier.glb not found in cwd"
    glb_json = assert_glb_structure(courier_glb)
    rot_slices_1 = get_rotation_accessor_data(courier_glb, glb_json)

    # Generate second in tempdir via subprocess
    second_glb = Path(os.environ["PIER_OUTPUT"]) / "alternate.glb"
    second_glb.write_bytes(run_courier_in_tempdir())
    glb_json_2 = assert_glb_structure(second_glb)
    rot_slices_2 = get_rotation_accessor_data(second_glb, glb_json_2)

    # Verify rotation binary output accessor slices differ
    assert len(rot_slices_1) > 0 and len(rot_slices_2) > 0, "No rotation slices found"
    assert len(rot_slices_1) == len(rot_slices_2), "Rotation slice count mismatch"
    assert sum(a != b for a,b in zip(rot_slices_1,rot_slices_2)) >= 4
    print("✓ rotation accessor slices differ between runs")

    # Verify skin joint names identical
    joints_1 = glb_json["skins"][0]["joints"]
    joints_2 = glb_json_2["skins"][0]["joints"]
    names_1 = [glb_json["nodes"][j].get("name", "") for j in joints_1]
    names_2 = [glb_json_2["nodes"][j].get("name", "") for j in joints_2]
    assert names_1 == names_2, f"Joint names differ:\n  {names_1}\n  {names_2}"
    print("✓ skin joint names identical across runs")
    print("All assertions passed.")

if __name__ == "__main__":
    main()
