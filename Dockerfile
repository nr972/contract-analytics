FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml .
COPY src/ src/
RUN pip install --no-cache-dir .

COPY . .

RUN mkdir -p data/uploads data/sample

EXPOSE 8000

CMD ["uvicorn", "contract_analytics.main:app", "--host", "0.0.0.0", "--port", "8000"]
