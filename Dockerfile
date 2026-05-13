FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY scripts/ ./scripts/
COPY src/ ./src/
COPY tests/ ./tests/
COPY data/ ./data/

# Make scripts executable
RUN chmod +x scripts/*.py

# Set Python path
ENV PYTHONPATH=/app

# Default command (can be overridden)
CMD ["python", "scripts/run_relevance_eval.py"]