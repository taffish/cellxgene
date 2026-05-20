taf-cellxgene 1.3.0-r1

TAFFISH wrapper for CELLxGENE, a browser-based viewer for interactive
exploration and annotation of single-cell AnnData h5ad datasets.

Service mode:
  TAFFISH_CONTAINER_BACKEND=docker \
  TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\"" \
  taf-cellxgene --dataset /work/sample.h5ad

Then open:
  http://127.0.0.1:5005/

Usage:
  taf-cellxgene [TAF-APP-OPTION]
  taf-cellxgene --dataset DATA.h5ad [SERVICE-OPTIONS] [-- LAUNCH-OPTIONS...]
  taf-cellxgene cellxgene [UPSTREAM-ARGS...]
  taf-cellxgene cellxgene-service [SERVICE-OPTIONS]
  taf-cellxgene -- [SERVICE-OPTIONS]

TAF app options:
  -h, --help       Show this help text
  -v, --version    Show package and command version
  --compile        Print generated shell code instead of running it
  --               Stop parsing TAFFISH wrapper options

Recommended forms:
  taf-cellxgene --dataset /work/sample.h5ad
  taf-cellxgene --dataset /work/sample.h5ad -- --disable-diffexp --backed
  taf-cellxgene cellxgene --version

Docker and Podman port mapping:
  TAFFISH_CONTAINER_BACKEND=docker \
  TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\"" \
  taf-cellxgene --dataset /work/sample.h5ad

  TAFFISH_CONTAINER_BACKEND=podman \
  TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\"" \
  taf-cellxgene --dataset /work/sample.h5ad

Alternate host port:
  TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5010:5005 -v \"$PWD:/work\"" \
  taf-cellxgene --dataset /work/sample.h5ad --host-port 5010

Remote server over SSH:
  On the server, run CELLxGENE with a localhost port mapping.
  From your laptop, tunnel the port:
    ssh -L 5005:127.0.0.1:5005 user@server
  Then open the same 127.0.0.1 URL in your local browser.

Service helper options:
  --dataset FILE       AnnData h5ad dataset to open
  --port PORT          container listen port, default 5005
  --host-port PORT     host port shown in the printed URL
  --host HOST          container bind address, default 0.0.0.0
  --log-file FILE      internal CELLxGENE launch log
  --startup-timeout N  seconds to wait for the web service, default 600

Preparing data:
  cellxgene prepare can compute UMAP or t-SNE layouts for h5ad, loom, or 10x
  inputs:
    taf-cellxgene cellxgene prepare --embedding umap --sparse --skip-qc \
      -o /work/sample.prepared.h5ad /work/sample.h5ad

  For spatial h5ad files, prepare does not rename obsm["spatial"] into a
  CELLxGENE layout. Copy spatial coordinates to obsm["X_spatial"] with AnnData
  before launching if you want to view the original spatial layout.

Notes:
  - This app packages upstream CELLxGENE 1.3.0 from PyPI.
  - The image includes manually pinned prepare dependencies, AnnData, Scanpy,
    UMAP, s3fs, and gcsfs.
  - Mount host data into the container and pass the container path to --dataset.
  - Input h5ad files need a valid two-dimensional layout in .obsm, commonly
    X_umap, X_tsne, or X_spatial. Datasets without layout data may fail during
    startup.
  - Black points in the browser usually mean no coloring field is selected yet.
    Choose an observation category, gene, or gene set to color the layout.
  - Use a persistent mounted directory for annotations or prepared outputs.
  - Large datasets can spend time loading before the browser URL becomes ready.
    The helper prints the URL only after the local service responds.
  - The example binds the host port to 127.0.0.1. On shared machines, keep this
    local binding unless you have explicit access control.
  - The helper does not add TLS or authentication.
  - Apptainer browser-service support is site-dependent because port and
    network behavior vary across clusters.

Container:
  image: ghcr.io/taffish/cellxgene:1.3.0-r1
  supported backends: apptainer, podman, docker
  supported native platforms: linux/amd64, linux/arm64

Upstream:
  project: CELLxGENE
  homepage: https://cellxgene.cziscience.com/
  source:   https://github.com/chanzuckerberg/cellxgene
  release:  https://github.com/chanzuckerberg/cellxgene/releases/tag/v1.3.0
  package:  pypi://cellxgene==1.3.0 plus pinned prepare dependencies
  license: MIT
  citation: Megill et al. 2021
  doi: 10.1101/2021.04.05.438318
