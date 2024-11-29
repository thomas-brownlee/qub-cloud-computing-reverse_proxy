from flask import Flask, request, Response
import json
import os

app = Flask(__name__)

PORT = os.getenv("PORT", '80')          # Defaults to local setup
HOST = os.getenv("HOST", '127.0.0.1')   # Defaults to local host

@app.route('/', methods=['GET'])
def index():
    response = {"string": "string"}
    return generate_responce(response)


def generate_responce(response, status_code=200):
    reply = json.dumps(response)
    r = Response(response=reply, status=200, mimetype="application/json")
    r.headers["Content-Type"] = "application/json"
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r

def run_service():
    app.run(host=HOST, port=int(PORT))