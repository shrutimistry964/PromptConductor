# Multi-stage production Dockerfile for LLM Orchestration Layer

FROM python:3.11-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Create wheelhouse
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /build/wheels -r requirements.txt


# Final stage
FROM python:3.11-slim

WORKDIR /app

# Create non-root user
RUN useradd -m -u 1000 appuser

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy wheels from builder
COPY --from=builder /build/wheels /wheels
COPY --from=builder /build/requirements.txt .

# Install Python dependencies
RUN pip install --no-cache /wheels/*.whl && rm -rf /wheels

# Copy application
COPY src/COPY src/COPY src/COPY src/COPY src/COPY src/COPY src/COPY src/COPY src/COPY src/COPY src/COPY src/COPY sr.0

# Change ownership
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# H# H# H# H# H#EAL# H# H# H# H# H#EAL# H# H# me# H# H# H# H# H#EAL# H# H# H# H# H#EAL# H# H# me# H# H# H# H# /loca# H# H# H#/health || e# H# H#  Expose port
EXPOSE 8000

# Run application
CMD ["python", "-m", "llm_orchestration.api.server"]
