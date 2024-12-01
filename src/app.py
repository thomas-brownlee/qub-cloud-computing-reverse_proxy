""" Main application for the reverse proxy"""

import json
import os

import requests
from flask import Flask, request
from requests.exceptions import RequestException

from responce_util import generate_response
from service_message import ServiceMessage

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
    return generate_response({"status": "active"}, 200)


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
    Handles requests and proxies them to a specified service with GET, POST, PUT, DELETE methods.

    Routes requests to `/api/<service>` or `/api/<service>/<service_endpoint>` for the 
    specified service. Handles service availability checks, forwards requests to the 
    internal service, and returns the response to the client.

    Error handling for service not found, service not responding, or request errors.

    :param service: The name of the service to forward the request to.
    :param service_endpoint: The specific endpoint on the service to forward the request(optional).
    :return: JSON response returned to the client with the status code from the service.

    :raises requests.exceptions.RequestException: If the internal service is unreachable or a 
    request error occurs.

    **Credit: ChatGPT Generated PyDoc**
    """
    host_address = services.get(service)
    if host_address is None:
        return generate_response(ServiceMessage.no_service_found)

    # Check if the service is their
    try:
        requests.get(host_address, timeout=10)
    except requests.exceptions.RequestException:
        return generate_response(ServiceMessage.service_not_responding)

    internal_endpoint = f"/{service_endpoint}" if service_endpoint else ""
    query_string = "&".join(f"{key}={value}" for key, value in request.args.items())
    query_string = f"?{query_string}" if query_string else ""

    internal_request = f"{host_address}{internal_endpoint}{query_string}"

    responce = None
    status_code = 500
    try:
        responce = requests.get(internal_request, timeout="25")
        responce.raise_for_status()
        status_code = responce.status_code
    except (ConnectionError, RequestException) as e:
        return generate_response({"error": str(e), "error_code": 500}, 500)

    return generate_response(responce.json(), status_code)


if "__main__" == __name__:
    with open(services_config, encoding="utf-8", errors="ignore") as f:
        services = json.load(f)
    app.run(host=HOST, port=PORT)
