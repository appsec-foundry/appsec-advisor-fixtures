FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
ENV AUTH_SERVICE_URL=http://auth-service.internal:8081
ENV PAYMENT_SERVICE_URL=http://payment-service.internal:8082
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
