from flask import Flask, request, Response
import json
import os

app = Flask(__name__)

PORT = os.getenv("PORT")          # Defaults to local setup
HOST = os.getenv("HOST")   # Defaults to local host
SERVICE_NAME = os.getenv("SERVICE_NAME")

@app.route(f'/{SERVICE_NAME}/ping/', methods=['GET'])
def index():
    response = {"status": "online"}
    return generate_responce(response, 200)


def generate_responce(response, status_code=200):
    reply = json.dumps(response)
    r = Response(response=reply, status=status_code, mimetype="application/json")
    r.headers["Content-Type"] = "application/json"
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r

def run_service():
    app.run(host=HOST, port=int(PORT))