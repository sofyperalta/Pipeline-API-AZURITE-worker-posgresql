FROM python:3.12-slim 

WORKDIR /app

COPY  clients_requirements.txt .
RUN pip install --no-cache-dir -r clients_requirements.txt

COPY . .


COPY  test_requirements.txt .
RUN pip install --no-cache-dir -r test_requirements.txt

CMD ["pytest", "app/tests/", "-v", "--disable-warnings", "--cov=app/", "--cov-report", "term-missing"]