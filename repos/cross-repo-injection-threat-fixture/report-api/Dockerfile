FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
ENV QUERY_SERVICE_URL=http://query-service.internal:8091
ENV AUDIT_SERVICE_URL=http://audit-service.internal:8092
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
