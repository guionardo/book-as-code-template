FROM debian:13-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ruby ruby-dev ruby-bundler build-essential cmake bison flex libpango1.0-dev libgdk-pixbuf-2.0-dev pkg-config \
        libxml2-dev libxslt1-dev zlib1g-dev \
        make python3 python3-pip python3-pil git openssh-client ca-certificates \
        bash curl tar gzip locales graphviz  default-jre-headless \
        unzip poppler-utils nodejs npm chromium chromium-sandbox \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1000 vscode \
    && useradd --uid 1000 --gid 1000 --create-home --shell /bin/bash vscode

ENV LANG=C.UTF-8 LC_ALL=C.UTF-8
ENV BUNDLE_GEMFILE=/opt/editorial/Gemfile BUNDLE_PATH=/opt/editorial/gems
WORKDIR /opt/editorial
COPY Gemfile Gemfile.lock ./
ENV BUNDLE_FROZEN=true
RUN bundle install \
    && chmod -R a+rX /opt/editorial

ARG TARGETARCH
RUN set -eux; \
    case "${TARGETARCH}" in \
      amd64) EPUBVERI_TARGET=x86_64-unknown-linux-gnu; EPUBVERI_SHA256=f3f60dc47452daa40853c6a1bb36e55e33db04edb64c0b7f62d16e82b83d9f7e ;; \
      arm64) EPUBVERI_TARGET=aarch64-unknown-linux-gnu; EPUBVERI_SHA256=49baedbcad8c5341a04c5e418559c88171dc63fa443946578b12d35e810f5096 ;; \
      *) echo "Unsupported container architecture: ${TARGETARCH}" >&2; exit 1 ;; \
    esac; \
    EPUBVERI_VERSION=0.52.0; \
    EPUBVERI_ASSET="epubveri-${EPUBVERI_TARGET}.tar.gz"; \
    mkdir -p /opt/epubveri/${EPUBVERI_VERSION} /tmp/epubveri; \
    curl -fsSL "https://github.com/veripublica/epubveri/releases/download/v${EPUBVERI_VERSION}/${EPUBVERI_ASSET}" -o /tmp/epubveri/archive.tar.gz; \
    curl -fsSL "https://github.com/veripublica/epubveri/releases/download/v${EPUBVERI_VERSION}/SHA256SUMS.txt" -o /tmp/epubveri/SHA256SUMS.txt; \
    grep -F "${EPUBVERI_SHA256}  ${EPUBVERI_ASSET}" /tmp/epubveri/SHA256SUMS.txt; \
    printf '%s  %s\n' "${EPUBVERI_SHA256}" /tmp/epubveri/archive.tar.gz | sha256sum -c -; \
    tar -xzf /tmp/epubveri/archive.tar.gz -C /tmp/epubveri; \
    install -m 0755 "$(find /tmp/epubveri -type f -name epubveri -print -quit)" /opt/epubveri/${EPUBVERI_VERSION}/epubveri; \
    sha256sum /opt/epubveri/${EPUBVERI_VERSION}/epubveri > /opt/epubveri/${EPUBVERI_VERSION}/epubveri.sha256; \
    for license in LICENSE LICENSE-COMMERCIAL.md LICENSING.md LICENSE-THIRD-PARTY.txt; do \
      test -f "/tmp/epubveri/epubveri-${EPUBVERI_TARGET}/$license"; \
      install -m 0644 "/tmp/epubveri/epubveri-${EPUBVERI_TARGET}/$license" "/opt/epubveri/${EPUBVERI_VERSION}/$license"; \
    done; \
    rm -rf /tmp/epubveri

RUN set -eux; \
    EPUBCHECK_VERSION=5.4.0; \
    mkdir -p /opt/epubcheck/${EPUBCHECK_VERSION} /tmp/epubcheck; \
    curl -fsSL "https://github.com/w3c/epubcheck/releases/download/v${EPUBCHECK_VERSION}/epubcheck-${EPUBCHECK_VERSION}.zip" -o /tmp/epubcheck/archive.zip; \
    printf '%s  %s\n' '33350c61038e71dfb3d45a76aed04bf5481e6d5500cb780f6e98db8bbd15a28c' /tmp/epubcheck/archive.zip | sha256sum -c -; \
    unzip -q /tmp/epubcheck/archive.zip -d /tmp/epubcheck/unpacked; \
    cp -a /tmp/epubcheck/unpacked/epubcheck-${EPUBCHECK_VERSION}/. /opt/epubcheck/${EPUBCHECK_VERSION}/; \
    printf '%s  %s\n' '2146665a124998dc6c908010ffe0d09dc4f4c8014f2c8fd6a1aa11f64c40ac93' /opt/epubcheck/${EPUBCHECK_VERSION}/epubcheck.jar | sha256sum -c -; \
    rm -rf /tmp/epubcheck

USER vscode
