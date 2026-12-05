
import json
from pathlib import Path

import matplotlib.pyplot as plt


PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "evidence"
OUTPUT_DIR.mkdir(exist_ok=True)

RUNS = {
    "Real": "m1-real",
    "Oversampling": "m1-oversample",
    "Augmentation": "m1-augment",
    "Strong augmentation": "m1-augment-strong",
}

M2_RUNS = {
    "Base": "m2-base",
    "Guidance 2": "m2-guidance2",
    "Guidance 15": "m2-guidance15",
    "Steps 10": "m2-steps10",
}


def load_results():
    results = {}

    for label, run_name in RUNS.items():
        path = PROJECT_DIR / "runs" / run_name / "results.json"

        with open(path, encoding="utf-8") as file:
            data = json.load(file)

        results[label] = sorted(
            data["seeds"],
            key=lambda item: item["seed"]
        )

    return results


def create_plot(results, metric, title, filename):
    plt.figure(figsize=(10, 6))

    for label, records in results.items():
        seeds = [record["seed"] for record in records]
        values = [record[metric] for record in records]

        plt.plot(seeds, values, marker="o", label=label)

    plt.title(title)
    plt.xlabel("Random seed")
    plt.ylabel("Score")
    plt.xticks([0, 1, 2, 3, 4])
    plt.ylim(0, 1)
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()

    output_path = OUTPUT_DIR / filename
    plt.savefig(output_path, dpi=150)
    plt.close()

    print("Saved:", output_path)


results = load_results()

create_plot(
    results,
    "egyptian_mau_recall",
    "Egyptian Mau Recall - Validation",
    "m1_recall.png"
)

create_plot(
    results,
    "macro_f1",
    "Macro-F1 - Validation",
    "m1_macro_f1.png"
)

print("Both plots generated successfully.")

# Meeting 2 — synthetic image generation

original_runs = RUNS.copy()

RUNS.clear()
RUNS.update(M2_RUNS)

m2_results = load_results()

create_plot(
    m2_results,
    "egyptian_mau_recall",
    "Meeting 2 - Egyptian Mau Recall (Validation)",
    "m2_recall.png"
)

create_plot(
    m2_results,
    "macro_f1",
    "Meeting 2 - Macro-F1 (Validation)",
    "m2_macro_f1.png"
)

RUNS.clear()
RUNS.update(original_runs)

# Meeting 3 — generation from training photos

M3_SWEEPS = {
    "img2img": {
        0.3: "m3-img2img-03",
        0.5: "m3-img2img-05",
        0.7: "m3-img2img-07",
        0.9: "m3-img2img-09",
    },
    "ip-adapter": {
        0.3: "m3-ip-03",
        0.5: "m3-ip-05",
        0.7: "m3-ip-07",
        1.0: "m3-ip-10",
    },
}


def mean_metric(run_name, metric):
    path = PROJECT_DIR / "runs" / run_name / "results.json"

    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    values = [seed[metric] for seed in data["seeds"]]
    return sum(values) / len(values)


def plot_m3_sweep(mode, settings):
    parameters = sorted(settings)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    metrics = [
        ("egyptian_mau_recall", "Egyptian Mau Recall"),
        ("macro_f1", "Macro-F1"),
    ]

    for ax, (metric, title) in zip(axes, metrics):
        values = [
            mean_metric(settings[value], metric)
            for value in parameters
        ]

        ax.plot(parameters, values, marker="o",
                linewidth=2, label=f"Meeting 3: {mode}")

        # Reference results from previous laboratories
        for label, run_name in [
            ("M1: Real", "m1-real"),
            ("M1: Augmentation", "m1-augment"),
            ("M2: Base", "m2-base"),
        ]:
            reference = mean_metric(run_name, metric)
            ax.axhline(reference, linestyle="--", label=label)

        ax.set_title(title + " (Validation)")
        ax.set_xlabel("Strength" if mode == "img2img"
                      else "IP-Adapter scale")
        ax.set_ylabel("Mean score (5 seeds)")
        ax.set_xticks(parameters)
        ax.set_ylim(0, 1)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)

    fig.suptitle(f"Meeting 3 — {mode}")
    fig.tight_layout()

    filename = f"m3_{mode.replace('-', '_')}.png"
    output = OUTPUT_DIR / filename

    fig.savefig(output, dpi=150)
    plt.close(fig)

    print("Saved:", output)


for mode, settings in M3_SWEEPS.items():
    plot_m3_sweep(mode, settings)

print("Meeting 3 plots generated successfully.")


# Meeting 4 — Editing Training Photos

M4_RUNS = {
    "Inpaint - one background": "m4-inpaint-one",
    "Inpaint - multiple backgrounds": "m4-inpaint-multi",
    "Outpaint - scale 1.25": "m4-outpaint-125",
    "Outpaint - scale 1.75": "m4-outpaint-175",
}

M4_REFERENCES = {
    "M1 - Real": "m1-real",
    "M1 - Augmentation": "m1-augment",
    "M2 - Text-to-image": "m2-base",
    "M3 - img2img": "m3-img2img-09",
    "M3 - IP-Adapter": "m3-ip-03",
}


def plot_m4(metric, title, filename):
    labels = list(M4_RUNS.keys())
    values = [
        mean_metric(run, metric)
        for run in M4_RUNS.values()
    ]

    plt.figure(figsize=(12, 6))
    plt.bar(labels, values, label="Meeting 4")

    for label, run in M4_REFERENCES.items():
        plt.axhline(
            mean_metric(run, metric),
            linestyle="--",
            label=label
        )

    plt.title(title)
    plt.ylabel("Mean validation score (5 seeds)")
    plt.ylim(0, 1)
    plt.xticks(rotation=15, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.legend(fontsize=8)
    plt.tight_layout()

    output = OUTPUT_DIR / filename
    plt.savefig(output, dpi=150)
    plt.close()

    print("Saved:", output)


plot_m4(
    "egyptian_mau_recall",
    "Meeting 4 - Egyptian Mau Recall (Validation)",
    "m4_recall.png"
)

plot_m4(
    "macro_f1",
    "Meeting 4 - Macro-F1 (Validation)",
    "m4_macro_f1.png"
)

print("Meeting 4 plots generated successfully.")

# Meeting 5 — Final test comparison

import numpy as np

M5_RUNS = {
    "Real": "m1-real",
    "Oversampling": "m1-oversample",
    "Augmentation": "m1-augment",
    "Text-to-Image": "m2-base",
    "Img2Img": "m3-img2img-09",
    "IP-Adapter": "m3-ip-03",
    "Inpainting": "m4-inpaint-multi",
    "Outpainting": "m4-outpaint-175",
}


def plot_m5(metric, title, filename):
    labels = list(M5_RUNS.keys())
    means = []
    deviations = []

    for run_name in M5_RUNS.values():
        path = PROJECT_DIR / "runs" / run_name / "test-results.json"

        with open(path, encoding="utf-8") as file:
            data = json.load(file)

        values = np.array([seed[metric] for seed in data["seeds"]])

        means.append(values.mean())
        deviations.append(values.std(ddof=1))

    plt.figure(figsize=(12, 6))

    plt.bar(
        labels,
        means,
        yerr=deviations,
        capsize=5
    )

    plt.title(title)
    plt.ylabel("Test score: mean +/- standard deviation (5 seeds)")
    plt.ylim(0, 1)
    plt.xticks(rotation=20, ha="right")
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    output = OUTPUT_DIR / filename
    plt.savefig(output, dpi=150)
    plt.close()

    print("Saved:", output)


plot_m5(
    "egyptian_mau_recall",
    "Meeting 5 - Egyptian Mau Recall (Test)",
    "m5_recall.png"
)

plot_m5(
    "macro_f1",
    "Meeting 5 - Macro-F1 (Test)",
    "m5_macro_f1.png"
)

print("Meeting 5 plots generated successfully.")