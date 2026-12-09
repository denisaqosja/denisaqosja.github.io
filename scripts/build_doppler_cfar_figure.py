"""Stack original Figures 4 and 5 for the About and Publications entries.

Usage: python3 scripts/build_doppler_cfar_figure.py /path/to/2505.17567v1.pdf
Optional asset-maintenance step; requires PyMuPDF and Pillow.
The two rows show the same simulated scene before and after CFAR detection.
No source pixels, axes, numerical values, panel ordering or aspect ratios change.
"""
import base64
from io import BytesIO
from pathlib import Path
import sys

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'publications' / 'originals'


def build(pdf_path):
    with pymupdf.open(pdf_path) as doc:
        rows = [doc.extract_image(99), doc.extract_image(100)]
    dimensions = [(1988, 448), (1987, 449)]
    for row, expected in zip(rows, dimensions):
        assert row['ext'] == 'png', 'Expected the original embedded PNG'
        with Image.open(BytesIO(row['image'])) as image:
            assert image.size == expected, 'Unexpected source PDF version'
    # Keep complete native copies for provenance and inspection.
    (OUT / 'doppler-figure4.png').write_bytes(rows[0]['image'])
    (OUT / 'doppler-figure5-cfar.png').write_bytes(rows[1]['image'])
    body = '<rect width="1988" height="1080" fill="white"/>'
    body += '<g font-family="Arial, sans-serif" font-size="42" fill="#34414b"><text x="24" y="43">Range–Doppler maps · Figure 4</text><text x="24" y="590">CFAR comparison · Figure 5</text></g>'
    for row, (width, height), x, y in zip(rows, dimensions, [0, .5], [65, 615]):
        uri = 'data:image/png;base64,' + base64.b64encode(row['image']).decode()
        body += f'<image href="{uri}" x="{x}" y="{y}" width="{width}" height="{height}" preserveAspectRatio="xMidYMid meet"/>'
    (OUT / 'doppler-cfar-comparison.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="1988" height="1080" viewBox="0 0 1988 1080" role="img" aria-labelledby="title desc">
<title id="title">Range–Doppler reconstruction and CFAR detection examples</title>
<desc id="desc">Original scientific figures from Qosja, Barth and Wagner, Enhancing Fourier-based Doppler Resolution with Diffusion Models (2025), arXiv:2505.17567v1, page 5. Top: complete Figure 4, with the HR reference, zero-padded FFT, MUSIC and SR3 range–Doppler maps, in their original order. Bottom: complete Figure 5, with the HR reference and corresponding CFAR results for FFT, MUSIC and SR3 in the same simulated scene. Both rows use the same column order. All original labels, axes, scales, colour bars and numerical values are retained. The source PNGs are embedded at their native dimensions and aspect ratios without cropping, resampling or recompression. Row labels are added as vector text. Source: Qosja, Barth and Wagner, CC BY 4.0.</desc>
{body}</svg>\n''')
    print('Built original range–Doppler and CFAR rows for both publication lists.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    build(sys.argv[1])
