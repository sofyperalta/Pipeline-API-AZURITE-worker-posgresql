FROM python:3.12-slim AS api_base 

WORKDIR /app

COPY api_requirements.txt .
RUN pip install --no-cache-dir -r api_requirements.txt
COPY  --from=common clients_requirements.txt .
RUN pip install --no-cache-dir -r clients_requirements.txt

COPY . .

EXPOSE 8000

FROM api_base AS api_test
WORKDIR /app

COPY  --from=common  test_requirements.txt .
RUN pip install --no-cache-dir -r test_requirements.txt

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
