#!/usr/bin/env bash
set -e

mkdir -p data/uploads data/sample

# Generate sample contracts if they don't exist
if [ ! "$(ls -A data/sample/ 2>/dev/null)" ]; then
    python -m scripts.generate_sample_contracts || true
fi

# Start API server in background
uvicorn contract_analytics.main:app --host 0.0.0.0 --port "${API_PORT:-8000}" &

# Wait for API
for i in $(seq 1 30); do
    if curl -s "http://127.0.0.1:${API_PORT:-8000}/health" >/dev/null 2>&1; then
        break
    fi
    sleep 1
done

# Start Streamlit (foreground)
exec streamlit run ca_frontend/app.py \
    --server.port "${PORT:-8501}" \
    --server.address 0.0.0.0 \
    --server.headless true \
    --browser.gatherUsageStats false
