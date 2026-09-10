import numpy as np
from PIL import Image

def render_scene(parts, size=(1050, 780)):
    direction = np.array([0.38, -0.65, 0.66])
    direction /= np.linalg.norm(direction)
    right = np.cross([0, 0, 1], direction)
    right /= np.linalg.norm(right)
    up = np.cross(direction, right)
    basis = np.column_stack((right, up, direction))
    triangles = np.concatenate([p.triangles for p, c in parts])
    colors = np.concatenate([np.array(c) for p, c in parts])
    projected = triangles @ basis
    low = projected[:, :, :2].min(axis=(0, 1))
    high = projected[:, :, :2].max(axis=(0, 1))
    scale = min((size[0]-90)/(high[0]-low[0]), (size[1]-90)/(high[1]-low[1]))
    projected[:, :, :2] = (projected[:, :, :2]-(low+high)/2)*scale
    projected[:, :, 0] += size[0]/2
    projected[:, :, 1] = size[1]/2-projected[:, :, 1]
    pixels = np.full((size[1], size[0], 3), [247, 243, 239], dtype=np.uint8)
    depth = np.full((size[1], size[0]), -np.inf)
    normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-15)
    light = np.array([-0.4, -0.5, 0.85])
    light /= np.linalg.norm(light)
    shades = 0.55+0.45*np.maximum(0, normals @ light)
    for tri, color, shade in zip(projected, colors, shades):
        x0, y0 = np.maximum(np.floor(tri[:, :2].min(axis=0)).astype(int), [0, 0])
        x1, y1 = np.minimum(np.ceil(tri[:, :2].max(axis=0)).astype(int), [size[0]-1, size[1]-1])
        if x1 < x0 or y1 < y0:
            continue
        a, b, c = tri
        denom = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(denom) < 1e-9:
            continue
        yy, xx = np.mgrid[y0:y1+1, x0:x1+1]
        xx, yy = xx+0.5, yy+0.5
        u = ((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/denom
        v = ((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/denom
        w = 1-u-v
        zz = u*a[2]+v*b[2]+w*c[2]
        region = depth[y0:y1+1, x0:x1+1]
        mask = (u >= -1e-8) & (v >= -1e-8) & (w >= -1e-8) & (zz > region)
        region[mask] = zz[mask]
        pixels[y0:y1+1, x0:x1+1][mask] = np.clip(color*shade, 0, 255).astype(np.uint8)
    return Image.fromarray(pixels)


if __name__ == '__main__':
    import argparse
    from pathlib import Path
    from PIL import ImageDraw
    from validate_mesh import load_mesh

    parser = argparse.ArgumentParser(description='Render actual mesh geometry with a software depth buffer.')
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error('Output must not overwrite the mesh')
    mesh = load_mesh(args.input)
    result = render_scene([(mesh, np.tile([220, 180, 65], (len(mesh.faces), 1)))])
    ImageDraw.Draw(result).text((20, 15), 'Actual mesh rendering - not a physical print photo', fill='#243c40')
    result.save(args.output)

