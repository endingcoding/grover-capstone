# GROVER capstone: spatial multi-omics fusion, reproducible

[![Reproduce](https://github.com/endingcoding/grover-capstone/actions/workflows/reproduce.yml/badge.svg)](https://github.com/endingcoding/grover-capstone/actions/workflows/reproduce.yml)

GROVER fuses spatial transcriptomics, spatial proteomics and the H&E image of
the same tissue section into one embedding per spot, with graph encoders built
on Kolmogorov–Arnold layers, cross-modal contrastive learning and a mixture of
experts. This repository makes the GROVER tutorial reproducible with one
command on a public human tonsil sample (10x Visium CytAssist, RNA + 35
proteins + H&E). Question: **does the fused embedding separate the tissue into
coherent regions, and how well does RNA alone predict the measured proteins?**

![GROVER framework](docs/grover-framework.jpg)

Author: Yongjun Xiao (ORCID [0009-0004-5117-5377](https://orcid.org/0009-0004-5117-5377)),
capstone project of CBIO7501 Reproducible and Open Science.

## Course projects

This repository serves two MBZUAI courses:

- **CBIO7501 Reproducible and Open Science** (capstone): the one-command
  reproduction below. The version handed in is the `v1.0.0` release.
- **Deep Learning for Biomedical and Personalized Medicine** (final project):
  starting from MISO (Coleman et al., *Nature Methods* 2025), which encodes
  each spot independently and weights all modalities equally, GROVER adds
  spatial and feature graph encoders, cross-modal contrastive alignment and a
  per-spot mixture of experts. The final report is in `paper/`.

## Reproduce the results (about 10 minutes)

Requirements: [Pixi](https://pixi.prefix.dev/latest/) and an internet
connection, on Linux (x86-64) or macOS (Apple silicon). On Windows use WSL2.
No GPU is needed.

```bash
git clone https://github.com/endingcoding/grover-capstone.git
cd grover-capstone
pixi run reproduce
```

`pixi run reproduce` runs three steps, each also available on its own:

| Step | Command | What it does | Time |
|------|---------|--------------|------|
| 1 | `pixi run download` | Installs the locked environment on first use (about 640 MB), downloads the example dataset (78 MB) and checks its SHA-256 checksums | 1–3 min |
| 2 | `pixi run train` | Trains GROVER for 300 epochs on the CPU and saves embeddings, clusters and metrics | 3.5 min on 24 threads, 5 on 8, 7.5 on 4 fast cores; 20 min on a GitHub runner |
| 3 | `pixi run report` | Renders `reports/grover-report.html` | under 1 min |

Other entry points: `pixi run tutorial` runs the original tutorial step by step
(`notebooks/tutorial.ipynb`, executed copy in `results/tutorial.ipynb`);
`pixi run paper` renders the course project report
(`paper/report.pdf`, after `pixi run reproduce`); `pixi task list` shows all tasks. Settings (seed, epochs, device, threads,
number of clusters) are in `config/config.yaml`; set `device: cuda` to train on
a GPU with a CUDA build of PyTorch. A GitHub Action reruns `pixi run reproduce`
on a fresh machine on every push.

A container image of the environment can be built from `containers/Dockerfile`
(see the comments in that file).

## Hardware

Any recent laptop. Measured on 2026-11-29 on a Linux workstation (Intel Xeon
w7-2495X, 24 threads used): 3.1 GB of disk for the environment, 92 MB for the
unpacked data, 5 MB for the results; the whole `pixi run reproduce` took 3.9
minutes and at most 3.5 GB of memory. On a GitHub Actions runner (4 slower
virtual cores) the environment installs in 15 seconds and `pixi run reproduce`
takes 20 minutes, almost all of it training; a laptop with 8 or more cores
needs about 5 minutes.

## Outputs

| Path | Content |
|------|---------|
| `reports/grover-report.html` | The report: data, method, cluster map on the H&E image, RNA → protein translation, software versions |
| `results/human_tonsil/metrics.json` | Translation metrics, run settings and training time |
| `results/human_tonsil/clusters.csv` | Cluster of every spot, with array and pixel coordinates |
| `results/human_tonsil/embeddings.npz` | Fused GROVER embedding, per-modality embeddings, RNA → protein translation |

Expected values (CPU, seed 2025; they vary in the third decimal with the
number of threads and the operating system): mean cosine similarity between
translated and measured protein features 0.37 (median 0.38), mean absolute
error 0.185, root mean squared error 0.278; about 58% of each spot's three
nearest neighbours fall in its own cluster (12% expected at random).

## Data

The example dataset is one of the project's four samples: human tonsil, FFPE, 10x
Genomics Visium CytAssist gene and protein expression, [dataset page](https://www.10xgenomics.com/datasets/gene-protein-expression-library-of-human-tonsil-cytassist-ffpe-2-standard)
(CC BY 4.0). It contains 4,194 spots × 18,085 genes, 35 proteins, spot
positions, a 768-dimensional OmiCLIP embedding of the H&E image per spot, and
the H&E image downsampled 10 times. It is downloaded from the
[`data-v1` release](https://github.com/endingcoding/grover-capstone/releases/tag/data-v1)
of this repository; `metadata/` lists the source, checksums and a data
dictionary, and `scripts/prepare_example_data.py` shows how the archive was
made from the full sample. The data is not stored in Git.

The image embeddings were computed with OmiCLIP, whose pretrained weights are
available only from its authors, so this project starts from the embeddings.

## Data availability

The original data is public from 10x Genomics (link above). The example dataset
used here (`grover_human_tonsil_example_v1.tar.gz`, SHA-256
`a42a82be…e0f384d`, in `metadata/sources.tsv`) is attached to the `data-v1`
release of this repository under CC BY 4.0. `pixi run download` fetches it and
checks every file against `metadata/checksums.sha256`. All results are
regenerated from it by the code in this repository.

## Repository contents

See `docs/structure.md` (each folder also has its own README). Changes made to
the original GROVER code so that it runs from a clean environment are listed in
`docs/code-changes.md`; analysis choices are in `docs/decisions.md`.

## Cite

See `CITATION.cff` (GitHub: "Cite this repository").

## License

Code: MIT (`LICENSE`). `grover/feedforward.py` is adapted from zetascale (MIT).
Report text and figures: CC BY 4.0. Data: CC BY 4.0 (10x Genomics).

## Contact

Questions and problems: open an issue on GitHub. Contributions: see
`CONTRIBUTING.md`. Everyone taking part follows `CODE_OF_CONDUCT.md`.
