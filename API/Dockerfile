FROM python:3.12-slim

WORKDIR /app

COPY api_requirements.txt .
RUN pip install --no-cache-dir -r api_requirements.txt
COPY  --from=common clients_requirements.txt .
RUN pip install --no-cache-dir -r clients_requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
