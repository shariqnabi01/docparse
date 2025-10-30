FROM python:3.11-slim

# system deps for pdf/image OCR
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    poppler-utils \
    tesseract-ocr \
    libtiff5-dev \
    libjpeg-dev \
    zlib1g-dev \
    libfreetype6-dev \
    liblcms2-dev \
    libwebp-dev \
    ghostscript \
    && rm -rf /var/lib/apt/lists/*

# create app dir
WORKDIR /app

# copy project
COPY . /app

# install python deps
RUN pip install --upgrade pip setuptools wheel
RUN pip install -r requirements.txt

# create uploads dir
RUN mkdir -p /app/uploads

EXPOSE 8000

# default entry: start uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "info"]
