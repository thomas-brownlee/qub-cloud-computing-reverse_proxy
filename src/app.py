""" Main application for the reverse proxy"""

import json
import os

import requests
from flask import Flask, Response, request

app = Flask(__name__)

services: dict | None = None

services_config = os.getenv("SERVICE_CONFIG")
SERVICE_NAME = os.getenv("SERVICE_NAME")
HOST = os.getenv("HOST")
PORT = int(os.getenv("PORT"))


@app.route(f"/api/{SERVICE_NAME}/service/ping")
def ping():
    """
    Handles the ping request to check the status of the service.

    Returns a JSON response indicating the service is active with a 200 status code.

    :return: JSON response with status "active".
    :status 200: Service is active and responding.

    **Credit: ChatGPT Generated PyDoc**
    """
    response = Response(
        {"status": "active"},
        200,
        mimetype="application/json",
    )
    return response


@app.route(
    "/api/<service>",
    defaults={"service_endpoint": None},
    methods=["GET", "POST", "PUT", "DELETE"],
)
@app.route(
    "/api/<service>/<service_endpoint>", methods=["GET", "POST", "PUT", "DELETE"]
)
def reverse_proxy(service, service_endpoint):
    """ 
    Builts a proy
    """
    host_address = services.get(service)
    if host_address is None:
        raise Exception("Service is not in the service list")  # TODO add a return code

    try:
        requests.get(host_address, timeout=10)
    except requests.exceptions.RequestException:
        raise Exception("Service Not active")  # TODO add a return code

    internal_endpoint = f"/{service_endpoint}" if service_endpoint else ""
    query_string = "&".join(f"{key}={value}" for key, value in request.args.items())
    query_string = f"?{query_string}" if query_string else ""

    internal_request = f"{host_address}{internal_endpoint}{query_string}"

    match request.method:
        case "GET":
            resp = requests.get(internal_request, timeout= 30)
        case "POST":
            resp = requests.post(internal_request, timeout= 30)
        case "PUT":
            resp = requests.put(internal_request, timeout= 30)
        case "DELETE":
            resp = requests.delete(internal_request, timeout= 30)
        case _:
            raise Exception("Method Not allowed")  # TODO add a return code

    excluded_headers = [
        "content-encoding",
        "content-length",
        "transfer-encoding",
        "connection",
    ]

    headers = []
    for name, value in resp.raw.headers.items():
        if name.lower() not in excluded_headers:
            headers.append((name, value))

    response = Response(resp.content, resp.status_code, headers)

    return response


if "__main__" == __name__:
    with open(services_config, encoding="utf-8", errors="ignore") as f:
        services = json.load(f)
    app.run(host=HOST, port=PORT)
