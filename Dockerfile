FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr-eng tesseract-ocr && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m demo
COPY *.py ./
ENV SPENDMIND_PUBLIC_DEMO=1
USER demo
CMD ["sh","-c","exec streamlit run app.py --server.address=0.0.0.0 --server.port=${PORT:-10000} --server.headless=true --server.maxUploadSize=5 --browser.gatherUsageStats=false"]
