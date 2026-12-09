"""Extract complete scientific figures for the dedicated Publications page.

Optional asset-maintenance step; requires PyMuPDF and Pillow.
Usage: python3 scripts/extract_publication_sources.py doppler.pdf sar.pdf presentation.pptx
See assets/publications/SOURCES.md for source versions, attribution and reuse.
Existing homepage illustrations are intentionally not regenerated here.
"""
import base64
from io import BytesIO
from pathlib import Path
import sys
import zipfile

import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'publications' / 'originals'


def extract_bitmap(pdf_path, xref, expected_size, output_name):
    with pymupdf.open(pdf_path) as doc:
        asset = doc.extract_image(xref)
    assert asset['ext'] == 'png', 'Expected the original embedded PNG'
    with Image.open(BytesIO(asset['image'])) as image:
        assert image.size == expected_size, 'Unexpected source PDF version'
    # Copy the complete native bitmap. No crop, resampling or recompression.
    (OUT / output_name).write_bytes(asset['image'])


def embedded_png(data, x, y, width, height):
    with Image.open(BytesIO(data)) as image:
        assert image.size == (width, height), 'Preserve the native source dimensions'
    uri = 'data:image/png;base64,' + base64.b64encode(data).decode()
    return f'<image href="{uri}" x="{x}" y="{y}" width="{width}" height="{height}" preserveAspectRatio="xMidYMid meet"/>'


def extract_classification(presentation_path):
    with zipfile.ZipFile(presentation_path) as deck:
        # Slide 28 explicitly cites Qosja et al., IEEE Radar Conference, 2023.
        plot = deck.read('ppt/media/image164.png')
        inputs = [deck.read(f'ppt/media/image{i}.png') for i in [160, 161, 162, 163]]
    body = '<rect width="2005" height="1270" fill="white"/>'
    body += '<g font-family="Arial, sans-serif" font-size="42" fill="#20262e" text-anchor="middle"><text x="150" y="390">MSTAR inputs</text></g>'
    for data, (x, y) in zip(inputs, [(10, 440), (164, 440), (10, 594), (164, 594)]):
        body += embedded_png(data, x, y, 128, 128)
    body += embedded_png(plot, 324, 0, 1681, 1270)
    (OUT / 'classification-benchmark.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="2005" height="1270" viewBox="0 0 2005 1270" role="img" aria-labelledby="title desc">
<title id="title">SAR inputs and CNN backbone accuracy comparison</title>
<desc id="desc">Original graphics from Denisa Qosja's 2025 research presentation, slide 28, citing Qosja et al., IEEE Radar Conference 2023. Four representative MSTAR input samples accompany the unchanged accuracy-versus-epochs plot comparing VGG19, ResNet50, ResNext, EfficientNet, ConvNeXt_1k and ConvNeXt_22k. Every original plot axis, tick, legend and curve is retained. The source graphics are embedded at their native pixel dimensions without cropping, enhancement, resampling or redrawing of experimental values. Copyright Fraunhofer FHR; reused for the author's portfolio at the author's request.</desc>
{body}</svg>\n''')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    extract_bitmap(sys.argv[1], 98, (1988, 451), 'doppler-figure3.png')
    extract_bitmap(sys.argv[2], 63, (1671, 401), 'sar-figure2.png')
    extract_classification(sys.argv[3])
    print('Extracted complete native paper figures and original presentation graphics.')
