FROM python:3.12-alpine

# Set working directory
WORKDIR /app

# Alpine needs only these lightweight build deps (no apt-get)
RUN apk add --no-cache gcc musl-dev libpq-dev curl

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY app.py .

# Create non-root user for security
RUN adduser -D appuser && chown -R appuser /app
USER appuser

EXPOSE 5000

# Health check using curl
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Run with gunicorn for production
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "app:app"]
