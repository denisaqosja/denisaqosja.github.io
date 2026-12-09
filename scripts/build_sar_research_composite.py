"""Build a two-row SAR research figure exclusively from existing project assets.

Usage: python3 scripts/build_sar_research_composite.py /absolute/output/directory
Requires PyMuPDF and Pillow only for this optional asset-maintenance step.
Source images are never generated, rotated, enhanced or resampled on export.
"""
import base64
from io import BytesIO
import json
from pathlib import Path
import sys

import pymupdf
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'projects' / 'sar-synthesis'
FIGURES = PROJECT / 'figures'


def png_bytes(image):
    stream = BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


def svg_image(data, x, y, width, height):
    uri = 'data:image/png;base64,' + base64.b64encode(data).decode()
    return f'<image href="{uri}" x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" preserveAspectRatio="xMidYMid meet"/>'


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    # Native Figure 2, available in the PDF already included in the project repo.
    with pymupdf.open(PROJECT / 'Qosja_SAR Image Synthesis with Diffusion Models.pdf') as doc:
        diffusion = doc.extract_image(34)
    with Image.open(BytesIO(diffusion['image'])) as image:
        assert image.size == (1671, 401) and diffusion['ext'] == 'png'

    # The project page maps the first grid row to BMP2 and columns to these angles.
    angles = [30, 45, 60, 90, 120, 135, 150, 180]
    selected = [30, 60, 90, 180]
    crops = []
    with Image.open(FIGURES / 'generated-azimuths-early.png') as grid:
        assert grid.size == (1042, 262)
        for angle in selected:
            column = angles.index(angle)
            x = 2 + 130 * column
            bbox = (x, 2, x + 128, 130)
            # Remove only the two-pixel table borders around a native 128px tile.
            sample = grid.crop(bbox)
            assert sample.size == (128, 128)
            data = png_bytes(sample)
            (output / f'bmp2-azimuth-{angle}.png').write_bytes(data)
            crops.append((angle, bbox, data))

    # Trim only blank outer margins, retaining the original title, axes and colour bar.
    with Image.open(FIGURES / 'tsne-real-vs-synthetic.png') as tsne:
        assert tsne.size == (640, 480)
        display = Image.alpha_composite(Image.new('RGBA', tsne.size, 'white'), tsne.convert('RGBA')).convert('RGB')
        visible = ImageChops.difference(display, Image.new('RGB', tsne.size, 'white')).getbbox()
        assert visible == (21, 37, 615, 470), 'Reassess crop if the source plot changes'
        tsne_bbox = (13, 29, 623, 478)
        trimmed = tsne.crop(tsne_bbox)
        tsne_data = png_bytes(trimmed)
        assert trimmed.size == (610, 449)
    (output / 'tsne-real-vs-synthetic-trimmed.png').write_bytes(tsne_data)

    body = '<rect width="920" height="550" fill="white"/>'
    body += '<g font-family="Arial, sans-serif" font-size="21" font-weight="500" fill="#34414b"><text x="14" y="26">Forward diffusion and reverse denoising</text><text x="14" y="284">Azimuth-conditioned generation · BMP2</text><text x="590" y="284">t-SNE: measured vs generated</text></g>'
    body += svg_image(diffusion['image'], 14, 38, 892, 892 * 401 / 1671)
    # Bottom panels: 552px (63.6%) / 316px (36.4%), separated by a 24px gap.
    row_y = 300
    tsne_height = 316 * 449 / 610
    sample_y = row_y + (tsne_height - 166) / 2
    for (angle, _, data), x in zip(crops, [22, 158, 294, 430]):
        body += svg_image(data, x, sample_y, 128, 128)
        body += f'<text x="{x + 64}" y="{sample_y + 156:.3f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="24" fill="#34414b">{angle}°</text>'
    body += svg_image(tsne_data, 590, row_y, 316, tsne_height)
    (output / 'sar-research-composite.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="920" height="550" viewBox="0 0 920 550" role="img" aria-labelledby="title desc">
<title id="title">SAR diffusion, azimuth-conditioned generation and distribution analysis</title>
<desc id="desc">Top: the complete original forward diffusion and reverse denoising figure from the paper PDF in the SAR Image Synthesis project repository, with original transition arrows, equations and timestep labels. Bottom left: four original BMP2 generated SAR samples from the top row of generated-azimuths-early.png, at the exact azimuths 30, 60, 90 and 180 degrees documented on the project webpage. Bottom right: the project's original joint t-SNE plot of measured and synthetic SAR images, retaining every point, marker, colour, axis, title and real/synthetic colour scale. Only blank outer margins have been trimmed from the plot. The azimuth and t-SNE panels are project analyses associated with the publication; they are not described as numbered figures from the conference paper. No SAR samples or experimental data have been generated, rotated or approximated for this composite. Original pixel data and aspect ratios are preserved; headings and angle annotations are vector text.</desc>
{body}</svg>\n''')
    manifest = {
        'diffusion': {'source': 'Qosja_SAR Image Synthesis with Diffusion Models.pdf', 'page': 2, 'xref': 34, 'size': [1671, 401]},
        'samples': [{'class': 'BMP2', 'angle_degrees': angle, 'source': 'figures/generated-azimuths-early.png', 'crop': list(bbox)} for angle, bbox, _ in crops],
        'tsne': {'source': 'figures/tsne-real-vs-synthetic.png', 'crop': list(tsne_bbox), 'size': [610, 449]},
        'layout': {'size': [920, 550], 'bottom_panel_widths': [552, 316], 'bottom_gap': 24},
    }
    (output / 'sar-research-sources.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Built SAR composite from original project assets; all four exact BMP2 angles available.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    build(Path(sys.argv[1]))
