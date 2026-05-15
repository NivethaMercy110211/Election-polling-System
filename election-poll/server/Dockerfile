FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY run.py seed.py ./

ENV SQLITE_PATH=/data/poll.db
ENV PYTHONUNBUFFERED=1

RUN mkdir -p /data

EXPOSE 3001

CMD ["sh", "-c", "python seed.py && python run.py"]
