FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Installed first, so this step is reused when only the code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Only what the app needs to run.
COPY app.py .
COPY templates templates
COPY static static

# Run without administrator rights.
RUN useradd --system appuser
USER appuser

# Render sets PORT. 10000 is its default, also used when running locally.
EXPOSE 10000
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-10000} --workers 1 --threads 4 --access-logfile - app:app"]
