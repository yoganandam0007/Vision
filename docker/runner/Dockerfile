FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install standard system libraries and dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install standard testing frameworks and tools in container
RUN pip install --no-cache-dir \
    pytest>=8.0.0 \
    pytest-asyncio>=0.23.0 \
    pytest-mock>=3.12.0 \
    pytest-cov>=4.1.0

# Create a restricted, non-privileged sandbox user
RUN groupadd -g 1000 sandbox && \
    useradd -u 1000 -g sandbox -m -s /bin/bash sandboxuser

# Prepare workspace directory with appropriate permissions
RUN mkdir -p /workspace && chown -R sandboxuser:sandbox /workspace

WORKDIR /workspace

# Copy custom entrypoint script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

USER sandboxuser

ENTRYPOINT ["/entrypoint.sh"]
CMD ["pytest", "-v"]
