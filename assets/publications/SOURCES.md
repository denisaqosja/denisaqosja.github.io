# Scientific figures on the Publications page

The dedicated Publications page uses complete native paper figures or original graphics from the author's existing presentation. The About page uses the same two-row Doppler/CFAR figure; its other thumbnails and captions are unchanged. Figure dimensions are declared individually, and the website preserves their aspect ratios. Each figure opens at full size in a new tab.

## Selected originals and reuse

| Publication | Selected source | Native quality | Reuse and attribution |
| --- | --- | --- | --- |
| Doppler resolution | Qosja, Barth and Wagner (2025), Figures 4 and 5, page 5, [arXiv:2505.17567v1](https://arxiv.org/pdf/2505.17567v1) | Complete 1988 × 448 and 1987 × 449 embedded PNGs in a two-row SVG | The arXiv record identifies [CC BY 4.0](https://arxiv.org/abs/2505.17567). The author and paper source links are retained on both pages; this source note records the licence and the stacking of the two unchanged source images. |
| SAR synthesis | Qosja, Wagner and O’Hagan (2024), Figure 2, page 2, [arXiv:2405.07776v1](https://arxiv.org/pdf/2405.07776v1) | Complete 1671 × 401 embedded PNG | The arXiv record identifies [CC BY 4.0](https://arxiv.org/abs/2405.07776). The caption credits the paper, links to the original and the licence, and states that the figure is unchanged. |
| Small-target detection | Composite: owner-supplied `radar_measurement_scenario.png`; original experimental Figure 19(b), [Wagner et al.](https://doi.org/10.1109/TAES.2023.3253469) | Unmodified 933 × 693 scenario PNG plus native 1785 × 1410 ROC crop, embedded losslessly in a 3600 × 1720 SVG | The scenario image is used at the owner’s explicit request. Original ROC plot: © 2023 the authors, CC BY 4.0. The source paper link is retained and the scenario is identified as an illustration. |
| SAR classification | Denisa Qosja, 2025 research presentation, slide 28, [existing author-provided project asset](../../projects/sar-synthesis/MFR-Seminar_DQ.pptx) | Original 1681 × 1270 accuracy plot, four original 128 × 128 MSTAR inputs; self-contained SVG wrapper | Reused within the author's own website under the author's explicit request to use existing project/presentation assets. The presentation's creator and last-modified-by metadata both name Qosja, Denisa. Slide 28 cites Qosja et al., IEEE Radar Conference 2023, and carries © Fraunhofer FHR. This credit is retained in the caption and SVG description. No general CC licence is asserted for the presentation. |

### Extraction and scientific integrity

- `originals/doppler-cfar-comparison.svg`: The same two-row composite is used on both the Publications and About pages. The complete native Figure 4 is placed above the complete native Figure 5, with all original axes, labels, values, colour bars and aspect ratios retained. The rows now show the same simulated scene with matching column order: HR reference, zero-padded FFT, MUSIC and SR3. The paper's text explicitly states that Figure 5 contains the CFAR outcomes of the maps shown in Figure 4. No CFAR detections are fabricated or recomputed. The added row labels are vector text.
- `originals/doppler-figure4.png`: Complete Figure 4 bitmap extracted directly from PDF image xref 99 at its native 1988 × 448 dimensions. No source pixels are changed. Figure 5 is retained verbatim as `originals/doppler-figure5-cfar.png` (image xref 100, 1987 × 449).
- `originals/doppler-figure3.png`: Complete Figure 3 bitmap extracted directly from PDF image xref 98. It retains all four panels in the original order (HR, LR, zero-padded FFT, SR3), every original title, axis, numerical tick and colour bar. No cropping, rearrangement, resampling, recompression or artificial upscaling.
- `originals/sar-figure2.png`: Complete Figure 2 bitmap extracted directly from PDF image xref 63. It retains the full diffusion/denoising sequence, all arrows, transition equations, timestep labels and endpoint labels. The existing project export is 2092 × 512, but the complete native embedded figure (1671 × 401) is used to avoid promoting a larger raster export as higher native quality. Figure 1 and the existing project pipeline were also inspected as alternatives.
- `detection-scenario-roc.svg`: The horizontal composite uses the owner-supplied `radar_measurement_scenario.png` on the left and the original Figure 19(b) ROC crop on the right. The supplied 933 × 693 PNG is copied byte-for-byte, embedded without image editing or recompression, and fitted without cropping or aspect-ratio distortion. It includes a blue beam, as supplied by the owner. It is labelled as a measurement scenario illustration and is not represented as an original measurement photograph from the publication. The previous schematic source `detection-scenario.svg` is retained as a historical asset but is no longer used in this composite. The scenario and ROC panels use 40% and 60% of the usable width respectively, separated by a small gap and centred vertically. Both retain their original aspect ratios and source image bytes; the canvas height accommodates the larger ROC panel.
- `originals/drone-roc-figure19b.png`: Direct extraction from the published 17-page PDF, PDF page 13 (printed page 63), image xref 382. The original Figure 19 is an embedded 1785 × 3027 JPEG, and there is no vector plot artwork on the source page. Its lower panel is selected with the native pixel rectangle `(0, 1530, 1785, 2940)`, producing a 1785 × 1410 PNG without resampling or further lossy compression. This excludes subfigure (a), the original (b) marker and the publication caption while retaining all of Figure 19(b)'s graphical content: the four experimental curves, legend, labels, logarithmic false-alarm axis and numerical ticks. The cropped PNG pixels match the decoded source crop exactly. No curves are traced, values approximated or AUC values added. The composite SVG embeds this PNG at its native aspect ratio; both supplied and extracted panels are embedded as lossless PNG data. The composite metadata records the source PDF, extracted ROC PNG and supplied scenario PNG SHA-256 hashes. The existing About-page illustration `measurement-setup.svg` is unchanged.
- `originals/classification-benchmark.svg`: Combines the original presentation's `ppt/media/image164.png` accuracy-versus-epochs plot with the four MSTAR inputs `image160.png` through `image163.png`, all placed at native pixel dimensions and original aspect ratios. Every plot axis, tick, legend entry and curve is retained unchanged. The SVG wrapper adds only the English label “MSTAR inputs”. The chart compares VGG19, ResNet50, ResNext, EfficientNet, ConvNeXt_1k and ConvNeXt_22k as labelled by the original author. It is presented as a representative experimental comparison, not a reconstruction of all results across all three datasets.

The classification paper's full PDF and conference deck were not accessible through the available public records or local filename search. The existing author presentation provides original scientific graphics explicitly associated with that paper. A low-resolution image of its first page is also embedded in the presentation but is not used as a figure source. The ConvNeXt architecture image in the presentation was inspected; the original benchmark plus inputs was selected because it communicates this publication's comparison more directly without relying on third-party architecture artwork.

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

# Earlier About-page figures

The three-panel Doppler illustration described below is retained as a historical asset; the live About entry now uses the two-row composite documented above. Other About figures remain unchanged.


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
