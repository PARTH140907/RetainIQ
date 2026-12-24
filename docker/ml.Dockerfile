FROM python:3.14-slim
WORKDIR /app
RUN pip install --no-cache-dir numpy==2.4.4 pandas==3.0.2 scikit-learn==1.9.0 \
    joblib==1.5.3 fastapi==0.141.1 uvicorn==0.54.0
COPY ml_api ./ml_api
COPY models/retainiq_logreg.joblib ./models/
USER nobody
CMD ["uvicorn", "ml_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
