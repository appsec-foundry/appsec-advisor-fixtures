FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install -r requirements.txt
COPY . .
ENV BILLING_PROVIDER_API_KEY=sk_live_fifty_service_billing_worker_key
USER root
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
