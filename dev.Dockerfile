FROM python:3.13

ARG DOCKER_TAG
ENV APP_VERSION=$DOCKER_TAG

WORKDIR /APP

COPY ./requirements.txt /APP/
RUN pip install -r requirements.txt

COPY ./dev /APP/

EXPOSE 80

CMD ["python3", "app.py"]
