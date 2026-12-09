"""Extract original Figure 1 from the author-supplied classification paper.

Usage: python3 scripts/extract_classification_figure1.py /path/to/Benchmarking.pdf
Optional asset-maintenance step; requires PyMuPDF and Pillow.
The figure is a complete native PNG, so no page rendering or cropping is needed.
"""
from io import BytesIO
from pathlib import Path
import sys

import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'assets' / 'publications' / 'originals'


def extract(pdf_path):
    with pymupdf.open(pdf_path) as doc:
        assert len(doc) == 6, 'Expected the supplied six-page manuscript'
        assert 'Benchmarking Convolutional Neural Network' in doc[0].get_text()
        assert any(block[4].startswith('Fig. 1.') for block in doc[0].get_text('blocks'))
        asset = doc.extract_image(1)
        assert asset['ext'] == 'png'
        if asset.get('smask'):
            mask = doc.extract_image(asset['smask'])
            with Image.open(BytesIO(mask['image'])) as alpha:
                assert alpha.getextrema() == (255, 255), 'Reassess a non-opaque source mask'
    with Image.open(BytesIO(asset['image'])) as image:
        assert image.size == (1240, 1180), 'Unexpected source figure dimensions'
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'classification-figure1.png').write_bytes(asset['image'])
    print('Extracted complete Figure 1 at native quality; source image bytes unchanged.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    extract(sys.argv[1])
