"""FeedForward block used by the GROVER mixture of experts.

Copied from zetascale 2.8.8 (zeta/nn/modules/feedforward.py, MIT License,
https://github.com/kyegomez/zeta), keeping only the default path that GROVER
uses: FeedForward(dim, dim_out, mult=4) = Linear -> GELU -> Dropout(0) -> Linear.
The layers are built in the same order and nested the same way as in zetascale,
so parameter names and random initialisation are unchanged. Copying these few
lines avoids installing zetascale, which pulls in many unrelated packages.
"""

from typing import Optional

from torch import nn


class FeedForward(nn.Module):
    def __init__(
        self,
        dim: int,
        dim_out: Optional[int] = None,
        mult: int = 4,
        dropout: float = 0.0,
        no_bias: bool = False,
    ):
        super().__init__()
        inner_dim = int(dim * mult)
        dim_out = dim if dim_out is None else dim_out
        project_in = nn.Sequential(nn.Linear(dim, inner_dim, bias=not no_bias), nn.GELU())
        self.ff = nn.Sequential(
            project_in,
            nn.Dropout(dropout),
            nn.Linear(inner_dim, dim_out, bias=not no_bias),
        )

    def forward(self, x):
        return self.ff(x)
