FROM mcr.microsoft.com/devcontainers/base:bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl postgresql-client procps \
    && rm -rf /var/lib/apt/lists/*
