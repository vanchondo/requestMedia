FROM python:3.13-slim

LABEL app=requestmedia

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY requestMedia.py .

# application.properties NO se copia a la imagen (contiene la API key).
# Se monta al ejecutar: -v /ruta/application.properties:/app/application.properties:ro
CMD ["python", "requestMedia.py"]
