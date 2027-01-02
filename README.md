# CELLxGENE

CELLxGENE displays single-cell AnnData embeddings in a browser for exploration and annotation.

CELLxGENE is developed by the [CELLxGENE project](https://cellxgene.cziscience.com/). [TAFFISH](https://taffish.com) maintains this package and its container images.

> If you find TAFFISH useful in your research, please [cite our paper](https://doi.org/10.1093/bioinformatics/btag825).

**TAFFISH Tool** · `cellxgene` · `1.3.0-r1`

📖 **Usage guide** — See how to install and use this version on [TAFFISH Hub](https://taffish.github.io/en/apps/cellxgene/1.3.0-r1/).\
📦 **Container images** — Available on [Docker Hub](https://hub.docker.com/r/taffish/cellxgene) and [GHCR](https://github.com/taffish/cellxgene/pkgs/container/cellxgene).

**[Installation](#installation) · [Quick Start](#quick-start) · [Usage](#usage) · [Web Interface](#web-interface) · [Inputs and Outputs](#inputs-and-outputs) · [Technical Details](#technical-details) · [Citation](#license-and-citation)**

## What's Included

**cellxgene 1.3.0** starts through `cellxgene-service`, which reports the browser URL after the service is ready. Select `cellxgene` directly after the launcher for the upstream CLI, including its `prepare` subcommand. The image uses **Python 3.11.15**. Supply your own data and make the service port reachable from your browser.

## Installation

New to TAFFISH? [Install TAFFISH](https://github.com/taffish/taffish-docs/blob/main/en/quick-start.en.md#install-taffish) and prepare a supported container backend first.

Container platforms: `linux/amd64`, `linux/arm64`.

```sh
taf update
taf install cellxgene 1.3.0-r1
```

## Quick Start

Run Docker from the directory containing `sample.h5ad`. The file needs a two-dimensional layout such as `obsm["X_umap"]`. Use a trusted host with port `5005` free.

```sh
(
  export TAFFISH_CONTAINER_BACKEND=docker
  export TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\""
  taf-cellxgene-v1.3.0-r1 --dataset /work/sample.h5ad
)
```

Wait for the helper to print [the local viewer URL](http://127.0.0.1:5005/), then open it to see the cell layout.

## Usage

Use `--dataset` to open a prepared H5AD file or `cellxgene prepare` to compute a layout.

Show TAFFISH app help:

```sh
taf-cellxgene --help
```

Show the TAFFISH package version:

```sh
taf-cellxgene --version
```

Start the browser service for a local `h5ad` file:

```sh
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\"" \
taf-cellxgene --dataset /work/sample.h5ad
```

Then open:

```text
http://127.0.0.1:5005/
```

The helper prints this URL at startup, plus an SSH tunnel example for remote
servers.

Use Podman with the corresponding run-args variable:

```sh
TAFFISH_CONTAINER_BACKEND=podman \
TAFFISH_PODMAN_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\"" \
taf-cellxgene --dataset /work/sample.h5ad
```

Use another host port if `5005` is already occupied:

```sh
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5010:5005 -v \"$PWD:/work\"" \
taf-cellxgene --dataset /work/sample.h5ad --host-port 5010
```

For a remote server:

```sh
ssh -L 5005:127.0.0.1:5005 user@server
```

Then open the same localhost URL in your local browser.

Pass upstream `cellxgene launch` options after `--`:

```sh
taf-cellxgene --dataset /work/sample.h5ad -- --disable-diffexp --backed
```

Because this is a command-mode TAFFISH tool, the first non-option argument is
treated as an in-container command. Use this form for the original upstream CLI:

```sh
taf-cellxgene cellxgene --help
taf-cellxgene cellxgene --version
taf-cellxgene cellxgene launch --host 0.0.0.0 --port 5005 /work/sample.h5ad
taf-cellxgene cellxgene prepare --help
```

The default `taf-cellxgene --dataset ...` service helper exists to print the
host-facing URL, hide routine server logs, and cleanly stop the long-running
session on Ctrl-C. It does not replace the upstream `cellxgene` command.

### Data And Annotations

Mount the directory containing input files into the container and pass the
container path to `--dataset`. Use a persistent mounted directory for annotations
or prepared outputs when you want changes to survive the one-shot TAFFISH
container.

Example with a dedicated annotation directory:

```sh
mkdir -p cellxgene-annotations

TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\"" \
taf-cellxgene --dataset /work/sample.h5ad -- \
  --annotations-dir /work/cellxgene-annotations
```

CELLxGENE is best used with prepared `h5ad` datasets that include useful
observations, variables, and at least one valid two-dimensional layout in
`.obsm`, such as `X_umap`, `X_tsne`, or `X_spatial`. Datasets without a valid
layout can fail during startup with `PrepareError: No valid layout data`.
The browser may initially show black points until you select an observation
category, gene, or gene set for coloring. Categories with only one value will
not produce a multi-color plot.

Use upstream `cellxgene prepare` when you want CELLxGENE to compute a new UMAP
or t-SNE layout from expression data:

```sh
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-v \"$PWD:/work\"" \
taf-cellxgene cellxgene prepare \
  --embedding umap \
  --sparse \
  --skip-qc \
  -o /work/sample.prepared.h5ad \
  /work/sample.h5ad
```

Then open the prepared file:

```sh
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-p 127.0.0.1:5005:5005 -v \"$PWD:/work\"" \
taf-cellxgene --dataset /work/sample.prepared.h5ad -- --max-category-items 500
```

For spatial transcriptomics files, `cellxgene prepare` does not rename
`obsm["spatial"]` into a CELLXGENE layout. If the input already has spatial
coordinates and you want to view those coordinates directly, create a converted
copy with `obsm["X_spatial"]`:

```python
import anndata as ad
import numpy as np
from scipy import sparse

adata = ad.read_h5ad("sample.h5ad")
adata.obsm["X_spatial"] = np.asarray(adata.obsm["spatial"][:, :2], dtype="float32")

if sparse.issparse(adata.X):
    adata.X = adata.X.tocsc().astype("float32")
else:
    adata.X = np.asarray(adata.X, dtype="float32")

adata.write_h5ad("sample.cellxgene.h5ad")
```

You can run that converter in the packaged container by mounting the directory
and calling Python through command mode:

```sh
TAFFISH_CONTAINER_BACKEND=docker \
TAFFISH_DOCKER_RUN_ARGS="-v \"$PWD:/work\"" \
taf-cellxgene python /work/convert-spatial.py
```

The two approaches solve different problems: `cellxgene prepare` computes a new
expression-based embedding such as UMAP, while the manual `X_spatial`
conversion preserves existing spatial coordinates as a browser layout.

Very large datasets may spend a while in the loading phase before the browser
URL becomes usable. The TAFFISH service helper waits until the local service
responds before printing the ready URL; if upstream exits during loading, the
helper prints the last CELLxGENE log lines instead of leaving an empty browser
response as the only clue.

Large datasets may need upstream `prepare` options, backed mode, or
site-specific memory limits.

### Security And Ports

The documented examples bind the host port to `127.0.0.1`, not all network
interfaces. This is the safest default for local work and SSH tunneling.

CELLxGENE is served over plain HTTP inside the container. The TAFFISH helper
does not add authentication or TLS. For shared access, HTTPS, authentication,
or external network exposure, put those controls outside the container with a
site-level reverse proxy or access policy.

### TAFFISH help

```sh
taf-cellxgene-v1.3.0-r1 --help
```

See [this release on TAFFISH Hub](https://taffish.github.io/en/apps/cellxgene/1.3.0-r1/) for the original help and, where available, structured guides, parameters and command previews.

## Web Interface

If all points are black, choose a cell category or gene to color them. Save annotations on a persistent mount and press Ctrl-C in the terminal to stop.

## Inputs and Outputs

The viewer reads an AnnData `.h5ad` file at the path visible inside the container. Store annotations and prepared datasets in a persistent mounted directory so they survive the session.

## Technical Details

Release: [v1.3.0-r1](https://github.com/taffish/cellxgene/tree/v1.3.0-r1) · [Package manifest](https://github.com/taffish/cellxgene/blob/027ec7b26aed30ffe54f995e9d40806a29e0414c/taffish.toml) · Image: `ghcr.io/taffish/cellxgene:1.3.0-r1`

<details>
<summary>Package overview</summary>

TAFFISH wrapper for [CELLxGENE](https://cellxgene.cziscience.com/), a
browser-based viewer for interactive exploration and annotation of single-cell
AnnData `h5ad` datasets.

This repository packages upstream `cellxgene` 1.3.0 from PyPI with manually
pinned `prepare` dependencies, so the image includes the web server,
AnnData/Scanpy stack, preprocessing helpers, S3 support, and GCS filesystem
support.

</details>

<details>
<summary>Installation notes and alternatives</summary>

Install from the public TAFFISH Hub index:

```sh
taf update
taf install cellxgene
```

Install the exact release:

```sh
taf install cellxgene 1.3.0-r1
```

To test a local source checkout instead:

```sh
taf install --from .
```

</details>

<details>
<summary>Package</summary>

```text
name: cellxgene
command: taf-cellxgene
version: 1.3.0-r1
kind: tool
image: ghcr.io/taffish/cellxgene:1.3.0-r1
upstream: CELLxGENE v1.3.0
native platforms: linux/amd64, linux/arm64
```

</details>

<details>
<summary>Container</summary>

The container image is built from `docker/Dockerfile`. It starts from
`python:3.11-slim-bookworm`, creates an isolated Python environment under
`/opt/cellxgene`, and installs:

```text
cellxgene == 1.3.0
anndata == 0.10.9
louvain
pandas == 2.3.3
python-igraph
scanpy == 1.9.8
setuptools == 80.9.0
umap-learn == 0.5.7
gcsfs
curl
```

The image exposes:

```text
cellxgene          upstream CELLxGENE CLI
cellxgene-service  TAFFISH-friendly service helper
python             Python runtime with AnnData, Scanpy, S3, and GCS support
```

The upstream `prepare` workflow is included because upstream documents it as
the optional path for preparing datasets before interactive exploration. The
dependencies are installed manually instead of using `cellxgene[prepare]`
directly because the upstream extra currently pulls `umap-learn 0.4.6`, which
is not compatible with the packaged NumPy/Numba runtime on all supported
platforms. `umap-learn 0.5.7` keeps the UMAP path working, and
`setuptools==80.9.0` keeps the legacy `pkg_resources` import used by `louvain`
available.

CELLxGENE 1.3.0 pins NumPy 2, while the compatible `prepare` stack still uses a
few NumPy 1.x aliases. The image includes a narrow `sitecustomize.py` shim that
restores `np.float_` as `np.float64` so Scanpy imports and prepare helpers work
under the pinned NumPy 2 runtime. Pandas is kept on the 2.x series because the
tested AnnData 0.10 writer path is not yet compatible with Pandas 3 string
arrays.

The `<taf-app:...>` entry embeds `--init` for Docker and Podman so the
long-running service receives signals and cleans up child processes more
reliably.

</details>

<details>
<summary>Boundaries</summary>

This app packages upstream CELLxGENE 1.3.0 as a portable local browser service.
It does not mirror the public CZ CELLxGENE Census/CZ CELLxGENE Discover portal,
and it does not add site catalogs, user management, TLS certificates, or a
persistent named Docker service.

The app includes S3 and GCS filesystem packages, but cloud credentials and
network policy remain site/user responsibilities.

Apptainer support for browser services is site-dependent because port exposure
and network policy vary across clusters.

</details>

<details>
<summary>Smoke</summary>

The TAFFISH metadata declares Docker smoke checks that verify:

```text
exist: cellxgene, cellxgene-service, python, curl, bash
test:  upstream and helper versions are pinned to 1.3.0
test:  upstream CLI, launch help, prepare help, and service help are available
test:  AnnData, Scanpy, UMAP, S3, and GCS Python imports work
test:  a minimal cellxgene prepare run generates X_umap
test:  a tiny h5ad dataset starts a local CELLxGENE service
test:  binary layout and annotation API endpoints respond successfully
test:  the user-facing localhost URL is printed
```

These checks validate the packaged service stack and browser access path. They
do not replace manual testing with real single-cell datasets.

Each smoke command is self-contained because the public index runs every
`[smoke].test` entry in a fresh temporary container. No smoke entry depends on
files created by an earlier entry.

</details>

## License and Citation

TAFFISH packaging: `Apache-2.0`.

Upstream license information: MIT.

### Upstream

```text
project: CELLxGENE
homepage: https://cellxgene.cziscience.com/
source:   https://github.com/chanzuckerberg/cellxgene
release:  https://github.com/chanzuckerberg/cellxgene/releases/tag/1.3.0
package:  pypi://cellxgene==1.3.0 plus pinned prepare dependencies
license:  MIT
citation: Megill et al. 2021, cellxgene: a performant, scalable exploration platform for high dimensional sparse matrices
doi:      10.1101/2021.04.05.438318
```

The repository wrapper files are licensed under Apache-2.0. Upstream CELLxGENE
is distributed under the MIT license, and bundled third-party Python packages
remain under their own upstream licenses.

### Citing TAFFISH

Han K et al. [TAFFISH: shell-native command-level reproducibility for bioinformatics](https://doi.org/10.1093/bioinformatics/btag825). *Bioinformatics*. 2026;42(12):btag825.
