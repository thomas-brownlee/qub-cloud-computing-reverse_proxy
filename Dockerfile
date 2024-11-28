FROM python:3.13

ARG DOCKER_TAG
ENV APP_VERSION=$DOCKER_TAG
ENV PORT=5000
ENV HOST="0.0.0.0"

WORKDIR /APP

COPY ./requirements.txt /APP/

RUN pip install -r /APP/requirements.txt 

COPY ./src /APP

EXPOSE $PORT

ENTRYPOINT ["python3"]
CMD ["app.py"]
