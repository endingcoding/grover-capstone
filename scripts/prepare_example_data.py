"""Build the example dataset that `scripts/download_data.py` downloads.

This script documents how the archive on the GitHub release was made. It is
run once by the author, not by `pixi run reproduce`, because it needs the full
dataset used in the GROVER paper (about 1.5 GB for this sample).

Input (folder of the full Human Tonsil sample, as used in the paper):
    rna.h5ad              gene expression (10x Visium CytAssist, FFPE)
    protein.h5ad          35-antibody protein panel, same spots
    locs.csv              spot positions: array row/col ('2','3'), full-resolution pixel row/col ('4','5')
    image_embeddings.npy  one 768-d OmiCLIP embedding of the H&E image per spot
    he-raw.tif            full-resolution H&E image (19566 x 15983 pixels)

Output (the example dataset, about 100 MB compressed):
    rna.h5ad, protein.h5ad   the same matrices, written with gzip compression
    locs.csv, image_embeddings.npy   copied unchanged
    he_lowres.png         the H&E image downsampled by `scale`
    he_lowres.json        {"scale": ...}: multiply full-resolution pixel coordinates by it

Usage (from the project folder):
    pixi run python scripts/prepare_example_data.py FULL_SAMPLE_FOLDER OUTPUT_FOLDER
"""

import json
import shutil
import sys
from pathlib import Path

import anndata as ad
from PIL import Image

SCALE = 0.1  # downsampling factor of the H&E image

def main(src, dst):
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)

    for name in ["rna.h5ad", "protein.h5ad"]:
        adata = ad.read_h5ad(src / name)
        adata.write_h5ad(dst / name, compression="gzip")

    for name in ["locs.csv", "image_embeddings.npy"]:
        shutil.copyfile(src / name, dst / name)

    Image.MAX_IMAGE_PIXELS = None  # the full-resolution image is larger than PIL's default limit
    with Image.open(src / "he-raw.tif") as im:
        size = (round(im.width * SCALE), round(im.height * SCALE))
        im.convert("RGB").resize(size, Image.LANCZOS).save(dst / "he_lowres.png", optimize=True)
    (dst / "he_lowres.json").write_text(json.dumps({"scale": SCALE}, indent=2) + "\n")

if __name__ == "__main__":
    main(*sys.argv[1:3])
