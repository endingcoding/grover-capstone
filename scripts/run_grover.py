"""Train GROVER on one sample and save its embeddings, clusters and metrics.

The steps are those of the original GROVER tutorial (tutorial.ipynb in
https://github.com/Xubin-s-Lab/GROVER): align RNA, protein and image
embeddings by spot barcode, preprocess each modality, build spatial and
feature graphs, train, then cluster the fused embedding and measure how well
the RNA -> protein translation matches the measured protein.

Usage (from the project folder):
    pixi run python scripts/run_grover.py [config/config.yaml]

Writes to `results_dir` (see config/config.yaml):
    embeddings.npz   fused GROVER embedding, per-modality embeddings, RNA -> protein translation
    clusters.csv     KMeans cluster of every spot, with its coordinates
    metrics.json     RNA -> protein translation metrics and run information
"""

import json
import sys
import time
from pathlib import Path

import anndata
import numpy as np
import pandas as pd
import scanpy as sc
import torch
import yaml
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # project folder, for `import grover`
from grover.GROVER import Train_GROVER
from grover.preprocess import clr_normalize_each_cell, construct_neighbor_graph, fix_seed, pca


def load_sample(data_dir):
    """RNA, protein and image-embedding AnnData objects on the same spots."""
    rna = sc.read_h5ad(data_dir / "rna.h5ad")
    protein = sc.read_h5ad(data_dir / "protein.h5ad")
    rna.var_names_make_unique()
    protein.var_names_make_unique()

    locs = pd.read_csv(data_dir / "locs.csv", index_col=0)
    barcodes = rna.obs_names.intersection(locs.index)
    rna, protein, locs = rna[barcodes].copy(), protein[barcodes].copy(), locs.loc[barcodes]

    spatial = locs[["2", "3"]].values  # array row and column of each spot
    rna.obsm["spatial"] = spatial
    protein.obsm["spatial"] = spatial

    # The embeddings are in the row order of locs.csv; reorder them to the barcodes kept.
    all_locs = pd.read_csv(data_dir / "locs.csv", index_col=0)
    img_emb = np.load(data_dir / "image_embeddings.npy")
    img_emb = img_emb[all_locs.index.get_indexer(barcodes)]
    image = anndata.AnnData(X=None, obs=rna.obs.copy())
    image.obsm["feat"] = img_emb.copy()
    image.obsm["spatial"] = spatial.copy()
    return rna, protein, image, locs


def preprocess(rna, protein, n_top_genes):
    """RNA: HVGs, normalise, log, PCA. Protein: CLR, PCA. Both to n_protein dimensions."""
    n_protein = protein.n_vars
    sc.pp.highly_variable_genes(rna, flavor="seurat_v3", n_top_genes=n_top_genes)
    sc.pp.normalize_total(rna, target_sum=1e4)
    sc.pp.log1p(rna)
    rna.obsm["feat"] = pca(rna[:, rna.var["highly_variable"]], n_comps=n_protein)

    protein = clr_normalize_each_cell(protein)
    protein.obsm["feat"] = pca(protein, n_comps=n_protein)
    return rna, protein


def translation_metrics(predicted, measured):
    """How close the RNA -> protein translation is to the measured protein (PCA space)."""
    per_spot_cosine = np.diag(cosine_similarity(predicted, measured))
    per_feature_r = [np.corrcoef(predicted[:, j], measured[:, j])[0, 1] for j in range(measured.shape[1])]
    return {
        "cosine_mean": float(per_spot_cosine.mean()),
        "cosine_median": float(np.median(per_spot_cosine)),
        "mae": float(np.mean(np.abs(predicted - measured))),
        "rmse": float(np.sqrt(np.mean((predicted - measured) ** 2))),
        "pearson_r_median": float(np.nanmedian(per_feature_r)),
    }


def main(config_path="config/config.yaml"):
    config = yaml.safe_load(Path(config_path).read_text())
    data_dir, out = Path(config["data_dir"]), Path(config["results_dir"])
    out.mkdir(parents=True, exist_ok=True)

    if config.get("threads"):
        torch.set_num_threads(config["threads"])
    fix_seed(config["seed"])
    device = torch.device(config["device"])

    rna, protein, image, locs = load_sample(data_dir)
    n_genes_measured = rna.n_vars
    rna, protein = preprocess(rna, protein, config["n_top_genes"])
    data = construct_neighbor_graph(rna, protein, image, n_neighbors=config["n_spatial_neighbors"])

    start = time.time()
    model = Train_GROVER(data, device=device, random_seed=config["seed"], epochs=config["epochs"],
                         learning_rate=config["learning_rate"], dim_output=config["dim_output"])
    output = model.train()
    train_seconds = time.time() - start

    np.savez_compressed(
        out / "embeddings.npz",
        barcodes=np.asarray(rna.obs_names),
        GROVER=output["GROVER"],
        rna=output["emb_latent_omics1"],
        protein=output["emb_latent_omics2"],
        image=output["emb_latent_omics3"],
        rna_to_protein=output["emb_translate_RNA2ADT"],
        protein_measured=protein.obsm["feat"],
    )

    clusters = KMeans(config["n_clusters"], random_state=100).fit_predict(output["GROVER"])
    table = locs.rename(columns={"2": "array_row", "3": "array_col", "4": "pixel_row", "5": "pixel_col"})
    table = table[["array_row", "array_col", "pixel_row", "pixel_col"]].assign(cluster=clusters)
    table.index.name = "barcode"
    table.to_csv(out / "clusters.csv")

    metrics = translation_metrics(output["emb_translate_RNA2ADT"], protein.obsm["feat"])
    metrics.update({
        "n_spots": int(rna.n_obs),
        "n_genes": int(n_genes_measured),
        "n_proteins": int(protein.n_vars),
        "image_embedding_dim": int(image.obsm["feat"].shape[1]),
        "epochs": config["epochs"],
        "device": config["device"],
        "threads": torch.get_num_threads(),
        "train_seconds": round(train_seconds, 1),
    })
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main(*sys.argv[1:2])
