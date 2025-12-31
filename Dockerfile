# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/code/src

# Set work directory
WORKDIR /code

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    netcat-openbsd \
    curl \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Copy dependency files
COPY pyproject.toml /code/

# Install dependencies using uv
RUN uv pip install --system -r pyproject.toml

# Copy project
COPY src/ /code/src

# Make the entrypoint script executable
COPY entrypoint.sh /code/
RUN chmod +x /code/entrypoint.sh

# Command to run the Gunicorn server
ENTRYPOINT ["/code/entrypoint.sh"]
