FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxrender1 \
    libxext6 \
    libgl1 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy everything (including models/)
COPY . .

# Install PaddleOCR + FastAPI stack
RUN pip install --no-cache-dir \
    paddlepaddle==2.6.2 \
    paddleocr==2.6 \
    pillow \
    fastapi \
    uvicorn[standard] \
    asyncpg \
    imagehash \
    python-multipart

# Install numpy override
RUN pip install --no-cache-dir --no-deps "numpy==1.26.4"

# Create extraction directories
RUN mkdir -p /app/models/det/ch_PP-OCRv2_det_infer && \
    mkdir -p /app/models/rec/ch_PP-OCRv2_rec_infer && \
    mkdir -p /app/models/cls/ch_ppocr_mobile_v2.0_cls_infer

# Extract model tarballs
RUN tar -xf /app/models/det/ch_PP-OCRv2_det_infer.tar -C /app/models/det && \
    tar -xf /app/models/rec/ch_PP-OCRv2_rec_infer.tar -C /app/models/rec && \
    tar -xf /app/models/cls/ch_ppocr_mobile_v2.0_cls_infer.tar -C /app/models/cls && \
    rm /app/models/det/ch_PP-OCRv2_det_infer.tar && \
    rm /app/models/rec/ch_PP-OCRv2_rec_infer.tar && \
    rm /app/models/cls/ch_ppocr_mobile_v2.0_cls_infer.tar

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
