# ---------- Stage 1: builder ----------
# Installs the Python packages into a virtual environment.
FROM python:3.12-slim AS builder

WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt


# ---------- Stage 2: runtime ----------
# Starts from a clean image and copies ONLY the ready venv + app code.
# No build tools, no tests, so the final image is smaller and safer.
FROM python:3.12-slim

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
COPY app ./app

# Run as a normal user, not root (good security practice)
RUN useradd --create-home appuser
USER appuser

EXPOSE 8080

# Docker checks /health every 30s and marks the container healthy/unhealthy
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')" || exit 1

# 1 worker because books are stored in memory (one shared copy of the data)
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "--threads", "4", "app.main:app"]
