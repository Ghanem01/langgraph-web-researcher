# Reproducible environment for the tech-watch agent and its evaluation.
# Secrets (.env) and data (archive, results) are never baked in: they are mounted at run time.
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Exact versions used for the reported results (pip freeze of the development environment).
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock

COPY . .

# Run as a non-root user.
RUN useradd --create-home agent && chown -R agent /app
USER agent

CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-t", "."]
