import json
import os

import requests
from flask import Flask, request, Response

app = Flask(__name__)

services = None
services_config = "base_config.json"

HOST = os.getenv("HOST", '127.0.0.1')
PORT = int(os.getenv("PORT", 80))  # Defaults to local setup


def generate_responce(response, status_code=200):
    responce = Response(
        response=json.dumps(response),
        status=status_code,
        mimetype="application/json"
    )
    responce.headers["Access-Control-Allow-Origin"] = "*"
    responce.headers["Content-Type"] = "application/json"
    return responce


@app.route('/ping')
def ping():
    return generate_responce({"status": "active"}, 200)


@app.route('/api/<service>', defaults={'service_endpoint': None}, methods=["GET", "POST", "PUT", "DELETE"])
@app.route('/api/<service>/<service_endpoint>', methods=["GET", "POST", "PUT", "DELETE"])
def hello(service, service_endpoint):
    internal_request = services.get(service)
    if internal_request is None:
        return generate_responce({"error": "Service not found"}, 404)

    internal_request += f"/{service_endpoint}" if service_endpoint else ""
    query_string = "&".join(f"{key}={value}" for key, value in request.args.items())
    internal_request += f"?{query_string}"
    responce = requests.get(internal_request)
    return generate_responce(responce.json(), responce.status_code)


if "__main__" == __name__:
    with open(services_config) as f:
        services = json.load(f)
    app.run(host=HOST, port=PORT)
