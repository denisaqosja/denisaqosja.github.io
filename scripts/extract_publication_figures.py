"""Extract selected original paper panels into self-contained publication SVGs.

Optional asset-maintenance step; requires PyMuPDF and Pillow.
Usage: python3 scripts/extract_publication_figures.py doppler.pdf sar.pdf
Source versions, attribution and crop details: assets/publications/SOURCES.md.
"""
import base64
from io import BytesIO
from pathlib import Path
import sys

import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'publications'


def image_data(image):
    output = BytesIO()
    image.save(output, format='PNG')
    return 'data:image/png;base64,' + base64.b64encode(output.getvalue()).decode()


def source_image(doc, xref):
    return Image.open(BytesIO(doc.extract_image(xref)['image'])).convert('RGB')


def write_svg(name, title, description, body):
    (OUT / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="640" height="400" viewBox="0 0 640 400" role="img" aria-labelledby="title desc">
<title id="title">{title}</title><desc id="desc">{description}</desc>
<rect width="640" height="400" fill="white"/>{body}</svg>\n''')


def extract_doppler(path):
    with pymupdf.open(path) as doc:
        # Original embedded bitmap of Figure 3: LR input, FFT and SR3 panels.
        bitmap = source_image(doc, 98)
        assert bitmap.size == (1988, 451), 'Expected arXiv:2505.17567v1'
        panels = [bitmap.crop((565, 39, 969, 382)), bitmap.crop((1065, 39, 1478, 382)), bitmap.crop((1583, 39, 1912, 382))]
    body = '<g font-family="Arial, sans-serif" font-size="34" fill="#20262e" text-anchor="middle"><text x="144" y="63">Low-res</text><text x="335" y="63">FFT</text><text x="526" y="63">Diffusion</text></g>'
    for panel, x in zip(panels, [57, 248, 439]):
        body += f'<image href="{image_data(panel)}" x="{x}" y="92" width="174" height="240" preserveAspectRatio="none"/>'
    body += '<g font-family="Arial, sans-serif" font-size="29" fill="#65707c" text-anchor="middle"><text transform="translate(30 203) rotate(-90)">Range</text><text x="330" y="382">Doppler velocity</text></g>'
    write_svg('doppler-results.svg', 'Range–Doppler enhancement: low resolution, FFT and diffusion',
              'Selected original range–Doppler maps from Figure 3 of Qosja, Barth and Wagner (2025), arXiv:2505.17567v1. From left to right: the low-resolution input, zero-padded FFT and SR3 diffusion. Image panels are cropped from the PDF; labels have been enlarged. Range increases upwards and Doppler velocity increases to the right. Colour bars and numerical ticks are omitted in this qualitative thumbnail; consult the original figure for scales.', body)


def extract_sar(path):
    with pymupdf.open(path) as doc:
        measured, generated = source_image(doc, 236), source_image(doc, 237)
        assert measured.size == (348, 1015) and generated.size == (1472, 1000), 'Expected arXiv:2405.07776v1'
        measured_boxes = [(52, 16, 334, 296), (53, 373, 334, 650), (55, 718, 335, 1000)]
        generated_boxes = [(6, 6, 286, 286), (8, 361, 286, 639), (8, 717, 286, 995)]
        pairs = [(measured.crop(a), generated.crop(b)) for a, b in zip(measured_boxes, generated_boxes)]
    body = '<g font-family="Arial, sans-serif" font-size="32" fill="#20262e" text-anchor="middle"><text x="273" y="42">Measured</text><text x="488" y="42">Generated</text></g>'
    for (real, synthetic), label, y in zip(pairs, ['M1', 'T72', 'BTR70'], [63, 173, 283]):
        body += f'<text x="32" y="{y+62}" font-family="Arial, sans-serif" font-size="32" fill="#65707c">{label}</text>'
        for panel, x in [(real, 223), (synthetic, 438)]:
            body += f'<image href="{image_data(panel)}" x="{x}" y="{y}" width="100" height="100" preserveAspectRatio="xMidYMid meet"/>'
    write_svg('sar-samples.svg', 'Measured and diffusion-generated SAR target images',
              'Selected original MSTAR samples from Figure 6 of Qosja, Wagner and O’Hagan (2024), arXiv:2405.07776v1. Measured images are on the left; the first generated example for each class is on the right. Rows show M1, T72 and BTR70. Original image panels are cropped and rearranged; labels have been enlarged. No image enhancement or synthetic replacement has been applied.', body)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    extract_doppler(sys.argv[1])
    extract_sar(sys.argv[2])
    print('Extracted original Doppler and SAR panels into publication SVGs.')
