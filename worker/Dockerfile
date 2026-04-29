FROM python:3.12-slim AS worker_base 

WORKDIR /app

COPY api_requirements.txt .
RUN pip install --no-cache-dir -r api_requirements.txt
COPY  --from=common clients_requirements.txt .
RUN pip install --no-cache-dir -r clients_requirements.txt

COPY . .

FROM worker_base AS worker_test
WORKDIR /app

COPY  --from=common  test_requirements.txt .
RUN pip install --no-cache-dir -r test_requirements.txt

CMD ["python", "main.py"]
