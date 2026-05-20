FROM python:3.11-slim-bookworm AS builder

ARG CELLXGENE_VERSION=1.3.0

ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PIP_NO_CACHE_DIR=1

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential \
      ca-certificates \
      git \
 && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/cellxgene

ENV PATH=/opt/cellxgene/bin:${PATH}

RUN python -m pip install --upgrade pip setuptools wheel \
 && python -m pip install \
      "cellxgene==${CELLXGENE_VERSION}" \
      "anndata==0.10.9" \
      "louvain" \
      "pandas==2.3.3" \
      "python-igraph" \
      "scanpy==1.9.8" \
      "setuptools==80.9.0" \
      "umap-learn==0.5.7" \
      "gcsfs" \
 && python -m pip check

FROM python:3.11-slim-bookworm

ARG CELLXGENE_VERSION=1.3.0

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      bash \
      ca-certificates \
      curl \
      libgomp1 \
      libstdc++6 \
 && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/cellxgene /opt/cellxgene
COPY docker/cellxgene-service /usr/local/bin/cellxgene-service
COPY docker/sitecustomize.py /opt/cellxgene/lib/python3.11/site-packages/sitecustomize.py

RUN chmod 755 /usr/local/bin/cellxgene-service

ENV PATH=/opt/cellxgene/bin:${PATH}
ENV PYTHONNOUSERSITE=1
ENV CELLXGENE_DISABLE_BROWSER=1

RUN set -eux; \
    cellxgene --version 2>&1 | grep -F "${CELLXGENE_VERSION}" >/dev/null; \
    cellxgene --help 2>&1 | grep -F "launch" >/dev/null; \
    cellxgene launch --help 2>&1 | grep -F "Launch the cellxgene data viewer" >/dev/null; \
    cellxgene prepare --help 2>&1 | grep -F "Preprocess data for use with cellxgene" >/dev/null; \
    cellxgene-service --version | grep -F "cellxgene-service ${CELLXGENE_VERSION}" >/dev/null; \
    cellxgene-service --help | grep -F "Usage: cellxgene-service" >/dev/null; \
    python -c "import anndata, gcsfs, louvain, numpy, pandas, pkg_resources, scanpy, scipy, s3fs, umap"

WORKDIR /root

ENTRYPOINT []
CMD ["cellxgene-service"]

ENV TAFFISH_ENV=TAFFISH
ENV TAFFISH_NAME=cellxgene
