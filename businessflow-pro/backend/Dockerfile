FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 flow
COPY . .
USER flow
ENTRYPOINT ["python","entry.py"]
CMD ["python","-m","uvicorn","app.main:app","--host","0.0.0.0","--no-access-log"]
