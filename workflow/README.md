# workflow

Not used in this project: the analysis has three steps (download, train,
report) that run in order as Pixi tasks (`pixi run reproduce`, see
`pixi.toml`). A Snakemake or Nextflow pipeline would add a tool without adding
anything for one sample.
