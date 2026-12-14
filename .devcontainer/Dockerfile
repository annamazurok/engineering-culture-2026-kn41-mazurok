FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# Репозиторій Yarn у базовому образі має недійсний ключ і ламає apt-get update,
# а з ним і встановлення docker-in-docker. Yarn у цій роботі не потрібен.
RUN rm -f /etc/apt/sources.list.d/yarn.list \
    && rm -f /etc/apt/sources.list.d/yarn.sources