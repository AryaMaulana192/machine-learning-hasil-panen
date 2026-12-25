# Web prediksi hasil panen, tanpa library tambahan.
# Jalanin: docker build -t machine-learning-hasil-panen .
#          docker run --rm -p 8000:8000 machine-learning-hasil-panen
FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

ENV HOST=0.0.0.0 \
    PORT=8000 \
    PYTHONUNBUFFERED=1

EXPOSE 8000
CMD ["python", "web/app.py"]
