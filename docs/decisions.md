# Decision log

- **One sample, as example data.** The full project uses four 10x Visium CytAssist
  samples (about 12 GB). The capstone reproduces the tutorial sample, human
  tonsil (H&E), so that a classmate can rerun it in about ten minutes. The
  other samples work with the same code by changing `data_dir` in
  `config/config.yaml`.
- **Image embeddings are an input, not computed here.** GROVER uses OmiCLIP
  embeddings of the H&E image. OmiCLIP weights are only available from its
  authors, so the example dataset ships the 768-dimensional embeddings.
- **H&E image downsampled 10x.** The full-resolution image (938 MB) is only
  used for the cluster figure. A 1/10 copy (5.6 MB) with its scale factor in
  `he_lowres.json` gives the same figure. The original notebook used a scale
  of 0.0511 on the full-resolution image, which does not line the spots up
  with the tissue; the explicit scale fixes that.
- **CPU by default, 300 epochs.** GitHub runners and most laptops have no GPU.
  300 epochs is the tutorial value; 100 epochs was tried to save time but the
  RNA → protein cosine similarity dropped from 0.37 to 0.20, so training had
  not converged. On 4 CPU threads 300 epochs take about 7 minutes, on 8 about
  5, on 24 about 3.5. The thread count changes the floating-point summation
  order, so results differ slightly (mean cosine 0.371 on 4 threads, 0.373 on 24).
- **CPU-only PyTorch from conda-forge** (`pytorch-cpu`), and `matplotlib-base`
  instead of `matplotlib`: the environment download drops from about 815 MB to
  about 640 MB, which matters for a ten-minute reproduction.
- **Platforms: linux-64 and osx-arm64.** Both are solved in `pixi.lock`; the
  analysis was run on linux-64 (here and on GitHub Actions). Windows users
  should use WSL2.
