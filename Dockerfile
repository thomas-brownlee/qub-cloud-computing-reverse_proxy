FROM python:3.13-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1\
    PORT=5000\
    HOST="0.0.0.0"\
    SERVICE_NAME="reverse-proxy"\
    SERVICE_CONFIG="base_config.json"

WORKDIR /APP

COPY ./requirements.txt /APP/

RUN apk add --no-cache curl

RUN pip install --no-compile --no-cache-dir  -r /APP/requirements.txt 

COPY ./src /APP

EXPOSE $PORT

ENTRYPOINT ["python3"]
CMD ["app.py"]

