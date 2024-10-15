# Uses multi-stage builds requiring
# Check for more info https://docs.docker.com/build/building/multi-stage/

# Create a python base with shared environment variables
FROM python:3.12-slim-bookworm AS python-base
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100 \
    POETRY_HOME="/opt/poetry" \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_NO_INTERACTION=1 \
    PYSETUP_PATH="/opt/pysetup" \
    VENV_PATH="/opt/pysetup/.venv"

ENV PATH="$POETRY_HOME/bin:$VENV_PATH/bin:$PATH"

# builder-base is used to build dependencies
FROM python-base AS builder-base
RUN apt-get update \
    && apt-get install --no-install-recommends -y \
        curl=7.88.1-10+deb12u7 \
    && apt-get install -y --no-install-recommends build-essential=12.9 \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry - respects $POETRY_VERSION & $POETRY_HOME
ENV POETRY_VERSION=1.6.1
SHELL ["/bin/bash", "-o", "pipefail", "-c"]
RUN curl -sSL https://install.python-poetry.org | POETRY_HOME=${POETRY_HOME} python3 - --version ${POETRY_VERSION} && \
    chmod a+x /opt/poetry/bin/poetry

# We copy our Python requirements here to cache them
# and install only runtime deps using poetry
WORKDIR $PYSETUP_PATH
COPY ./poetry.lock ./pyproject.toml ./
RUN poetry install --no-root

# dev stage uses uvicorn server for development runs only
FROM python-base AS development
ENV FASTAPI_ENV=dev

# Copying poetry and venv into image
COPY --from=builder-base $POETRY_HOME $POETRY_HOME
COPY --from=builder-base $PYSETUP_PATH $PYSETUP_PATH

# venv already has deps installed so we get a quicker install
WORKDIR $PYSETUP_PATH
RUN poetry install --no-root

WORKDIR /app
COPY . .

EXPOSE 8000
CMD ["sh", "-c", ". /opt/pysetup/.venv/bin/activate ; uvicorn --reload --host=0.0.0.0 --port=8000 src.main:app"]

# prod stage uses the clean 'python-base' stage and copies
# in only our runtime deps that were installed in the 'builder-base'
# It uses gunicorn in front of uvicorn with one worker per cpu core for
# production environments
FROM python-base AS production
ENV FASTAPI_ENV=prod

COPY --from=builder-base $VENV_PATH $VENV_PATH
COPY gunicorn_conf.py /gunicorn_conf.py

# Create user with the name poetry
RUN groupadd -g 2500 poetry && \
    useradd -m -u 2500 -g poetry poetry

COPY --chown=poetry:poetry ./src /app/src
USER poetry
WORKDIR /app

CMD ["sh", "-c", ". /opt/pysetup/.venv/bin/activate ; gunicorn --worker-class uvicorn.workers.UvicornWorker --config /gunicorn_conf.py src.main:app"]
