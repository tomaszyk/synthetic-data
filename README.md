# Laboratory 1 - Can a model learn to recognize less frequently represented cat breeds more accurately?

## 1. What is this project about?

The aim of this project is to train a model to recognize different cat breeds from photographs. To do this, we use training datasets containing photographs of each breed.

A problem arises when one breed has far fewer photographs than the others. This creates a situation in which the model's picture of the “world” is distorted.

That is exactly the situation in our project. We have 70 photographs for each of seven breeds, but only 15 for the eighth breed — Egyptian Mau. This means the model is likely to learn to recognize the seven well-represented breeds much better than Egyptian Mau. As a result, Egyptian Mau cats may be classified as belonging to other breeds.

In this project, we investigate how to improve recognition of Egyptian Mau without having to obtain new photographs.

We compare two ways of addressing the problem:

- **Oversampling** — reusing the same photographs multiple times (the dataset is brought up to 70 Egyptian Mau examples by repeating the original 15 photographs).
- **Data augmentation** — creating slightly modified versions of existing photographs (the dataset is brought up to 70 Egyptian Mau examples using modified versions of the original 15 photographs).

We then check which method produces better results.

## 2. What is the problem?

Artificial intelligence systems learn to recognize objects from examples.

If we want to teach such a system to recognize a particular cat breed, we show it photographs of that breed and tell it what they depict (which specific breed it is).

Over time, the system learns to identify characteristic features that distinguish one breed from another.

The problem arises when some categories have significantly fewer examples than others.

In our case, the model receives:

| Cat breed | Number of training photographs |
|---|---:|
| Abyssinian | 70 |
| Bengal | 70 |
| Birman | 70 |
| Bombay | 70 |
| Egyptian Mau | **15** |
| Ragdoll | 70 |
| Russian Blue | 70 |
| Siamese | 70 |

This situation is called an **imbalanced dataset**.

It may cause the system to recognize breeds with many training photographs accurately while making more mistakes on the breed represented by only a small number of examples.

## 3. How did we try to solve this problem?

We conducted three types of experiments.

### Experiment 1 — no additional photographs

First, we trained the model to recognize cat breeds using the original data (only 15 photographs of Egyptian Mau).

This experiment provides a baseline against which we can assess whether the other methods actually help.

### Experiment 2 — repeating existing photographs

In the second experiment, we used a method called *oversampling*.

Because we had only 15 photographs of Egyptian Mau, compared with 70 for each other breed, we added 55 repetitions of existing photographs to the training process.

This gave the model a total of 70 Egyptian Mau examples, although 55 of them were repeated copies of the 15 original photographs.

We distributed the repetitions as evenly as possible among the photographs.

**Details of the `oversample()` method:** The function takes a list of Egyptian Mau photographs, the number of additional examples required (`budget` — 55 photographs), and a pseudorandom number generator (`rng`). We divide 55 by 15, giving three complete repetitions of each photograph (45 examples, ensuring an even distribution) and a remainder of 10. We then randomly select 10 distinct photographs for one further repetition and shuffle the complete list. As a result, 10 photographs appear four times each and the remaining five appear three times each among the additional examples.

**Important:** This method does not create new photographs. It simply makes the model encounter examples of the underrepresented breed more often during training.

### Experiment 3 — modifying existing photographs

In the third experiment, we applied *data augmentation*.

Instead of repeating identical photographs, we created modified versions of them.

The photographs could be:

- flipped horizontally,
- rotated slightly,
- brightened or darkened,
- adjusted in contrast and color saturation.

**Exact settings for standard augmentation (`augment()`):** A horizontal flip with probability 0.5 (50%); a random rotation between −10° and +10°; random brightness variation of 0.2; contrast variation of 0.2; and color saturation variation of 0.1. Under the standard interpretation of these settings, the brightness and contrast factors range from 0.8 to 1.2, while the saturation factor ranges from 0.9 to 1.1, where a value of 1 means no change. The function returns a modified copy of the image; the original remains unchanged.

This allowed the model to see the same cat under slightly different conditions.

We wanted to find out whether this variety would help it recognize the breed's characteristic features more accurately.

We also compared two augmentation variants: milder and stronger modifications.

**Parameter comparison (standard → stronger augmentation):** Horizontal flip probability: 0.5 → 0.5; maximum rotation: ±10° → ±20°; brightness variation: 0.2 → 0.3; contrast variation: 0.2 → 0.3; saturation variation: 0.1 → 0.2. In the second variant, we changed only the transformation ranges. After the experiment, we restored the standard augmentation settings in the code.

## 4. How did we evaluate performance?

We used the Oxford-IIIT Pet dataset, which contains photographs of different cat breeds.

The photographs were divided into three groups:

| Dataset | Number of photographs | Purpose |
|---|---:|---|
| Training | 505 | The model learns to recognize breeds (7 breeds × 70 photographs + 15 Egyptian Mau photographs) |
| Validation | 160 | We compare the three methods (original dataset with 15 Egyptian Mau photographs, oversampling, and augmentation) and identify which produces the best results |
| Test | 240 | We assess the final performance on photographs not used for training or for selecting settings |

We repeated each experimental variant five times because training results can vary slightly depending on random initial settings.

We used the EfficientNet-B0 image classification model, which had already been pretrained to analyze photographs. We adapted it to recognize eight cat breeds.

**Training parameters:** We used EfficientNet-B0 pretrained on ImageNet (*transfer learning*). Each training run lasted 8 epochs, with a batch size of 64. Each variant was run five times using random seeds 0, 1, 2, 3, and 4. An *epoch* means one pass through the training data, while *batch size* is the number of photographs processed in one batch.

### How do we measure performance?

We were mainly interested in two metrics:

**Recall for Egyptian Mau** — measures the proportion of photographs actually showing this breed that the model correctly identified.

**Formula:**

\[
\mathrm{Recall}=\frac{TP}{TP+FN}
\]

Here, **TP** (*true positives*) is the number of Egyptian Mau photographs correctly identified, and **FN** (*false negatives*) is the number of Egyptian Mau photographs incorrectly assigned to other breeds.

For example, if the model correctly identifies 15 out of 20 Egyptian Mau photographs, recall is 75%.

**Macro-F1** — evaluates recognition quality across all eight breeds, giving each breed equal weight.

**Formula:**

\[
\mathrm{Macro\text{-}F1}=\frac{F1_1+F1_2+\cdots+F1_8}{8}
\]

Here, **F1₁, F1₂, …, F1₈** are the F1 scores for the eight cat breeds. Thus, all eight breeds have equal weight.

This allows us to check whether improving recognition of Egyptian Mau comes at the cost of poorer results for the other breeds.

## 5. What results did we obtain?

First, we compared the methods on the validation dataset.

| Method | Mean Egyptian Mau recall |
|---|---:|
| No data balancing | 50% |
| Repeating photographs (oversampling) | 69% |
| Modifying photographs (augmentation) | **72%** |
| Stronger augmentation | **72%** |

Both methods produced a clear improvement.

Stronger augmentation did not improve mean recall compared with standard augmentation. We therefore decided to keep the milder transformations.

### Final results

After selecting the method (augmentation), we evaluated performance on a separate test dataset.

| Method | Mean Egyptian Mau recall | Mean macro-F1 |
|---|---:|---:|
| No data balancing | 51.3% | 0.855 |
| Oversampling | 69.3% | 0.878 |
| Augmentation | **74.0%** | **0.882** |

The best result was achieved with augmentation.

Compared with the initial experiment, the proportion of Egyptian Mau photographs correctly recognized increased by approximately **22.7 percentage points**.

At the same time, macro-F1 improved, indicating that better recognition of Egyptian Mau was accompanied by an improvement in overall classification quality in our experiment.

## 6. What did we learn from the experiment?

The results suggest that it is possible to improve an image recognition system without obtaining new photographs.

Simply reusing existing photographs more frequently produced a noticeable improvement.

We obtained even better results when the model also learned from modified versions of those photographs.

This does not mean that augmentation will always be the best solution. We worked with one specific dataset, one type of model, and five repetitions of each experiment.

Results may differ in another task.

**Main conclusion:** The way training data is prepared can have a significant impact on how well an artificial intelligence system recognizes underrepresented categories.

## 7. Technical information and project code

This project was based on a template provided for the *Synthetic Data* course.

As part of the assignment, we independently implemented two functions in `src/synthdata/balance.py`:

- `oversample()` — selects photographs to be reused.
- `augment()` — creates randomly modified versions of photographs.

The remaining components of the template make it possible to download the data, train the model, and calculate the results.

A detailed description of the experiments, the results of all five repetitions, the commands used, and the charts can be found in **[EXPERIMENTS.md](EXPERIMENTS.md)**.

The code and experiment results are available in the `src/`, `runs/`, and `evidence/` directories.


## Laboratory 2 - Can AI-generated images improve cat breed recognition?

### 1. Why did we conduct another experiment?

In the first laboratory, we investigated whether recognition of the Egyptian Mau breed could be improved by repeatedly using the same photographs (*oversampling*) or by creating modified versions of existing photographs (*data augmentation*).

Both methods improved the classifier's performance. Data augmentation was particularly effective, increasing the proportion of correctly recognized Egyptian Mau cats on the test dataset from 51.3% to 74.0%.

However, both methods have a limitation: they rely entirely on information contained in the original 15 photographs. Rotating a photograph or adjusting its brightness does not allow the model to see a completely different cat.

We therefore decided to test a new approach: **generate synthetic photographs of Egyptian Mau cats and investigate whether they improve the classifier's recognition performance.**

### 2. How can we generate synthetic photographs of Egyptian Mau cats?

We used **Stable Diffusion 1.5** to generate the photographs.

Stable Diffusion is an artificial intelligence model that can create images from text descriptions, an approach known as *text-to-image generation*. For example, we can ask it to generate a realistic photograph of a silver Egyptian Mau cat with green eyes and distinctive spots.

Its operation is based on a technique called **diffusion**.

During the training of diffusion models, Gaussian noise is gradually added to images. Initially, the original photograph remains recognizable, but after many steps of adding noise, the image becomes completely unrecognizable and consists almost entirely of random noise.

During training, the model learns to predict the noise added to an image. During generation, these predictions can be used to gradually remove noise. The process starts with random noise, which is transformed step by step into an image corresponding to the text description.

In Stable Diffusion, these operations are performed not directly on image pixels, but on a compressed representation of the image. Only at the end is the resulting representation converted into a visible image.

The text description guides the model toward generating an image with the requested features.

**Important:** We did not train Stable Diffusion during this experiment. Instead, we used an already pretrained model to generate new images based on a description of the Egyptian Mau breed.

### 3. How did we prepare the synthetic images?

We generated four pools of Egyptian Mau photographs. Each pool contained **110 images** with a resolution of 512 × 512 pixels.

We used the same text prompt in every case:

> A realistic photograph of an Egyptian Mau cat, silver spotted coat, green eyes, short hair, natural lighting

We also used a *negative prompt*, which specifies elements that the model should avoid generating. These included illustrations, text, watermarks, extra limbs, and multiple cats in one photograph.

Our goal was to obtain images that resembled real photographs of cats as closely as possible.

However, we did not assume that every generated image would be correct. A generative model may produce a cat with an unnatural appearance, incorrect anatomy, or coat patterns characteristic of another breed.

For this reason, in addition to evaluating the classifier's performance, we visually inspected samples of the generated images.

### 4. Why did we generate four different image pools?

We wanted to investigate whether the generator's settings affect the quality of synthetic images and, consequently, the classifier's performance.

We compared two Stable Diffusion parameters:

**Guidance** — determines how strongly the model follows the text description when generating an image.

With a low guidance value, the model has greater freedom when generating images. With a high value, it follows the text more strongly, but may exaggerate certain features, such as coat patterns or eye color.

**Steps** — the number of steps used to gradually transform noise into an image.

More steps mean additional stages of image generation and generally higher computational cost. However, increasing the number of steps does not guarantee that an image will be better or more useful for training the classifier.

We used the following settings:

| Pool | Guidance | Steps | Purpose |
|---|---:|---:|---|
| `m2-base` | 7.5 | 30 | Baseline settings |
| `m2-guidance2` | 2.0 | 30 | Effect of low guidance |
| `m2-guidance15` | 15.0 | 30 | Effect of high guidance |
| `m2-steps10` | 7.5 | 10 | Effect of reducing generation steps |

In each alternative configuration, **only one parameter was changed relative to the baseline settings**.

This allowed us to compare the effects of individual parameters rather than changing several settings simultaneously.

### 5. How did we use the generated images?

In the first laboratory, our training dataset contained 505 photographs:

- 490 photographs of seven well-represented breeds,
- 15 photographs of Egyptian Mau cats.

In the second laboratory, we added **55 generated Egyptian Mau images** to the same dataset. These were randomly selected from the corresponding pool of 110 images.

As a result, each training dataset contained 560 examples, including 70 Egyptian Mau examples: 15 real photographs and 55 synthetic images.

Why did we generate 110 images if we only needed 55?

We wanted to have a larger pool from which we could randomly select images for individual training runs. This meant that we did not have to use exactly the same synthetic photographs every time.

Each of the four configurations was evaluated in five training runs using different random seeds.

In total, we performed **20 classifier training runs**.

We continued to use EfficientNet-B0 so that the new results could be compared with those obtained in the first laboratory.

### 6. How did we evaluate the effectiveness of synthetic images?

We used the same two evaluation metrics as in the previous laboratory:

**Egyptian Mau recall** — measures the proportion of real Egyptian Mau photographs that the classifier correctly recognizes.

**Macro-F1** — measures classification performance across all eight breeds, giving each breed equal importance.

This is important because we want to improve Egyptian Mau recognition without significantly reducing performance on the other breeds.

We evaluated the classifier using **only real photographs**, not images generated by Stable Diffusion.

First, we compared all four configurations on the validation dataset. After selecting the best-performing configuration, we evaluated it on a separate test dataset.

This procedure helps reduce the risk of choosing settings that perform particularly well on the test photographs by chance.

### 7. What results did we obtain?

The table below presents the average validation results across five training runs.

| Pool | Egyptian Mau recall | Macro-F1 |
|---|---:|---:|
| `m2-base` | **80.0%** | **0.910** |
| `m2-guidance2` | 79.0% | 0.892 |
| `m2-guidance15` | 73.0% | 0.895 |
| `m2-steps10` | 79.0% | 0.903 |

The best validation results were obtained with the baseline generation settings: guidance 7.5 and 30 denoising steps. This configuration reached **80.0% Egyptian Mau recall** and **0.910 macro-F1** on validation. Neither stronger nor weaker guidance improved upon these results.

We selected `m2-base` using the validation results and evaluated it on the independent test set. Its mean test scores across five seeds were **74.7% Egyptian Mau recall** and approximately **0.886 macro-F1**.

This was substantially better than training on the imbalanced real-data baseline (51.3% test recall), but only slightly better than ordinary augmentation (74.0%). Therefore, synthetic text-to-image data was useful, but its practical advantage over inexpensive conventional augmentation remained uncertain.

The full experimental settings, per-seed results and generated-image evidence are documented in **[EXPERIMENTS.md](EXPERIMENTS.md)**.

## Laboratory 3 — Can generating images from real training photos improve cat breed recognition?

### 1. Why did we conduct another experiment?

In Laboratory 2, we used Stable Diffusion to generate synthetic Egyptian Mau photographs based only on a text description.

The results showed that synthetic images could improve recognition of the underrepresented breed. However, the improvement over conventional data augmentation was very small.

This time, we decided to investigate a different approach.

Instead of generating images using only a text description, we also provided the generator with **real photographs of Egyptian Mau cats**.

We wanted to answer an important question:

**How similar should synthetic images be to the original photographs to provide useful information for training a classifier?**

Images that are almost identical to the originals may add little new information. On the other hand, images that differ too much may no longer represent the Egyptian Mau breed correctly.

Our goal was to find a useful balance between similarity and variety.

### 2. How can we generate images from existing photographs?

We compared two methods available in Stable Diffusion: **image-to-image (img2img)** and **IP-Adapter**.

#### Image-to-image (img2img)

In this method, the generator starts with an existing photograph.

Noise is added to the image, and Stable Diffusion then uses its denoising process to create a modified version.

The main parameter is **strength**, which controls how strongly the original image is changed.

- **Low strength** — the generated image remains very similar to the original photograph.
- **High strength** — more of the original information is replaced, allowing the model to create a substantially different image.

For example, with low strength, the generated photograph may preserve the original cat's pose, appearance, and background.

With higher strength, the generator has more freedom to change these elements.

#### IP-Adapter

IP-Adapter uses the original photograph differently.

Instead of starting the generation process directly from that photograph, it uses the image as an additional reference.

The model generates a new image while taking information from both the text description and the reference photograph.

The main parameter is **IP-Adapter scale**.

- **Low scale** — the original photograph has less influence on generation.
- **High scale** — the generated image is more strongly guided by the reference photograph.

This method can preserve some visual characteristics of the original cat while allowing the model to generate a different composition.

The important difference is that **img2img modifies an existing image, while IP-Adapter uses an existing image to guide the creation of a new one**.

### 3. How did we prepare the experiment?

We used the same **15 real Egyptian Mau training photographs** as in the previous laboratories.

Only training photographs were used as sources for generation. We did not use validation or test photographs, because that would compromise the independence of the evaluation.

Both methods used the same text prompt:

> A realistic photograph of an Egyptian Mau cat, silver spotted coat, green eyes, short hair, natural lighting

We generated eight pools, each containing **110 synthetic images**.

For img2img, we tested four strength values:

| Pool | Strength |
|---|---:|
| `m3-img2img-03` | 0.3 |
| `m3-img2img-05` | 0.5 |
| `m3-img2img-07` | 0.7 |
| `m3-img2img-09` | 0.9 |

For IP-Adapter, we tested four scale values:

| Pool | IP-Adapter scale |
|---|---:|
| `m3-ip-03` | 0.3 |
| `m3-ip-05` | 0.5 |
| `m3-ip-07` | 0.7 |
| `m3-ip-10` | 1.0 |

The generator used the 15 source photographs in turn, ensuring that each photograph was used approximately equally often.

The corresponding images from different pools started from the same source photograph and random seed, making the effects of parameter changes easier to compare.

In total, we generated **880 synthetic images**.

### 4. How did we use the generated images?

We followed the same classification procedure as in Laboratory 2.

For each training run, we randomly selected 55 synthetic images from the corresponding pool and added them to the original 505 training photographs.

This produced 560 training examples, including 70 Egyptian Mau examples: 15 real photographs and 55 synthetic images.

We continued using the pretrained EfficientNet-B0 classifier.

Each of the eight pools was evaluated using five random seeds.

In total, we performed **40 classifier training runs**.

As before, we evaluated performance using Egyptian Mau recall and Macro-F1.

We used real photographs for validation and testing to measure how well the classifier recognizes actual cats, rather than only synthetic images.

### 5. What results did we obtain?

The table below presents the average validation results across five training runs for each configuration.

| Pool | Egyptian Mau recall | Macro-F1 |
|---|---:|---:|
| `m3-img2img-03` | 73.0% | 0.895 |
| `m3-img2img-05` | 76.0% | 0.901 |
| `m3-img2img-07` | 77.0% | 0.901 |
| **`m3-img2img-09`** | **80.0%** | **0.905** |
| **`m3-ip-03`** | **74.0%** | **0.899** |
| `m3-ip-05` | 73.0% | 0.899 |
| `m3-ip-07` | 70.0% | 0.894 |
| `m3-ip-10` | 73.0% | 0.898 |

The two methods behaved differently.

**For img2img**, increasing strength generally improved Egyptian Mau recall. The highest value, 0.9, produced the best average recall of 80.0%.

This suggests that substantial modifications of the original training photographs were useful for the classifier in our experiment.

**For IP-Adapter**, the best average recall was obtained with the lowest tested scale, 0.3.

Increasing the influence of the reference photograph did not improve classification performance.

Based on the validation results, we selected:

- **`m3-img2img-09`** — the best img2img configuration.
- **`m3-ip-03`** — the best IP-Adapter configuration.

These two configurations were then evaluated on the independent test dataset.

### 6. Did the selected methods improve recognition?

The table below compares the final test results with those obtained in Laboratories 1 and 2.

All values are averages across five training runs.

| Method | Egyptian Mau recall | Macro-F1 |
|---|---:|---:|
| Original imbalanced dataset | 51.3% | 0.855 |
| Oversampling | 69.3% | 0.878 |
| Data augmentation | 74.0% | 0.882 |
| Laboratory 2 — text-to-image | **74.7%** | **0.885** |
| Laboratory 3 — img2img (strength 0.9) | 74.0% | 0.885 |
| Laboratory 3 — IP-Adapter (scale 0.3) | 72.7% | 0.882 |

Both methods improved Egyptian Mau recognition compared with the original imbalanced dataset.

The best img2img configuration achieved 74.0% recall, while IP-Adapter achieved 72.7%.

However, neither method improved upon the 74.7% recall obtained in Laboratory 2.

The img2img result was comparable to conventional data augmentation, while IP-Adapter performed slightly worse in terms of Egyptian Mau recall.

This means that providing real reference photographs to the generator did not produce a clear advantage over text-to-image generation in our experiment.

### 7. What do the results tell us about image similarity?

The main purpose of this laboratory was to investigate how strongly generated images should resemble their source photographs.

Our img2img results showed that higher strength values produced better validation recall within the tested range.

At strength 0.9, the generator makes substantial changes to the original image. The classifier achieved better validation results than with lower strength values, which suggests that greater variation may be helpful.

For IP-Adapter, the lowest tested scale produced the best recall. This suggests that strongly guiding the generator using the original photograph was not necessary to obtain useful synthetic training data.

However, numerical results alone cannot tell us whether individual generated images preserve the correct characteristics of Egyptian Mau.

A useful synthetic photograph should introduce variation while still representing the intended breed accurately.

A nearly identical copy of a training photograph may contribute little new information. Conversely, an image that looks realistic but represents the wrong breed may introduce misleading information.

The generated contact sheets can be used to examine these differences, compare images with their source photographs, and identify possible generation errors.

### 8. What did we learn from the experiment?

The experiment showed that generating images from real training photographs can improve recognition of an underrepresented breed compared with using the original imbalanced dataset alone.

For img2img, the strongest tested modification produced the best validation results.

For IP-Adapter, the weakest tested influence of the reference photograph performed best in terms of recall.

These observations suggest that greater independence from the source photographs can be beneficial, although they do not prove that more variation will always produce better results.

Despite using real photographs as additional guidance, neither method achieved a clear improvement over the best text-to-image configuration from Laboratory 2.

**Main conclusion:** Generating synthetic images from real training photographs can provide useful additional training examples. However, the similarity between synthetic images and their sources must be considered carefully. In our experiment, stronger img2img modifications were more effective than near-copy transformations, while weaker IP-Adapter guidance produced the best results for that method. Neither approach demonstrated a meaningful practical advantage over the simpler methods tested previously.

Detailed settings, validation results, test results, contact sheets, and plots are available in **[EXPERIMENTS.md](EXPERIMENTS.md)**.

## Laboratory 4 — Can changing the background improve cat breed recognition?

### 1. Why did we conduct this experiment?

In Laboratories 2 and 3, we generated new photographs of Egyptian Mau cats using Stable Diffusion.

Although the generated images improved recognition compared with the original imbalanced dataset, they introduced a potential problem: **the generator could change the appearance of the cat itself**.

For example, a generated cat might have an incorrect coat pattern, unnatural anatomy, or features characteristic of another breed.

In Laboratory 4, we investigated a different approach.

Instead of generating new cats, we wanted to **keep the original cat and change only its surroundings**.

Our main research question was:

**Can changing the background or framing of real cat photographs improve classification performance as much as generating entirely new cats?**

### 2. How can we change a photograph without changing the cat?

We used two image-editing techniques available in Stable Diffusion: **inpainting** and **outpainting**.

#### Inpainting — replacing the background

Inpainting allows a selected area of a photograph to be modified while preserving the remaining pixels.

In our experiment, we wanted to preserve the original Egyptian Mau cat and replace only its background.

To achieve this, we used a **segmentation mask**.

A segmentation mask identifies which parts of an image belong to the cat and which parts belong to the background.

The model can then generate a new background without intentionally changing the pixels of the cat.

For example, a cat originally photographed outdoors can appear in a living room or garden while retaining its original appearance.

This approach allows us to introduce new training conditions without generating a potentially incorrect representation of the breed.

The masks came from the annotations included in the Oxford-IIIT Pet dataset.

One training photograph, `Egyptian_Mau_165`, had an incorrect annotation that did not identify the cat. The generator therefore skipped this photograph during inpainting.

#### Outpainting — extending the photograph

Outpainting works differently.

Instead of replacing an existing background, it **extends the image beyond its original boundaries**.

The original photograph is reduced in size and placed in the center of a larger canvas. Stable Diffusion then generates the missing surroundings.

The result is a photograph with a wider field of view.

For example, a close-up photograph of a cat can become a wider scene showing more of the room or garden around it.

The main parameter is **outpaint scale**, which determines how much the original photograph is reduced relative to the final image.

A larger scale creates more space around the original photograph, requiring the model to generate a larger surrounding area. This increases the variety of backgrounds and framing while reducing the relative size of the original cat in the final image.

### 3. How did we prepare the experiment?

We used the same **15 real Egyptian Mau training photographs** as in previous laboratories. No validation or test photographs were used to generate training images.

We generated four pools of **110 synthetic images each**, changing how the surrounding scene was produced:

| Pool | Technique | Setting |
|---|---|---|
| `m4-inpaint-one` | Inpainting | One background description |
| `m4-inpaint-multi` | Inpainting | Multiple background descriptions |
| `m4-outpaint-125` | Outpainting | Scale 1.25 |
| `m4-outpaint-175` | Outpainting | Scale 1.75 |

For inpainting, the background was identified using segmentation masks from the dataset. One photograph (`Egyptian_Mau_165`) was excluded because its mask was incorrect; the remaining 14 training photographs were used as sources. For outpainting, the original training photos were extended with generated surroundings.

As before, we randomly selected **55 synthetic images** from each pool for an individual classifier run and combined them with the original 505 training photographs. This gave 560 training examples, with 70 examples assigned to Egyptian Mau (15 real and 55 synthetic).

We trained the same pretrained EfficientNet-B0 classifier for eight epochs with batch size 64. Each pool was evaluated using five random seeds (0–4), giving **20 classifier training runs** in total. We selected settings using validation results and evaluated the chosen configurations on the separate test set.

### 4. What results did we obtain?

The following table shows **mean validation scores across five seeds**:

| Pool | Egyptian Mau recall | Macro-F1 |
|---|---:|---:|
| `m4-inpaint-one` | 0.710 | 0.882 |
| **`m4-inpaint-multi`** | **0.720** | 0.881 |
| `m4-outpaint-125` | 0.670 | 0.883 |
| **`m4-outpaint-175`** | **0.690** | **0.892** |

Multiple backgrounds improved the inpainting recall slightly compared with a single background, while outpainting with scale 1.75 outperformed scale 1.25 on both metrics. Based on validation recall, we selected `m4-inpaint-multi` and `m4-outpaint-175` for testing.

The **independent test results**, again averaged across five seeds, were:

| Method | Egyptian Mau recall | Macro-F1 |
|---|---:|---:|
| Inpainting — multiple backgrounds | **0.733** | **0.877** |
| Outpainting — scale 1.75 | 0.607 | 0.866 |
| Classical augmentation (reference) | 0.740 | 0.882 |
| Text-to-image (reference) | 0.747 | 0.886 |

Inpainting produced results close to augmentation and text-to-image, although it did not outperform them. Outpainting was noticeably weaker, even though its validation result was more promising.

Validation comparison charts:

![Meeting 4 Egyptian Mau recall](evidence/m4_recall.png)

![Meeting 4 Macro-F1](evidence/m4_macro_f1.png)

### 5. What did we learn?

Changing backgrounds can add diversity to the training set, but **changing the surroundings alone did not establish a clear advantage** over generating new cat images or using conventional augmentation.

Inpainting was competitive, suggesting that preserving the original cat while varying its context can be useful. In contrast, outpainting performed poorly in this experiment. One possible explanation is that making the original cat smaller within the frame reduces the visibility of the breed-specific features; this is a hypothesis, not a result demonstrated directly by our measurements.

**Main conclusion:** Inpainting is a viable synthetic-data strategy for this task, but outpainting was not effective with the settings tested. The best results remain close to the standard augmentation baseline. Detailed records, generation examples, and per-seed results are available in **[EXPERIMENTS.md](EXPERIMENTS.md)**.

## Meeting 5 — Final Comparison

The final evaluation compares eight training strategies on the same held-out test set. Each strategy was evaluated across five random seeds using Egyptian Mau recall and macro-F1.

| Method | Mean Recall | Mean Macro-F1 |
|---|---:|---:|
| Real data only | 0.513 | 0.855 |
| Oversampling | 0.693 | 0.878 |
| Augmentation | 0.740 | 0.882 |
| Text-to-Image | **0.747** | **0.886** |
| Image-to-Image | 0.740 | 0.885 |
| IP-Adapter | 0.727 | 0.883 |
| Inpainting | 0.733 | 0.877 |
| Outpainting | 0.607 | 0.866 |

### Final Results

![Final test recall comparison](evidence/m5_recall.png)

![Final test macro-F1 comparison](evidence/m5_macro_f1.png)

### Conclusion

Text-to-Image achieved the highest mean Egyptian Mau recall (0.747), but its improvement over standard augmentation (0.740) was only 0.007.

Augmentation was also more stable across random seeds, with a recall standard deviation of 0.015 compared with 0.051 for Text-to-Image.

Synthetic images improved recognition compared with the original imbalanced dataset, but did not demonstrate a clear practical advantage over standard augmentation.

**Final recommendation:** Use conventional augmentation as the preferred approach for this task. Synthetic generation remains a promising option, but its additional computational cost is not justified by the small observed improvement.

Detailed experiments and analysis are available in [EXPERIMENTS.md](EXPERIMENTS.md).
