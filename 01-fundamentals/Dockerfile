# Bilinçli olarak basit (henüz optimize edilmemiş) ilk Dockerfile
FROM python:3.12

WORKDIR /app
COPY app/ .
RUN pip install -r requirements.txt

ENV STORAGE_BACKEND=file
ENV DATA_FILE=/data/urls.json

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
