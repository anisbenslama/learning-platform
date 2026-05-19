FROM python:3.11-alpine

WORKDIR /app

# Installer les dépendances système nécessaires
RUN apk add --no-cache gcc musl-dev linux-headers postgresql-dev

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8003

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]
