# ---- Dockerfile for Student Expense Manager ----

# Lightweight official Python image (slim = much smaller than the full image)
FROM python:3.12-slim

LABEL org.opencontainers.image.title="Student Expense Manager" \
      org.opencontainers.image.description="Flask app to track student expenses with SQLite/PostgreSQL support"

# Don't write .pyc files and don't buffer logs (so `docker logs` is live)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# All following commands run from /app inside the container
WORKDIR /app

# Copy only requirements first so Docker can cache the install layer
COPY requirements.txt .

# Install dependencies without keeping pip's download cache (smaller image)
RUN --mount=type=secret,id=pip_cert if [ -f /run/secrets/pip_cert ]; then export PIP_CERT=/run/secrets/pip_cert; fi && pip install --no-cache-dir -r requirements.txt

# Copy the application source code
COPY src/ ./src/

# Security: run as a non-root user
RUN useradd --create-home appuser && chmod -R a+rX /app/src
USER appuser

# Document the port the app listens on
EXPOSE 5000

# Docker checks this command to decide if the container is healthy
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# Start the production server (gunicorn) from the src folder
WORKDIR /app/src
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "run:app"]
