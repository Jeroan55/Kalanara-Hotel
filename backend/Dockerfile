# Image for the Kalanara reservation API.
# File: backend/Dockerfile
FROM python:3.12-slim

# Don't write .pyc files; print logs immediately (no buffering); keep the image small
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Copy the requirement files first: Docker caches this layer, so dependencies are
# only reinstalled when these files change, not on every code edit.
COPY requirements.txt requirements-dev.txt ./
ARG INSTALL_DEV=false
RUN if [ "$INSTALL_DEV" = "true" ]; then pip install -r requirements-dev.txt; \
    else pip install -r requirements.txt; fi

COPY . .

# Never run the app as root inside the container
RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000
# --no-server-header: don't advertise which server software (and version) we run
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-server-header"]
