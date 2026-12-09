# Scientific figures in the About page’s Publications section

The single Publications section on the About page uses the latest complete native paper figures or original graphics from the author's existing presentation and project assets. It replaces the former duplicated publication lists. The old `publications.html` page redirects to this section; its individual publication bookmarks remain supported. Figure dimensions are declared individually, and the website preserves their aspect ratios. Each figure opens at full size in a new tab.

## Selected originals and reuse

| Publication | Selected source | Native quality | Reuse and attribution |
| --- | --- | --- | --- |
| Doppler resolution | Qosja, Barth and Wagner (2025), Figures 4 and 5, page 5, [arXiv:2505.17567v1](https://arxiv.org/pdf/2505.17567v1) | Complete 1988 × 448 and 1987 × 449 embedded PNGs in a two-row SVG | The arXiv record identifies [CC BY 4.0](https://arxiv.org/abs/2505.17567). The author and paper source links are retained in the unified section; this source note records the licence and the stacking of the two unchanged source images. |
| SAR synthesis | Qosja, Wagner and O’Hagan (2024), Figure 2, plus exact BMP2 azimuth samples and measured/generated t-SNE from the [SAR Image Synthesis project](https://denisaqosja.github.io/projects/sar-synthesis/) | Native 1671 × 401 diffusion image, four 128 × 128 samples and a 610 × 449 blank-margin crop of the original t-SNE PNG, embedded losslessly in a 920 × 406 SVG | The paper's arXiv record identifies [CC BY 4.0](https://arxiv.org/abs/2405.07776). Existing project assets are reused at the author's explicit request. The publication authors and project source link remain visible; the provenance below distinguishes paper and project results. |
| Small-target detection | Composite: owner-supplied `radar_measurement_scenario.png`; original experimental Figure 19(b), [Wagner et al.](https://doi.org/10.1109/TAES.2023.3253469) | Unmodified 933 × 693 scenario PNG plus native 1785 × 1410 ROC crop, embedded losslessly in a 3600 × 1720 SVG | The scenario image is used at the owner’s explicit request. Original ROC plot: © 2023 the authors, CC BY 4.0. The source paper link is retained and the scenario is identified as an illustration. |
| SAR classification | Qosja, Wagner and Brüggenwirth (2023), Figure 1, page 1 of the author-supplied `Benchmarking.pdf`, [DOI:10.1109/RadarConf2351548.2023.10149802](https://doi.org/10.1109/RadarConf2351548.2023.10149802) | Complete native 1240 × 1180 PNG | Supplied by the author for this explicit figure-replacement request. The caption credits the original paper and Figure 1. No general CC licence is asserted for this paper. |

### Extraction and scientific integrity

- `originals/doppler-cfar-comparison.svg`: The two-row composite is used in the unified Publications section. The complete native Figure 4 is placed above the complete native Figure 5, with all original axes, labels, values, colour bars and aspect ratios retained. The rows now show the same simulated scene with matching column order: HR reference, zero-padded FFT, MUSIC and SR3. The paper's text explicitly states that Figure 5 contains the CFAR outcomes of the maps shown in Figure 4. No CFAR detections are fabricated or recomputed. The two added row headings are omitted; all original scientific annotations remain.
- `originals/doppler-figure4.png`: Complete Figure 4 bitmap extracted directly from PDF image xref 99 at its native 1988 × 448 dimensions. No source pixels are changed. Figure 5 is retained verbatim as `originals/doppler-figure5-cfar.png` (image xref 100, 1987 × 449).
- `originals/doppler-figure3.png`: Complete Figure 3 bitmap extracted directly from PDF image xref 98. It retains all four panels in the original order (HR, LR, zero-padded FFT, SR3), every original title, axis, numerical tick and colour bar. No cropping, rearrangement, resampling, recompression or artificial upscaling.
- `originals/sar-figure2.png`: Complete Figure 2 bitmap extracted directly from PDF image xref 63. It retains the full diffusion/denoising sequence, all arrows, transition equations, timestep labels and endpoint labels. The existing project export is 2092 × 512, but the complete native embedded figure (1671 × 401) is used to avoid promoting a larger raster export as higher native quality. Figure 1 and the existing project pipeline were also inspected as alternatives.
- `sar-research/sar-research-composite.svg`: The unified SAR entry uses a two-row composite built exclusively from the existing SAR Image Synthesis project assets. Its top row embeds the complete native Figure 2 extracted from image xref 34 on page 2 of the project repository's `Qosja_SAR Image Synthesis with Diffusion Models.pdf`. These PNG bytes match `originals/sar-figure2.png`; all original equations, arrows, timestep annotations and endpoint labels remain. The different xref numbers refer to the two PDF copies.
- The composite's bottom-left panel uses four original BMP2 samples from the top row of `projects/sar-synthesis/figures/generated-azimuths-early.png`. The webpage explicitly labels its columns 30°, 45°, 60°, 90°, 120°, 135°, 150° and 180°, and identifies the first row as BMP2. Exact 30°, 60°, 90° and 180° samples are cropped at native pixel rectangles `(2, 2, 130, 130)`, `(262, 2, 390, 130)`, `(392, 2, 520, 130)` and `(912, 2, 1040, 130)`. Only the surrounding grid borders are excluded. Each output is 128 × 128 with pixels identical to its source crop; no samples are rotated, generated, enhanced or resampled.
- The bottom-right panel retains the original `projects/sar-synthesis/figures/tsne-real-vs-synthetic.png`. Its native 640 × 480 PNG is cropped to `(13, 29, 623, 478)` (610 × 449), removing only blank outer margins. Every original point, marker, colour, title, axis, tick and real/synthetic colour scale remains unchanged. This plot distinguishes measured and synthetic data; no target-class colours or experimental values are introduced. The azimuth samples and t-SNE are associated project analyses, not claimed to be numbered figures in the conference paper. Their source images also match the original presentation's media assets pixel-for-pixel.
- The composite has a white background, vector angle annotations and no added panel headings or decorative frame. The diffusion image retains its 892-pixel display width. The bottom row is centred below it: four 98 × 98 display tiles (23.4% smaller than before), separated by 10-pixel gaps, and a 210-pixel-wide t-SNE plot (33.5% smaller), separated from the samples by 34 pixels. The t-SNE centre is aligned with the SAR image centres, and a 14-pixel row gap keeps the composition compact. Its 666-pixel combined bottom-row width remains within the 892-pixel diffusion width. All source aspect ratios and native pixels are preserved. The SVG embeds its PNG components so the full-size enlargement is self-contained. `sar-research/sar-research-sources.json` records sources and crop coordinates. No images or data from a layout reference are used. The earlier About-page SAR thumbnail is retained only as a historical asset.
- `detection-scenario-roc.svg`: The horizontal composite uses the owner-supplied `radar_measurement_scenario.png` on the left and the original Figure 19(b) ROC crop on the right. The supplied 933 × 693 PNG is copied byte-for-byte, embedded without image editing or recompression, and fitted without cropping or aspect-ratio distortion. It includes a blue beam, as supplied by the owner. It is labelled as a measurement scenario illustration and is not represented as an original measurement photograph from the publication. The previous schematic source `detection-scenario.svg` is retained as a historical asset but is no longer used in this composite. The scenario and ROC panels use 40% and 60% of the usable width respectively, separated by a small gap and centred vertically. Both retain their original aspect ratios and source image bytes; the canvas height accommodates the larger ROC panel.
- `originals/drone-roc-figure19b.png`: Direct extraction from the published 17-page PDF, PDF page 13 (printed page 63), image xref 382. The original Figure 19 is an embedded 1785 × 3027 JPEG, and there is no vector plot artwork on the source page. Its lower panel is selected with the native pixel rectangle `(0, 1530, 1785, 2940)`, producing a 1785 × 1410 PNG without resampling or further lossy compression. This excludes subfigure (a), the original (b) marker and the publication caption while retaining all of Figure 19(b)'s graphical content: the four experimental curves, legend, labels, logarithmic false-alarm axis and numerical ticks. The cropped PNG pixels match the decoded source crop exactly. No curves are traced, values approximated or AUC values added. The composite SVG embeds this PNG at its native aspect ratio; both supplied and extracted panels are embedded as lossless PNG data. The composite metadata records the source PDF, extracted ROC PNG and supplied scenario PNG SHA-256 hashes. The earlier About-page illustration `measurement-setup.svg` is retained only as a historical asset.
- `originals/classification-figure1.png`: The complete original Figure 1 is extracted directly from image xref 1 on page 1 of the author-supplied six-page `Benchmarking.pdf`. The 1240 × 1180 PNG is copied byte-for-byte, with no cropping, rendering, resampling, recompression or artificial upscaling. The PDF's associated soft mask is uniformly opaque and therefore does not alter the image. All SAR samples, labels, arrows, training/inference elements, MSTAR accuracy points, numerical ticks and legend entries are preserved. The image is displayed at its original aspect ratio and opens at full size. The source PDF is not republished.
- `originals/classification-benchmark.svg`: Retained as a historical asset; the presentation-derived accuracy plot and input-sample composite is no longer used for the classification entry in the unified Publications section.

The author subsequently supplied the original classification paper as `Benchmarking.pdf`. It is now the source for Figure 1, replacing the earlier presentation-derived comparison. The low-resolution paper preview embedded in the presentation is not used.

The paper PDFs contain template-era publication footers. Caption credits use the verified author lists, publication years and arXiv licence declarations rather than inferring a copyright owner or date from those footers.

Regenerate these assets from the cited source versions with PyMuPDF and Pillow (optional; not required for normal site builds):

```sh
python3 scripts/extract_publication_sources.py /path/to/doppler.pdf /path/to/sar.pdf projects/sar-synthesis/MFR-Seminar_DQ.pptx
```

The detection composite is maintained separately so regenerating it cannot alter the other publication figures:

```sh
python3 scripts/build_detection_composite.py /path/to/original-published-paper.pdf
```

Regenerate only the two-row Doppler figure with:

```sh
python3 scripts/build_doppler_cfar_figure.py /path/to/2505.17567v1.pdf
```

Regenerate only the classification figure with:

```sh
python3 scripts/extract_classification_figure1.py /path/to/Benchmarking.pdf
```

Regenerate only the SAR project composite from the repository's existing assets with:

```sh
python3 scripts/build_sar_research_composite.py assets/publications/sar-research
```

# Earlier About-page figures (historical assets)

The earlier About-page thumbnails described below are retained as historical assets only. All live publication entries now use the latest figures documented above.


Each publication uses one self-contained 640 × 400 SVG. SVG text remains vector-based. Original radar and SAR image pixels are embedded as lossless PNGs, without sharpening, enhancement or invented output. The original source documents are not republished with the website.

## Doppler resolution

- **File:** `doppler-results.svg`
- **Source:** Qosja, Barth and Wagner, *Enhancing Fourier-based Doppler Resolution with Diffusion Models* (2025), [arXiv:2505.17567v1](https://arxiv.org/pdf/2505.17567v1), Figure 3, page 5.
- **Use:** The low-resolution input, zero-padded FFT and SR3 panels are extracted from the original embedded Figure 3 bitmap and displayed from left to right. The high-resolution reference panel, numerical tick labels and the colour bar are omitted for a qualitative thumbnail. The three maps are placed in matching frames, with larger vector labels. The caption links to the complete figure and its scales. These are original simulated radar results from the paper, not measured data or new model outputs.

## SAR synthesis

- **File:** `sar-samples.svg`
- **Source:** Qosja, Wagner and O’Hagan, *SAR Image Synthesis with Diffusion Models* (2024), [arXiv:2405.07776v1](https://arxiv.org/pdf/2405.07776v1), Figure 6, page 5.
- **Use:** Selected measured MSTAR images and the first generated example for each of M1, T72 and BTR70 are extracted from the PDF's original embedded image panels. The six samples are rearranged in two columns, with larger vector labels. Panel borders, white gutters and the original labels are cropped out. The original image content is preserved.

The optional maintenance command below regenerates these two SVGs from the cited PDF versions. It requires PyMuPDF and Pillow; normal website builds need neither package.

```sh
python3 scripts/extract_publication_figures.py /path/to/doppler.pdf /path/to/sar.pdf
```

## Small-target detection measurement setup

- **File:** `measurement-setup.svg`
- **Source:** Wagner, Johannes, Qosja and Brüggenwirth, *Small Target Detection in a Radar Surveillance System Using Contractive Autoencoders*, [DOI:10.1109/TAES.2023.3253469](https://doi.org/10.1109/TAES.2023.3253469), Sections II-B and III-B. The public [ResearchGate paper](https://www.researchgate.net/publication/369075018_Small_Target_Detection_in_a_Radar_Surveillance_System_Using_Contractive_Autoencoders) was inspected, including the measurement-area photograph (Figure 5).
- **Source assessment:** The original photograph shows the grassland measurement area, road and corner reflector. It does not show the radar-to-hovering-drone geometry requested for the thumbnail. No suitable complete setup diagram was located in the available local files or public source material.
- **Use:** Original schematic recreation, explicitly identified in its caption and SVG description. The paper describes a fixed radar and two drones hovering at the same ground position, one above the other. The drawing shows that arrangement, lines of sight, a minimal background and a symbolic ground range R. No numerical distance, drone height or angular scale is invented. The diagram is not to scale, and the radar and drone outlines are generic rather than equipment drawings.

## SAR classification

- **File:** `sar-classification.svg`
- **Source:** Qosja, Wagner and Brüggenwirth, *Benchmarking Convolutional Neural Network Backbones for Target Classification in SAR* (2023), [DOI:10.1109/RadarConf2351548.2023.10149802](https://doi.org/10.1109/RadarConf2351548.2023.10149802).
- **Use:** Original conceptual workflow, replacing the site's previous conceptual workflow at a larger label size. It illustrates the comparison of CNN backbones, including ConvNeXt, over three SAR datasets. The image glyph, network layers and output bars are symbolic; they are not dataset samples, an exact network architecture or performance measurements. The caption identifies it as a conceptual overview.

The original paper authors are credited in each publication entry. Captions link directly to their corresponding papers, and thumbnail links open the full-size SVG in a new tab.
