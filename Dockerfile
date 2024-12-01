FROM python:3.13

ENV PORT=5000
ENV HOST="0.0.0.0"
ENV SERVICE_NAME="reverse-proxy"
ENV SERVICE_CONFIG="base_config.json"

WORKDIR /APP

COPY ./requirements.txt /APP/

RUN pip install -r /APP/requirements.txt 

COPY ./src /APP

EXPOSE $PORT

ENTRYPOINT ["python3"]
CMD ["app.py"]

