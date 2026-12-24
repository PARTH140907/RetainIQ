FROM python:3.14-slim
WORKDIR /app
RUN pip install --no-cache-dir "psycopg[binary]"
COPY src/load_database.py ./src/
COPY models/v2.0/metadata.json ./models/v2.0/
COPY backend/customers_v2.json ./backend/
CMD ["python", "src/load_database.py"]
