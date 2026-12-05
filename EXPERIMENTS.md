````
# Experiment Log

This log documents the experiments for each meeting. Validation results are used to compare methods and select configurations; the held-out test set is used only for final evaluation of the selected runs. Results for every random seed are reported, rather than only their averages. Figures are stored in `evidence/`.

## Meeting 1 — Real-data baselines

### Question

How much do oversampling and ordinary augmentation improve Egyptian Mau recall compared with training on the original imbalanced data? Does stronger augmentation lead to a further improvement?

### Experimental setup

The Oxford-IIIT Pet subset contains eight cat breeds. The fixed training split has 15 Egyptian Mau photos and 70 photos for each of the other seven breeds. The validation split contains 20 photos per breed, and the test split contains 30 photos per breed. All runs use the same predefined `data/split.csv` and an ImageNet-pretrained EfficientNet-B0 classifier, trained with the course's standard settings (8 epochs, batch size 64).

The training-data balancing budget is **55 additional Egyptian Mau examples**, making the effective number of Egyptian Mau training examples 70. Each configuration was evaluated with five random seeds (0–4). The primary metric is **Egyptian Mau recall**; **macro-F1** measures performance across all eight classes without weighting the majority breeds more heavily.

The four validation configurations are:

| Run | Method | Additional minority examples |
|---|---|---|
| `m1-real` | Real-data baseline | None |
| `m1-oversample` | Oversampling | 55 repeated real photos |
| `m1-augment` | Ordinary augmentation | 55 randomly transformed real photos |
| `m1-augment-strong` | Stronger augmentation | 55 randomly transformed real photos, using larger transformation ranges |

### How `oversample()` works

The function `oversample(minority_photos, budget, rng)` returns a list of exactly `budget` filenames, allowing repeats. For a nonempty minority list it divides the budget by the number of source photos, repeats every filename the quotient number of times, randomly selects distinct filenames for the remainder using the supplied `rng`, and shuffles the final list with that same generator.

For 15 Egyptian Mau source photos and a budget of 55, each filename is included at least three times; ten randomly selected filenames are included a fourth time. This keeps the extra sampling as even as possible, avoids systematically favouring particular photos, and is reproducible when the same random seed is used. Oversampling does **not** introduce new visual information: the additional training instances reference existing photos.

### How `augment()` works, and why these transforms

The implemented function returns a randomly transformed **copy** of the input PIL image. The selected ordinary augmentation contains:

- Random horizontal flip with probability 0.5.
- Random rotation within ±10°.
- Random brightness variation of 0.2.
- Random contrast variation of 0.2.
- Random saturation variation of 0.1.

These transformations model plausible changes in camera orientation, pose, and lighting while generally preserving recognizable breed features. A separate random transformation can be drawn each time a photo is loaded, increasing visual variability compared with exact repetition. The ranges were deliberately kept moderate to avoid excessive distortion of the cat's appearance.

A second variant changed only the augmentation policy, keeping the dataset, model, balancing budget and training procedure the same:

| Transformation | Ordinary augmentation | Strong augmentation |
|---|---:|---:|
| Horizontal flip probability | 0.5 | 0.5 |
| Maximum absolute rotation | 10° | 20° |
| Brightness variation | 0.2 | 0.3 |
| Contrast variation | 0.2 | 0.3 |
| Saturation variation | 0.1 | 0.2 |

After running both variants, the source code was restored to the **ordinary** augmentation settings shown above. The saved results of the stronger variant remain available under its separate run name.

### Commands

The following commands were used from the project root:

```powershell
uv run synth-data
uv run pytest -q
uv run synth-train --name m1-real --method real
uv run synth-train --name m1-oversample --method oversample
uv run synth-train --name m1-augment --method augment
```

Then, after temporarily increasing the augmentation ranges in `src/synthdata/balance.py`:

```powershell
uv run synth-train --name m1-augment-strong --method augment
```

The ordinary augmentation parameters were restored before proceeding. Results are saved separately in `runs/<name>/results.json`. The comparison plots were generated from these JSON files with:

```powershell
uv run python plot_results.py
```

### Results on validation

The following tables report **all five seeds** for each configuration. The per-seed scores are shown to three decimal places.

#### Egyptian Mau recall — validation

| Seed | Real | Oversampling | Augmentation | Strong augmentation |
|---|---:|---:|---:|---:|
| 0 | 0.450 | 0.750 | 0.700 | 0.650 |
| 1 | 0.500 | 0.650 | 0.700 | 0.750 |
| 2 | 0.550 | 0.650 | 0.700 | 0.750 |
| 3 | 0.400 | 0.700 | 0.750 | 0.750 |
| 4 | 0.600 | 0.700 | 0.750 | 0.700 |
| **Mean** | **0.500** | **0.690** | **0.720** | **0.720** |

#### Macro-F1 — validation

| Seed | Real | Oversampling | Augmentation | Strong augmentation |
|---|---:|---:|---:|---:|
| 0 | 0.861 | 0.905 | 0.892 | 0.891 |
| 1 | 0.851 | 0.868 | 0.886 | 0.893 |
| 2 | 0.877 | 0.898 | 0.892 | 0.900 |
| 3 | 0.846 | 0.886 | 0.887 | 0.887 |
| 4 | 0.865 | 0.892 | 0.905 | 0.898 |
| **Mean (approx.)** | **0.860** | **0.890** | **0.892** | **0.894** |

The figures below show the individual seed values for all four configurations (not just aggregated means):

**Egyptian Mau recall across five seeds**

![Egyptian Mau recall on validation](evidence/m1_recall.png)

**Macro-F1 across five seeds**

![Macro-F1 on validation](evidence/m1_macro_f1.png)

### What I see

Both balancing methods improved minority-class recognition over the real-data baseline. Mean Egyptian Mau recall increased from **0.500** for the baseline to **0.690** with oversampling (+0.190) and **0.720** with ordinary augmentation (+0.220). The gain is visible across the individual seeds, not just in the mean. Macro-F1 also increased, from approximately **0.860** to **0.890** and **0.892**, respectively.

The stronger augmentation variant achieved the **same mean recall (0.720)** as the ordinary variant. Its macro-F1 was only marginally higher (about 0.894 versus 0.892). This small difference does not establish a meaningful advantage from stronger transformations, particularly with only five training seeds.

**Decision based on validation:** retain `m1-augment` (ordinary augmentation) as the preferred augmentation policy because it matches the stronger variant's mean minority recall while applying less aggressive changes to the training photos. The stronger variant is documented as an additional validation experiment, not chosen on the basis of test performance.

### Test results of the three baselines

After making the augmentation selection using validation results, the three baseline runs were evaluated on the held-out test split with their five saved models each:

```powershell
uv run synth-test --run m1-real
uv run synth-test --run m1-oversample
uv run synth-test --run m1-augment
```

Individual test scores are saved in the corresponding `runs/<name>/test-results.json` files. The test split was **not used to select or tune** the augmentation policy.

#### Egyptian Mau recall — test

| Seed | Real | Oversampling | Augmentation |
|---|---:|---:|---:|
| 0 | 0.467 | 0.700 | 0.733 |
| 1 | 0.500 | 0.667 | 0.733 |
| 2 | 0.567 | 0.667 | 0.767 |
| 3 | 0.433 | 0.700 | 0.733 |
| 4 | 0.600 | 0.733 | 0.733 |
| **Mean (approx.)** | **0.513** | **0.693** | **0.740** |

#### Macro-F1 — test

| Seed | Real | Oversampling | Augmentation |
|---|---:|---:|---:|
| 0 | 0.843 | 0.883 | 0.875 |
| 1 | 0.849 | 0.882 | 0.878 |
| 2 | 0.880 | 0.886 | 0.883 |
| 3 | 0.839 | 0.875 | 0.887 |
| 4 | 0.864 | 0.866 | 0.887 |
| **Mean (approx.)** | **0.855** | **0.878** | **0.882** |

*Reporting note:* The test scores in these tables were transcribed from the console output rounded to three decimal places. Means are therefore approximate. The JSON result files contain the original precision. The same three-decimal display convention is used for validation scores.

### Meeting 1 conclusions

The test results follow the overall validation trend. Compared with the original imbalanced baseline, oversampling improved mean test Egyptian Mau recall from approximately **51.3% to 69.3%**, while ordinary augmentation improved it to **74.0%**. Mean test macro-F1 also increased, from about **0.855** for real data to **0.878** for oversampling and **0.882** for augmentation.

The results suggest that balancing the minority class is useful for this dataset and training setup, and that ordinary augmentation may provide an additional benefit over exact repetition. These are empirical findings from a small fixed dataset and five seeds; they do not establish that the same ranking must hold for other architectures or datasets.

The `m1-real`, `m1-oversample`, and `m1-augment` test results serve as the **real-data reference baselines** for Meeting 2.

---

## Meeting 2 — Text-to-image generation

### Research question

Can diffusion-generated Egyptian Mau images improve minority-class recognition compared with real-data baselines, including oversampling and conventional augmentation?

How do changes in generation parameters affect the usefulness of synthetic training data?

### Experimental setup

Synthetic images were generated using Stable Diffusion 1.5 in text-to-image mode on an NVIDIA Tesla T4 GPU.

Four pools of 110 images were generated. In each training run, 55 synthetic images were sampled from the corresponding pool and added to the original 505 training images.

The classifier was ImageNet-pretrained EfficientNet-B0, fine-tuned using the course template.

Each pool was evaluated using five training seeds (0–4). Validation and test evaluation used only real photographs.

### Generation settings

All pools used the same prompt:

> A realistic photograph of an Egyptian Mau cat, silver spotted coat, green eyes, short hair, natural lighting

Negative prompt:

> illustration, painting, cartoon, text, watermark, multiple cats, deformed animal, extra limbs

The model, prompt, resolution (512 × 512), DPM scheduler, initial generation seed (1000), and all other settings were held constant unless explicitly listed below.

| Pool | Guidance | Steps | Parameter changed |
|---|---:|---:|---|
| `m2-base` | 7.5 | 30 | Baseline |
| `m2-guidance2` | 2.0 | 30 | Guidance |
| `m2-guidance15` | 15.0 | 30 | Guidance |
| `m2-steps10` | 7.5 | 10 | Steps |

Each alternative pool changed one setting relative to `m2-base`.

### Commands

Generation used the following commands:

```bash
uv run synth-generate --name m2-base --mode t2i --model sd15 --count 110 --prompt "A realistic photograph of an Egyptian Mau cat, silver spotted coat, green eyes, short hair, natural lighting" --device cuda

uv run synth-generate --name m2-guidance2 --mode t2i --model sd15 --count 110 --prompt "A realistic photograph of an Egyptian Mau cat, silver spotted coat, green eyes, short hair, natural lighting" --guidance 2 --device cuda

uv run synth-generate --name m2-guidance15 --mode t2i --model sd15 --count 110 --prompt "A realistic photograph of an Egyptian Mau cat, silver spotted coat, green eyes, short hair, natural lighting" --guidance 15 --device cuda

uv run synth-generate --name m2-steps10 --mode t2i --model sd15 --count 110 --prompt "A realistic photograph of an Egyptian Mau cat, silver spotted coat, green eyes, short hair, natural lighting" --steps 10 --device cuda
```

Classification experiments:

```bash
uv run synth-train --name m2-base --method synthetic --pool m2-base
uv run synth-train --name m2-guidance2 --method synthetic --pool m2-guidance2
uv run synth-train --name m2-guidance15 --method synthetic --pool m2-guidance15
uv run synth-train --name m2-steps10 --method synthetic --pool m2-steps10
```

The selected model configuration was evaluated on the test set:

```bash
uv run synth-test --run m2-base
```

### Contact sheets and visual assessment

Each pool contains a contact sheet showing the first 24 generated images.

**Baseline pool**

![Baseline contact sheet](pools/m2-base/contact-sheet.jpg)

The images are generally photorealistic, but some cats have exaggerated spotting resembling Bengal cats. Repeated close-up portraits are also visible.

**Low guidance — 2.0**

![Guidance 2 contact sheet](pools/m2-guidance2/contact-sheet.jpg)

Most images are recognizable as cats, but some contain composition and anatomical inconsistencies. Image #0 shows overlapping cat faces. Some portraits are unusually cropped.

**High guidance — 15.0**

![Guidance 15 contact sheet](pools/m2-guidance15/contact-sheet.jpg)

Images show stronger contrast and more saturated colors. Several cats have exaggerated fur patterns and unnaturally intense eyes, suggesting that high guidance can produce visually exaggerated results.

**Fewer generation steps — 10**

![Steps 10 contact sheet](pools/m2-steps10/contact-sheet.jpg)

Image quality is generally comparable to the baseline. However, exaggerated coat markings, repeated close-up compositions, and occasional compositional defects are still present.

**Observed failure categories:**

- Breed ambiguity: some cats resemble Bengal cats rather than Egyptian Mau.
- Exaggerated coat patterns: unusually large or high-contrast spots.
- Anatomical/composition artifacts: overlapping faces or abnormal image composition.
- Limited visual diversity: repeated close-up portraits and similar poses.
- Unrealistic appearance: excessively saturated eyes or colors.

These observations are based on the first 24 images displayed in each contact sheet, not a systematic inspection of all 110 images.

### Validation results

#### Egyptian Mau recall

| Seed | Base | Guidance 2 | Guidance 15 | Steps 10 |
|---|---:|---:|---:|---:|
| 0 | 0.800 | 0.800 | 0.750 | 0.800 |
| 1 | 0.750 | 0.800 | 0.700 | 0.750 |
| 2 | 0.750 | 0.700 | 0.650 | 0.750 |
| 3 | 0.850 | 0.800 | 0.750 | 0.850 |
| 4 | 0.850 | 0.850 | 0.800 | 0.800 |
| **Mean** | **0.800** | **0.790** | **0.730** | **0.790** |

#### Macro-F1

| Seed | Base | Guidance 2 | Guidance 15 | Steps 10 |
|---|---:|---:|---:|---:|
| 0 | 0.918 | 0.906 | 0.899 | 0.918 |
| 1 | 0.893 | 0.874 | 0.880 | 0.887 |
| 2 | 0.906 | 0.886 | 0.886 | 0.900 |
| 3 | 0.906 | 0.887 | 0.893 | 0.906 |
| 4 | 0.925 | 0.906 | 0.919 | 0.906 |
| **Mean** | **0.910** | **0.892** | **0.895** | **0.903** |

The reported means are calculated from the rounded console values. Full-precision results are available in the experiment JSON files.

### Validation plots

#### Egyptian Mau recall across five seeds

![Meeting 2 recall](evidence/m2_recall.png)

#### Macro-F1 across five seeds

![Meeting 2 Macro-F1](evidence/m2_macro_f1.png)

### Observations and pool selection

The baseline generation settings achieved the highest mean Egyptian Mau recall (0.800) and Macro-F1 (approximately 0.910).

Reducing guidance to 2.0 produced slightly lower results.

Increasing guidance to 15.0 reduced mean Egyptian Mau recall to 0.730 and led to visually exaggerated images.

Reducing generation steps from 30 to 10 produced results close to the baseline, although the mean Macro-F1 was slightly lower.

**The selected pool is `m2-base`**, based on its validation performance across all five seeds.

The decision was made before evaluating the selected pool on the test set.

### Final test results — selected pool

The five saved models trained using `m2-base` were evaluated on the held-out test set.

| Seed | Egyptian Mau recall | Macro-F1 |
|---|---:|---:|
| 0 | 0.767 | 0.888 |
| 1 | 0.767 | 0.887 |
| 2 | 0.667 | 0.882 |
| 3 | 0.733 | 0.887 |
| 4 | 0.800 | 0.883 |
| **Mean** | **0.747** | **0.885** |

#### Comparison with Meeting 1 baselines

| Method | Mean test Egyptian Mau recall | Mean test Macro-F1 |
|---|---:|---:|
| Real-data baseline | 0.513 | 0.855 |
| Oversampling | 0.693 | 0.878 |
| Conventional augmentation | 0.740 | 0.882 |
| **Synthetic data — `m2-base`** | **0.747** | **0.885** |

### Conclusions

Synthetic data substantially improved mean Egyptian Mau recall compared with the original imbalanced baseline; statistical significance was not tested.

The selected synthetic pool achieved a mean test recall of approximately 0.747, compared with 0.513 for the real-data baseline.

However, its advantage over conventional augmentation was very small: 0.747 versus 0.740.

The validation results favored `m2-base`, and the test results confirmed that it was competitive with the strongest real-data balancing method.

The experiment does not establish that diffusion-generated images are consistently superior to ordinary augmentation. Synthetic data generation is computationally more expensive and can introduce unrealistic visual features or ambiguous class labels.

For this task, synthetic images appear useful, but the limited improvement over conventional augmentation does not yet justify a strong recommendation to replace simpler methods.

## Meeting 3 — Generation from training photos

### Goal

In this meeting we generated new Egyptian Mau images from the 15 real training photos and checked how close the synthetic images should be to the source photos.

We compared two generation modes:

- **img2img** — the source photo is the starting point and part of it is replaced by noise, then reconstructed;
- **IP-Adapter** — the source photo is used as a reference that steers generation of a new image.

The key question was whether synthetic images should stay close to the original photos or whether more diverse images are more useful for training the classifier.

---

### Experimental setup

We kept the text prompt fixed and changed only one setting at a time.

For **img2img** we tested:

- strength = 0.3
- strength = 0.5
- strength = 0.7
- strength = 0.9

For **IP-Adapter** we tested:

- scale = 0.3
- scale = 0.5
- scale = 0.7
- scale = 1.0

Each pool contained 110 generated images.  
Each run was trained with 5 random seeds.

---

### Visual inspection

The contact sheets showed a clear difference between the two modes.

- **img2img** kept more of the original pose and background.
- At **low strength**, many images were near copies of the source photos.
- At **higher strength**, images became more diverse while still often preserving visible Egyptian Mau features.

For **IP-Adapter**:

- the generated cats usually kept the general coat colour and pattern,
- but the pose and background were more often changed,
- which produced more variety, but sometimes also weaker similarity to the source breed examples.

In general, **near copies add little new information**, while images that are too different may lose important breed-specific features. The best results suggested that a fairly strong transformation in img2img was still useful.

---

### Validation results

Average validation results over 5 seeds:

| Run | Recall (Egyptian Mau) | Macro-F1 |
|---|---:|---:|
| m3-img2img-03 | 0.730 | 0.895 |
| m3-img2img-05 | 0.760 | 0.901 |
| m3-img2img-07 | 0.770 | 0.901 |
| **m3-img2img-09** | **0.800** | **0.905** |
| **m3-ip-03** | **0.740** | **0.899** |
| m3-ip-05 | 0.730 | 0.899 |
| m3-ip-07 | 0.700 | 0.894 |
| m3-ip-10 | 0.730 | 0.898 |

Best pool for **img2img**:
- **m3-img2img-09**

Best pool for **IP-Adapter**:
- **m3-ip-03**

---

### Test results of the chosen runs

We tested the best run of each mode on the test set.

#### m3-img2img-09

| Seed | Recall (Egyptian Mau) | Macro-F1 |
|---|---:|---:|
| 0 | 0.767 | 0.888 |
| 1 | 0.733 | 0.891 |
| 2 | 0.667 | 0.870 |
| 3 | 0.733 | 0.891 |
| 4 | 0.800 | 0.887 |
| **Mean** | **0.740** | **0.885** |

#### m3-ip-03

| Seed | Recall (Egyptian Mau) | Macro-F1 |
|---|---:|---:|
| 0 | 0.733 | 0.883 |
| 1 | 0.700 | 0.873 |
| 2 | 0.733 | 0.887 |
| 3 | 0.667 | 0.882 |
| 4 | 0.800 | 0.887 |
| **Mean** | **0.727** | **0.882** |

---

### Comparison with previous meetings

| Method | Recall (Egyptian Mau) | Macro-F1 |
|---|---:|---:|
| M1: Real | 0.513 | 0.855 |
| M1: Oversampling | 0.693 | 0.878 |
| M1: Augmentation | 0.740 | 0.882 |
| M2: Base text-to-image | 0.747 | 0.885 |
| M3: img2img (best) | 0.740 | 0.885 |
| M3: IP-Adapter (best) | 0.727 | 0.882 |

---

### Conclusions

The best validation result in Meeting 3 was obtained by **img2img with strength 0.9**.  
For IP-Adapter, the best validation result was obtained by **scale 0.3**.

On the test set:

- **img2img** reached **0.740 recall** and **0.885 macro-F1**,
- **IP-Adapter** reached **0.727 recall** and **0.882 macro-F1**.

This means that Meeting 3 methods were **useful**, because they clearly improved over the imbalanced real-data baseline from Meeting 1. However, they **did not beat the best result from Meeting 2 in a meaningful way**.

The results suggest that:

- synthetic images should not be almost exact copies,
- but they also should not drift too far away from real Egyptian Mau examples,
- a stronger img2img transformation can still be useful,
- IP-Adapter gave more variety, but in this experiment it was slightly weaker than img2img.

Overall, **Meeting 3 confirms that source-guided synthetic generation can work, but here it did not provide a clear practical advantage over the simpler Meeting 2 text-to-image baseline or standard augmentation from Meeting 1.**


## Meeting 4 — Editing Training Photos

### Goal

The goal was to investigate whether changing the backgrounds and framing of real Egyptian Mau photographs improves classification performance.

Unlike text-to-image and img2img generation, these methods preserve the original cat while modifying its surroundings.

We compared two approaches:

- **Inpainting:** replacing the background while preserving the original cat.
- **Outpainting:** extending the original photograph to create a wider scene.

### Experimental setup

We generated four pools containing 110 images each.

| Pool | Method | Settings |
|---|---|---|
| `m4-inpaint-one` | Inpainting | One background prompt: cat on a sofa in a living room |
| `m4-inpaint-multi` | Inpainting | Three backgrounds: garden, living room, wooden terrace |
| `m4-outpaint-125` | Outpainting | Scale 1.25 |
| `m4-outpaint-175` | Outpainting | Scale 1.75 |

All images were generated from the real Egyptian Mau training photographs.

The inpainting generator skipped `Egyptian_Mau_165` because its segmentation annotation does not correctly identify the cat.

Each classifier training run used 55 randomly selected synthetic images added to the original 505 training photographs.

Each pool was evaluated using five random seeds, giving **20 classifier training runs**.

### Validation results

Average results across five seeds:

| Pool | Egyptian Mau recall | Macro-F1 |
|---|---:|---:|
| `m4-inpaint-one` | 0.710 | 0.882 |
| **`m4-inpaint-multi`** | **0.720** | 0.881 |
| `m4-outpaint-125` | 0.670 | 0.883 |
| **`m4-outpaint-175`** | **0.690** | **0.892** |

Multiple background prompts produced slightly better recall than a single background.

For outpainting, scale 1.75 achieved higher recall and Macro-F1 than scale 1.25.

The best pools were selected using validation recall as the primary criterion:

- **Inpainting:** `m4-inpaint-multi`
- **Outpainting:** `m4-outpaint-175`

### Validation plots

![Meeting 4 recall](evidence/m4_recall.png)

![Meeting 4 Macro-F1](evidence/m4_macro_f1.png)

### Contact sheets

The generated images and their editing masks are available in the contact sheets:

- [Inpainting — one background](pools/m4-inpaint-one/contact-sheet.jpg)
- [Inpainting — multiple backgrounds](pools/m4-inpaint-multi/contact-sheet.jpg)
- [Outpainting — scale 1.25](pools/m4-outpaint-125/contact-sheet.jpg)
- [Outpainting — scale 1.75](pools/m4-outpaint-175/contact-sheet.jpg)

Inpainting is intended to preserve the cat while changing its background. Outpainting extends the framing around the original photograph.

Potential issues include unrealistic backgrounds, artifacts near the fur boundary, repeated background patterns, and artificial framing.

The experiment also considers whether identical backgrounds might become shortcuts for the classifier. The validation results alone do not establish whether such shortcuts were learned.

### Test results

The selected models were evaluated on the independent test dataset.

| Seed | Inpaint-multi recall | Inpaint-multi Macro-F1 | Outpaint-175 recall | Outpaint-175 Macro-F1 |
|---|---:|---:|---:|---:|
| 0 | 0.767 | 0.879 | 0.633 | 0.861 |
| 1 | 0.733 | 0.869 | 0.533 | 0.858 |
| 2 | 0.667 | 0.881 | 0.600 | 0.872 |
| 3 | 0.733 | 0.887 | 0.600 | 0.864 |
| 4 | 0.767 | 0.871 | 0.667 | 0.878 |
| **Mean** | **0.733** | **0.877** | **0.607** | **0.867** |

### Comparison with previous meetings

| Method | Mean test recall | Mean test Macro-F1 |
|---|---:|---:|
| M1 — Original data | 0.513 | 0.855 |
| M1 — Oversampling | 0.693 | 0.878 |
| M1 — Augmentation | 0.740 | 0.882 |
| M2 — Text-to-image | **0.747** | **0.886** |
| M3 — img2img | 0.740 | 0.885 |
| M3 — IP-Adapter | 0.727 | 0.883 |
| M4 — Inpainting | 0.733 | 0.877 |
| M4 — Outpainting | 0.607 | 0.866 |

### Meeting 4 conclusions

Changing the background or extending the frame did not outperform the strongest earlier methods. Multiple-background inpainting achieved a mean test recall of **0.733**, close to ordinary augmentation (**0.740**), whereas outpainting achieved only **0.607**.

The lower outpainting result suggests that adding more surrounding scenery did not supply the kind of variation the classifier needed in this experiment. Inpainting was more competitive, but there is no clear evidence that background replacement was better than creating new cat images or using conventional augmentation. These observations refer to this dataset and the tested configurations; they do not prove that the same ranking applies elsewhere.

## Final comparison

### Runs chosen in Meetings 1–4

The final comparison includes the best or required test runs from each meeting:

- **Meeting 1**
  - `m1-real`
  - `m1-oversample`
  - `m1-augment`
- **Meeting 2**
  - `m2-base`
- **Meeting 3**
  - `m3-img2img-09`
  - `m3-ip-03`
- **Meeting 4**
  - `m4-inpaint-multi`
  - `m4-outpaint-175`

### Results

The table below summarizes the mean test results across five seeds.

| Method | Mean Egyptian Mau recall | Recall spread (std) | Mean Macro-F1 | Δ recall vs oversampling | Δ recall vs augmentation |
|---|---:|---:|---:|---:|---:|
| Real | 0.513 | 0.069 | 0.855 | -0.180 | -0.227 |
| Oversampling | 0.693 | 0.028 | 0.878 | 0.000 | -0.047 |
| Augmentation | 0.740 | 0.015 | 0.882 | +0.047 | 0.000 |
| Text-to-image | 0.747 | 0.051 | 0.886 | +0.054 | +0.007 |
| Img2Img | 0.740 | 0.049 | 0.885 | +0.047 | 0.000 |
| IP-Adapter | 0.727 | 0.049 | 0.883 | +0.034 | -0.013 |
| Inpainting | 0.733 | 0.041 | 0.877 | +0.040 | -0.007 |
| Outpainting | 0.607 | 0.049 | 0.866 | -0.086 | -0.133 |

### Final plots

#### Egyptian Mau recall — test comparison
![Meeting 5 Recall](evidence/m5_recall.png)

#### Macro-F1 — test comparison
![Meeting 5 Macro-F1](evidence/m5_macro_f1.png)

### Did the validation ranking hold on the test photos?

The general picture from validation mostly carried over to the test set.

The strongest methods on validation remained competitive on test, and the weakest method, outpainting, also remained clearly weak on test. The best test result was obtained by the **text-to-image** method from Meeting 2 (`m2-base`), which reached a mean Egyptian Mau recall of **0.747** and a mean Macro-F1 of **0.886**.

However, the differences among the strongest methods were small. In particular:

- **augmentation** reached **0.740** recall,
- **text-to-image** reached **0.747** recall,
- **img2img** reached **0.740** recall,
- **inpainting** reached **0.733** recall.

Because these differences are small compared with the seed-to-seed spread, the test set does not provide strong evidence that one of these top methods is clearly better than the others.

### Interpretation

The results show that adding synthetic Egyptian Mau images can help compared with the original imbalanced training set.

Compared with the plain real-data baseline:

- **text-to-image** improved recall from **0.513** to **0.747**,
- **img2img** improved it to **0.740**,
- **IP-Adapter** improved it to **0.727**,
- **inpainting** improved it to **0.733**.

However, the key comparison is not against the weak imbalanced baseline, but against the simpler classical methods from Meeting 1.

In that comparison, most synthetic methods improved upon oversampling, but **outpainting performed worse**. None demonstrated a clear advantage over augmentation: text-to-image was marginally better, img2img was equal in mean recall, and the other synthetic methods were worse. The best synthetic method, **text-to-image**, improved recall over augmentation by only **0.007**. This is a very small difference in practical terms.

### What seems to matter?

From the earlier meetings and the final comparison, several patterns emerge:

- **Meeting 2:** generation settings mattered, but moderate settings worked best. Very high guidance did not help.
- **Meeting 3:** images generated from real training photos were useful, especially img2img at high strength, but they did not clearly beat the best text-to-image pool.
- **Meeting 4:** changing only the background was not enough to produce a clear improvement. Inpainting was acceptable, but outpainting performed poorly.

This suggests that the classifier benefits mainly from **additional plausible cat examples**, not simply from new framing or backgrounds.

### Cost and practical trade-offs

Oversampling and ordinary augmentation are simple and cheap.

Synthetic methods required:

- generating whole image pools,
- storing manifests and contact sheets,
- visually checking failures,
- training extra runs for each pool.

So although synthetic data can work, it comes with a higher computational and organizational cost. Exact GPU-time comparisons and the percentage of visually unsuccessful generations are not quantified here; the contact-sheet observations are qualitative and should not be reported as a measured failure rate.

### Recommendation

**Recommendation: revise, not fully adopt.**

Synthetic data is **promising** for this task, because several synthetic methods performed competitively and improved over the imbalanced baseline. However, in this project it did **not** show a clear practical advantage over standard augmentation.

The best synthetic method, **text-to-image**, achieved the highest mean recall, but the gain over augmentation was very small. Because of that, the current evidence does not justify replacing the simpler real-data methods.

A reasonable conclusion is:

- **use augmentation as the main baseline solution,**
- **treat synthetic data as an optional extension,**
- **revise the generation strategy further if we want to prove a clear advantage.**

### Final answer to the course question

For this task, synthetic Egyptian Mau images can improve recognition compared with the original imbalanced dataset, but they do **not clearly outperform** the best classical real-data baseline.

Therefore, synthetic data should currently be treated as a **promising but not yet necessary** method for this classification problem.

````