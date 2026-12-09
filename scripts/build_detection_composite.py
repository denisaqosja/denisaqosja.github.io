"""Combine the supplied measurement illustration with original Figure 19(b).

Usage: python3 scripts/build_detection_composite.py /path/to/original-paper.pdf
Optional asset-maintenance step; requires PyMuPDF and Pillow.
The published PDF embeds Figure 19 as a 1785 x 3027 JPEG, not vector artwork.
The selected subfigure is cropped at native resolution and saved losslessly;
its experimental curves, legend, labels, scale and numerical ticks are not redrawn.
"""
import base64
import hashlib
from io import BytesIO
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from PIL import Image
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'publications'
SVG_NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG_NS)
CROP = (0, 1530, 1785, 2940)


def build(pdf_path):
    with pymupdf.open(pdf_path) as doc:
        assert len(doc) == 17, 'Expected the published 17-page version'
        assert 'Contractive Autoencoders' in doc.metadata.get('title', '')
        page = doc[12]
        assert 'Fig. 19.' in page.get_text() and 'two drones' in page.get_text()
        assert not page.get_drawings(), 'Reassess extraction if a vector source becomes available'
        source = doc.extract_image(382)
    with Image.open(BytesIO(source['image'])) as full:
        assert full.size == (1785, 3027), 'Expected original Figure 19 bitmap'
        # Select only the lower ROC plot. This retains all axes, ticks and labels,
        # but excludes subfigure (a), the (b) marker and the publication caption.
        roc = full.crop(CROP)
        buffer = BytesIO()
        roc.save(buffer, format='PNG')
        png = buffer.getvalue()
    (OUT / 'originals' / 'drone-roc-figure19b.png').write_bytes(png)
    composite = ET.Element(f'{{{SVG_NS}}}svg', {
        'width': '3600', 'height': '1450', 'viewBox': '0 0 3600 1450',
        'role': 'img', 'aria-labelledby': 'title desc',
    })
    ET.SubElement(composite, f'{{{SVG_NS}}}title', {'id': 'title'}).text = 'Hovering-drone measurement scenario and experimental ROC curves'
    ET.SubElement(composite, f'{{{SVG_NS}}}desc', {'id': 'desc'}).text = (
        'Left: user-supplied radar measurement scenario illustration, showing a tripod-mounted '
        'radar, two drones hovering one above the other over grassland and a blue radar beam. '
        'The supplied PNG is embedded unchanged with its original aspect ratio and is not '
        'presented as an original photograph from the paper. '
        'Right: original Figure 19(b), the logarithmic ROC plot for measured two-drone data, '
        'from Wagner, Johannes, Qosja and Brüggenwirth, DOI 10.1109/TAES.2023.3253469. '
        'All four original curves, legend entries, axes, ticks and numerical values are retained. '
        'The source plot is an embedded native-resolution raster, cropped without resampling '
        'and stored as lossless PNG within this SVG. No scientific values are approximated or added. '
        'Original plot copyright 2023 the authors, CC BY 4.0. The scenario illustration is supplied by the website owner.'
    )
    scenario_png = (OUT / 'radar_measurement_scenario.png').read_bytes()
    ET.SubElement(composite, f'{{{SVG_NS}}}metadata').text = (
        'Source PDF SHA-256: ' + hashlib.sha256(Path(pdf_path).read_bytes()).hexdigest()
        + '; published page 63, PDF page 13; image xref 382; native image 1785x3027; '
        'native crop [0,1530,1785,2940]; no resampling; ROC PNG SHA-256: '
        + hashlib.sha256(png).hexdigest() + '; supplied scenario PNG SHA-256: '
        + hashlib.sha256(scenario_png).hexdigest()
    )
    ET.SubElement(composite, f'{{{SVG_NS}}}rect', {'width': '3600', 'height': '1450', 'fill': 'white'})
    ET.SubElement(composite, f'{{{SVG_NS}}}image', {
        'x': '10', 'y': '37.5', 'width': '1760', 'height': '1375',
        'preserveAspectRatio': 'xMidYMid meet',
        'href': 'data:image/png;base64,' + base64.b64encode(scenario_png).decode(),
    })
    ET.SubElement(composite, f'{{{SVG_NS}}}image', {
        'x': '1815', 'y': '20', 'width': '1785', 'height': '1410',
        'preserveAspectRatio': 'xMidYMid meet',
        'href': 'data:image/png;base64,' + base64.b64encode(png).decode(),
    })
    ET.ElementTree(composite).write(OUT / 'detection-scenario-roc.svg', encoding='utf-8', xml_declaration=True)
    print('Built scenario + original Figure 19(b) composite; native ROC pixels retained.')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    build(sys.argv[1])
