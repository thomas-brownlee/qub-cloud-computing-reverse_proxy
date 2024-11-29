FROM python:3.13

ENV SERVICE_NAME="dev-test-proxy"
ENV PORT=80
ENV HOST="0.0.0.0"

WORKDIR /APP

COPY ./requirements.txt /APP/
RUN pip install -r requirements.txt

COPY ./dev /APP/

EXPOSE $PORT

CMD ["python3", "app.py"]
