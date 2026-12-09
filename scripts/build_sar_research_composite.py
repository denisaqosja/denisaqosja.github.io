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

    canvas_width, canvas_height = 920, 406
    diffusion_y, diffusion_width = 10, 892
    diffusion_height = diffusion_width * 401 / 1671
    # Keep the diffusion panel at its previous size. Bottom tiles are 23.4%
    # smaller and the t-SNE is 33.5% smaller, with no source-pixel resampling.
    sample_size, sample_gap, panel_gap, tsne_width = 98, 10, 34, 210
    sample_group_width = 4 * sample_size + 3 * sample_gap
    bottom_width = sample_group_width + panel_gap + tsne_width
    sample_x = (canvas_width - bottom_width) / 2
    tsne_x = sample_x + sample_group_width + panel_gap
    row_y = diffusion_y + diffusion_height + 14
    tsne_height = tsne_width * 449 / 610
    # Centre against the SAR images themselves, retaining angle labels below.
    sample_y = row_y + (tsne_height - sample_size) / 2
    body = f'<rect width="{canvas_width}" height="{canvas_height}" fill="white"/>'
    body += svg_image(diffusion['image'], 14, diffusion_y, diffusion_width, diffusion_height)
    for index, (angle, _, data) in enumerate(crops):
        x = sample_x + index * (sample_size + sample_gap)
        body += svg_image(data, x, sample_y, sample_size, sample_size)
        body += f'<text x="{x + sample_size / 2}" y="{sample_y + sample_size + 24:.3f}" text-anchor="middle" font-family="Arial, sans-serif" font-size="20" fill="#34414b">{angle}°</text>'
    body += svg_image(tsne_data, tsne_x, row_y, tsne_width, tsne_height)
    (output / 'sar-research-composite.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{canvas_width}" height="{canvas_height}" viewBox="0 0 {canvas_width} {canvas_height}" role="img" aria-labelledby="title desc">
<title id="title">SAR diffusion, azimuth-conditioned generation and distribution analysis</title>
<desc id="desc">Top: the complete original forward diffusion and reverse denoising figure from the paper PDF in the SAR Image Synthesis project repository, with original transition arrows, equations and timestep labels. Bottom left: four original BMP2 generated SAR samples from the top row of generated-azimuths-early.png, at the exact azimuths 30, 60, 90 and 180 degrees documented on the project webpage. Bottom right: the project's original joint t-SNE plot of measured and synthetic SAR images, retaining every point, marker, colour, axis, title and real/synthetic colour scale. Only blank outer margins have been trimmed from the plot. The azimuth and t-SNE panels are project analyses associated with the publication; they are not described as numbered figures from the conference paper. No SAR samples or experimental data have been generated, rotated or approximated for this composite. Original pixel data and aspect ratios are preserved; angle annotations are vector text. Added panel headings are omitted. The smaller bottom-row figures are horizontally grouped and vertically centred without stretching.</desc>
{body}</svg>\n''')
    manifest = {
        'diffusion': {'source': 'Qosja_SAR Image Synthesis with Diffusion Models.pdf', 'page': 2, 'xref': 34, 'size': [1671, 401]},
        'samples': [{'class': 'BMP2', 'angle_degrees': angle, 'source': 'figures/generated-azimuths-early.png', 'crop': list(bbox)} for angle, bbox, _ in crops],
        'tsne': {'source': 'figures/tsne-real-vs-synthetic.png', 'crop': list(tsne_bbox), 'size': [610, 449]},
        'layout': {
            'size': [canvas_width, canvas_height],
            'diffusion_size': [diffusion_width, diffusion_height],
            'sample_display_size': [sample_size, sample_size],
            'sample_gap': sample_gap,
            'bottom_panel_widths': [sample_group_width, tsne_width],
            'bottom_gap': panel_gap,
            'row_gap': 14,
            'vertical_alignment': 't-SNE centre aligned with SAR image centres',
        },
    }
    (output / 'sar-research-sources.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print('Built SAR composite from original project assets; all four exact BMP2 angles available.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    build(Path(sys.argv[1]))
