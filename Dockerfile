FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Run as a non-root user (Agent Manager rejects images that run as root).
RUN useradd --uid 10001 --no-create-home agent && chown -R agent /app
USER 10001
EXPOSE 8000
CMD ["python", "main.py"]
