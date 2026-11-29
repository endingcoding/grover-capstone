# Changes to the GROVER code

The model code in `grover/` comes from the GROVER repository,
<https://github.com/Xubin-s-Lab/GROVER> (commit `4bf117c`), including the
author's later, uncommitted additions for the RNA → protein translation
(the `emb_RNA_translate2_ADT` output and its loss). Only the changes below were
made, so that the code runs from a clean environment. None of them changes the
model, the losses or the training.

| File | Change | Why |
|------|--------|-----|
| all `grover/*.py` | Windows line endings (CRLF) converted to Unix (LF); imports made package-relative (`from .model import ...`) | The code is imported as the package `grover` from scripts, the notebook and the report |
| `grover/GROVER.py` | Removed the debug line that printed `results['emb_ADT_translate2_RNA']` in the first epoch | The model returns no ADT → RNA translation, so the line raised `KeyError` and training stopped |
| `grover/model.py`, `grover/feedforward.py` | `from zeta.nn import FeedForward` replaced by a copy of that class (zetascale 2.8.8, MIT) | zetascale installs many unrelated packages and no longer imports cleanly; the copy has the same layers, parameter names and initialisation (checked: identical weights and outputs for the same seed) |
| `grover/model.py` | `F.softmax(...)` in `AttentionLayer` given `dim=1` explicitly | PyTorch warned on every epoch; for this 2-D input it already used `dim=1`, so results are unchanged |
| `grover/preprocess.py` | `scipy.sparse.csr`/`csc` imports → `scipy.sparse`; `torch.sparse.FloatTensor(...)` → `torch.sparse_coo_tensor(...)` | Deprecated APIs, removed or warned about in current SciPy and PyTorch |

`grover/fasterkan.py` is unchanged apart from line endings. It implements the
FasterKAN layer (<https://github.com/AthanasiosDelis/faster-kan>).

The paper's README listed `torch-geometric`, `torch-scatter` and `torch-sparse`;
the code does not import them, so they are not in `pixi.toml`. It also needs
`scanpy` and `scikit-misc` (for `flavor="seurat_v3"`), which were missing from
`requirements.txt`.
