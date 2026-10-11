FROM python:3.6
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
ENV JWT_SECRET=changeme FLASK_DEBUG=1
EXPOSE 5000
CMD ["python", "app.py"]
