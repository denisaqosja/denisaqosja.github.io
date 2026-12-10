"""Arrange original project figures for About-page cards without changing data.

Optional maintenance: python3 scripts/build_home_project_figures.py
Requires Pillow. Sources and extraction details: assets/home-projects/SOURCES.md.
"""
import base64
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/home-projects'


def png(image):
    stream = BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


def embed(data, x, y, width, height, mime='image/png'):
    uri = f'data:{mime};base64,' + base64.b64encode(data).decode()
    return f'<image href="{uri}" x="{x}" y="{y}" width="{width}" height="{height}" preserveAspectRatio="xMidYMid meet"/>'


def save(name, width, height, title, description, body):
    (OUT / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>
<rect width="{width}" height="{height}" fill="white"/>{body}</svg>\n''')


def build():
    # First original/reconstructed pair; retain complete axes, titles and colour bars.
    with Image.open(OUT / 'originals/complex-magnitude.png') as source:
        assert source.size == (1800, 750)
        original = source.crop((0, 0, 450, 375))
        reconstructed = source.crop((0, 375, 450, 750))
    save('complex-reconstruction.svg', 900, 375,
         'Original and reconstructed radar magnitude maps',
         'The first complete original/reconstructed pair from ComplexValuedNN Results.md, rearranged side by side. All original pixels, axes, numerical values, titles and colour bars are retained. No experimental values are recomputed.',
         embed(png(original), 0, 0, 450, 375) + embed(png(reconstructed), 450, 0, 450, 375))

    # A true RGB/ground-truth pair, not a model prediction. Keep the source legend.
    with Image.open(OUT / 'originals/sentinel-dfc-samples.png') as source:
        assert source.size == (2520, 1440)
        rgb = source.crop((156, 143, 685, 671))
        mask = source.crop((156, 711, 685, 1240))
        strip = source.crop((0, 1280, 2520, 1440))
        rgb_strip = strip.convert('RGB')
        bounds = ImageChops.difference(rgb_strip, Image.new('RGB', strip.size, 'white')).getbbox()
        left, top, right, bottom = bounds
        legend = strip.crop((max(0, left - 8), max(0, top - 8), min(2520, right + 8), min(160, bottom + 8)))
    body = '<g font-family="Arial, sans-serif" font-size="24" fill="#34414b"><text x="20" y="30">Sentinel-2 RGB</text><text x="560" y="30">DFC2020 ground truth</text></g>'
    body += embed(png(rgb), 20, 50, 520, 520 * rgb.height / rgb.width)
    body += embed(png(mask), 560, 50, 520, 520 * mask.height / mask.width)
    body += embed(png(legend), 10, 590, 1080, 1080 * legend.height / legend.width)
    save('sentinel-ground-truth.svg', 1100, 660,
         'Sentinel-2 imagery and corresponding land-cover ground truth',
         'The complete BlackForest training-sample RGB and matching DFC2020 annotation panels from the project dataset figure. Original pixels, class colours and the complete original class legend are preserved. These masks are ground-truth annotations, not predicted segmentation results. New headings identify the source modalities; no labels or image values are generated.', body)

    # Isolated SVG image documents preserve all vector content and avoid ID clashes.
    project = ROOT / 'projects/drone-behaviour-recognition/assets/figures'
    spectrogram = (project / 'spectrograms/tangential-type-and-phase-en.svg').read_bytes()
    framework = (project / 'methodology/poster-multi-task-framework.svg').read_bytes()
    body = embed(spectrogram, 0, 0, 1030, 422, 'image/svg+xml')
    body += embed(framework, 0, 438, 1030, 1030 * 270 / 1514, 'image/svg+xml')
    save('drone-behaviour.svg', 1030, 628,
         'Radar micro-Doppler labelling and multi-task recognition framework',
         'Complete original project figures: the tangential-flight spectrogram with ground-truth manoeuvre and phase labels, above the segmentation, spectrogram and two-head classification framework. Both original SVG documents and their aspect ratios are retained unchanged; no predictions or measurements are generated.', body)
    print('Built three About-page project composites from original scientific assets.')


if __name__ == '__main__':
    build()
