# metadata

Small text files that describe the data. They are committed to Git.

- `sources.tsv`: where the example dataset is downloaded from, its size, SHA-256
  checksum, license and original source.
- `checksums.sha256`: checksums of the unpacked raw files, checked by
  `pixi run download` (or `shasum -a 256 -c metadata/checksums.sha256`).
- `samples.tsv`: the sample in this project.

## Data dictionary

`sources.tsv`

| Column | Meaning |
|--------|---------|
| `file` | Name of the downloaded archive |
| `url` | Download address (GitHub release `data-v1` of this repository) |
| `sha256` | SHA-256 checksum of the archive |
| `bytes` | Size of the archive |
| `license` | License of the data |
| `derived_from` | Original dataset the files were made from |

Files in `data/raw/human_tonsil/` (made by `scripts/prepare_example_data.py`)

| File | Content |
|------|---------|
| `rna.h5ad` | AnnData, 4,194 spots × 18,085 genes, raw UMI counts (gene expression) |
| `protein.h5ad` | AnnData, 4,194 spots × 35 antibodies, raw counts (protein expression) |
| `locs.csv` | One row per spot (barcode as index). Columns as in 10x `tissue_positions.csv`: `1` in tissue (1), `2` array row, `3` array column, `4` pixel row and `5` pixel column in the full-resolution H&E image |
| `image_embeddings.npy` | 4,194 × 768 float32, OmiCLIP embedding of the H&E image around each spot, rows in the order of `locs.csv` |
| `he_lowres.png` | H&E image downsampled from the full-resolution image (19,566 × 15,983 pixels) |
| `he_lowres.json` | `scale`: multiply full-resolution pixel coordinates (`4`, `5`) by it to get positions in `he_lowres.png` |

`samples.tsv`

| Column | Meaning |
|--------|---------|
| `sample` | Folder name under `data/raw/` |
| `tissue` | Tissue and preservation |
| `technology` | Assay |
| `stain` | Histology stain |
| `n_spots` | Spots kept (in tissue, present in all modalities) |
| `source_url` | 10x Genomics dataset page |
