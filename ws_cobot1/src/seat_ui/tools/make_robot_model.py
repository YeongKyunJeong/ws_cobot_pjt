"""
웹 화면 로봇 시뮬레이션용 모델 만들기: 팀 URDF (M0609 + RG2) → robot_model.json · robot_model.bin.

로봇 모양 · 관절 위치는 URDF 그대로 씁니다 (m0609_rg2_bringup/xacro/my_m0609_rg2.urdf.xacro를
xacro로 펼침). 메시(DAE · STL)는 브라우저가 가볍게 그리도록 격자로 묶어 삼각형 수를 줄이고,
좌표를 0.2 mm 단위 정수(int16)로 담습니다. 웹 화면(robot3d.js)이 이 두 파일만 읽습니다.

URDF나 메시가 바뀌면 다시 만듭니다 (ws_dsr를 source한 터미널에서):

    source ~/ws_cobot_pjt/ws_dsr/install/setup.bash
    python3 tools/make_robot_model.py            # seat_ui/web/static/ 에 씀

메시 저작권: Doosan Robotics dsr_description2 (Apache 2.0), OnRobot onrobot_rg_description (MIT).
"""

import argparse
import json
import math
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'seat_ui' / 'web' / 'static'
XACRO = 'm0609_rg2_bringup', 'xacro/my_m0609_rg2.urdf.xacro'
STEP_M = 0.0002         # 좌표 정수 단위 (0.2 mm)
GRID_M = 0.0012         # 메시 줄이기 격자 (1.2 mm 안의 꼭짓점을 하나로)
COLLADA = '{http://www.collada.org/2005/11/COLLADASchema}'


def share(pkg):
    out = subprocess.run(['ros2', 'pkg', 'prefix', pkg], check=True, capture_output=True,
                         text=True).stdout.strip()
    return Path(out) / 'share' / pkg


def mesh_path(url):
    assert url.startswith('package://'), url
    pkg, rest = url[len('package://'):].split('/', 1)
    return share(pkg) / rest


def floats(text):
    return [float(v) for v in (text or '').split()]


# ---------------------------------------------------------------- 메시 읽기
def read_stl(path):
    """이진 STL → [(꼭짓점 (n, 3), 삼각형 (m, 3), 색 또는 None)]."""
    data = path.read_bytes()
    n = int.from_bytes(data[80:84], 'little')
    rec = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    tri = np.frombuffer(data, rec, count=n, offset=84)['v'].reshape(-1, 3).astype(float)
    return [(tri, np.arange(len(tri)).reshape(-1, 3), None)]


def read_dae(path):
    """
    Collada → [(꼭짓점, 삼각형, 색)]. 장면 노드의 matrix를 꼭짓점에 곱하고 재질 diffuse를 색으로.

    단위는 <unit meter>를 곱합니다 (URDF의 scale은 따로 곱함).
    """
    root = ET.parse(path).getroot()
    c = COLLADA
    unit = root.find(f'{c}asset/{c}unit')
    meter = float(unit.get('meter', '1')) if unit is not None else 1.0
    effects = {}
    for e in root.iter(f'{c}effect'):
        d = e.find(f'.//{c}diffuse/{c}color')
        effects['#' + e.get('id')] = floats(d.text)[:3] if d is not None else None
    materials = {}
    for m in root.iter(f'{c}material'):
        inst = m.find(f'{c}instance_effect')
        materials['#' + m.get('id')] = effects.get(inst.get('url')) if inst is not None else None
    geometries = {'#' + g.get('id'): g for g in root.iter(f'{c}geometry')}
    parts = []

    def walk(node, parent):
        m = node.find(f'{c}matrix')
        t = parent @ (np.array(floats(m.text)).reshape(4, 4) if m is not None else np.eye(4))
        for inst in node.findall(f'{c}instance_geometry'):
            binds = {b.get('symbol'): b.get('target')
                     for b in inst.iter(f'{c}instance_material')}
            parts.extend(geometry(geometries[inst.get('url')], t, binds))
        for child in node.findall(f'{c}node'):
            walk(child, t)

    def geometry(g, t, binds):
        mesh = g.find(f'{c}mesh')
        sources = {'#' + s.get('id'): s for s in mesh.findall(f'{c}source')}
        verts = mesh.find(f'{c}vertices')
        pos_src = verts.find(f"{c}input[@semantic='POSITION']").get('source')
        pos = np.array(floats(sources[pos_src].find(f'{c}float_array').text)).reshape(-1, 3)
        pos = (np.c_[pos, np.ones(len(pos))] @ t.T)[:, :3] * meter
        out = []
        for tris in mesh.findall(f'{c}triangles'):
            inputs = tris.findall(f'{c}input')
            stride = max(int(i.get('offset', 0)) for i in inputs) + 1
            voff = int(next(i for i in inputs if i.get('semantic') == 'VERTEX').get('offset'))
            p = np.array(tris.find(f'{c}p').text.split(), dtype=np.int64)
            idx = p.reshape(-1, stride)[:, voff].reshape(-1, 3)
            color = materials.get(binds.get(tris.get('material'), ''))
            out.append((pos, idx, color))
        return out

    for scene in root.iter(f'{c}visual_scene'):
        for node in scene.findall(f'{c}node'):
            walk(node, np.eye(4))
    return parts


def simplify(v, f, grid):
    """격자 안의 꼭짓점을 하나로 묶고, 찌그러진 · 겹친 삼각형을 버립니다 (vertex clustering)."""
    key = np.floor(v / grid).astype(np.int64)
    _, inv, counts = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    nv = np.zeros((len(counts), 3))
    np.add.at(nv, inv, v)
    nv /= counts[:, None]
    nf = inv[f]
    ok = (nf[:, 0] != nf[:, 1]) & (nf[:, 1] != nf[:, 2]) & (nf[:, 0] != nf[:, 2])
    nf = nf[ok]
    nf = np.unique(np.sort(nf, axis=1), axis=0, return_index=True)[1]
    nf = inv[f][ok][np.sort(nf)]
    used, nf = np.unique(nf, return_inverse=True)
    return nv[used], nf.reshape(-1, 3)


# ---------------------------------------------------------------- URDF
def origin(el):
    o = el.find('origin') if el is not None else None
    xyz = floats(o.get('xyz')) if o is not None and o.get('xyz') else [0.0, 0.0, 0.0]
    rpy = floats(o.get('rpy')) if o is not None and o.get('rpy') else [0.0, 0.0, 0.0]
    return xyz, rpy


def rpy_matrix(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), \
        math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def build(urdf_text, grid):
    robot = ET.fromstring(urdf_text)
    materials = {m.get('name'): floats(m.find('color').get('rgba'))[:3]
                 for m in robot.iter('material')
                 if m.get('name') and m.find('color') is not None}
    links, meshes, blob = {}, [], bytearray()
    cache = {}
    for link in robot.findall('link'):
        shapes = []
        for vis in link.findall('visual'):
            m = vis.find('geometry/mesh')
            if m is None:
                continue
            xyz, rpy = origin(vis)
            scale = floats(m.get('scale')) if m.get('scale') else [1.0, 1.0, 1.0]
            mat = vis.find('material')
            urdf_color = None
            if mat is not None:
                col = mat.find('color')
                urdf_color = (floats(col.get('rgba'))[:3] if col is not None
                              else materials.get(mat.get('name')))
            url = m.get('filename')
            key = (url, tuple(scale), tuple(xyz), tuple(rpy))
            if key not in cache:
                path = mesh_path(url)
                parts = read_dae(path) if path.suffix.lower() == '.dae' else read_stl(path)
                rot = rpy_matrix(*rpy)
                cache[key] = []
                for v, f, color in parts:
                    v = (v * np.array(scale)) @ rot.T + np.array(xyz)
                    v, f = simplify(v, f, grid)
                    if not len(f):
                        continue
                    lo = v.min(axis=0)
                    q = np.round((v - lo) / STEP_M).astype(np.int64)
                    assert q.max() < 65536, 'mesh too large for uint16'
                    vb = q.astype('<u2').tobytes()
                    fb = f.astype('<u2' if len(v) < 65536 else '<u4').tobytes()
                    meshes.append({'v_off': len(blob), 'v_n': len(v), 'f_off': len(blob) + len(vb),
                                   'f_n': len(f), 'u32': len(v) >= 65536,
                                   'lo': [round(a, 6) for a in lo], 'step': STEP_M})
                    blob += vb + fb
                    blob += b'\0' * (-len(blob) % 4)
                    cache[key].append((len(meshes) - 1, color))
            for i, color in cache[key]:
                c = urdf_color if urdf_color else (color or [0.85, 0.85, 0.85])
                shapes.append({'mesh': i, 'color': [round(a, 3) for a in c]})
        links[link.get('name')] = shapes
    joints = []
    for j in robot.findall('joint'):
        xyz, rpy = origin(j)
        axis = j.find('axis')
        mimic = j.find('mimic')
        joints.append({
            'name': j.get('name'), 'type': j.get('type'),
            'parent': j.find('parent').get('link'), 'child': j.find('child').get('link'),
            'xyz': xyz, 'rpy': rpy,
            'axis': floats(axis.get('xyz')) if axis is not None else [1.0, 0.0, 0.0],
            'mimic': None if mimic is None else {
                'joint': mimic.get('joint'), 'mult': float(mimic.get('multiplier', '1')),
                'offset': float(mimic.get('offset', '0'))}})
    child = {j['child'] for j in joints}
    root = next(n for n in links if n not in child)
    return {'root': root, 'links': links, 'joints': joints, 'meshes': meshes}, bytes(blob)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('--out', type=Path, default=OUT)
    ap.add_argument('--grid-mm', type=float, default=GRID_M * 1000)
    args = ap.parse_args()
    pkg, rel = XACRO
    urdf = subprocess.run(['xacro', str(share(pkg) / rel)], check=True, capture_output=True,
                          text=True).stdout
    model, blob = build(urdf, args.grid_mm / 1000)
    model['source'] = f'{pkg}/{rel} (xacro), grid {args.grid_mm} mm'
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / 'robot_model.json').write_text(json.dumps(model, separators=(',', ':')))
    (args.out / 'robot_model.bin').write_bytes(blob)
    tris = sum(m['f_n'] for m in model['meshes'])
    print(f'{len(model["meshes"])} meshes, {tris} triangles, {len(blob) / 1e6:.2f} MB')


if __name__ == '__main__':
    main()
