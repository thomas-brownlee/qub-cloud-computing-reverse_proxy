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


@app.route(f"/api/{SERVICE_NAME}/ping")
def ping():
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
    A reverse proxy handler for routing requests to a specified service.

    This function handles requests to the `/api/<service>` or `/api/<service>/<service_endpoint>`
    URL paths. It forwards the request to the appropriate service based on the `service` parameter
    and, if applicable, to a specific `service_endpoint`. It also handles GET, POST, PUT, and DELETE
    HTTP methods.

    **Request Flow:**
    1. The service is identified via the `service` URL parameter.
    2. If `service_endpoint` is provided, it appends to the service URL.
    3. The function then checks whether the service is available by making a test GET request.
    4. If the service is available, the function constructs the internal request URL, including any query parameters.
    5. A request is sent to the internal service endpoint, and the response is returned to the client.

    **Error Handling:**
    - If the specified service is not found in the `services` dictionary, a "no service found" message is returned.
    - If the service does not respond, a "service not responding" error is returned.
    - If an error occurs while forwarding the request to the service, the error is propagated back to the client.

    :param service: The name of the service to forward the request to.
    :param service_endpoint: The specific endpoint on the service to forward the request to (optional).
    :return: A JSON response returned to the client with the status code from the service.

    :raises requests.exceptions.RequestException: If the internal service is unreachable or a request error occurs.

    **HTTP Methods Supported:**
    - GET: Retrieve data from the specified service.
    - POST: Send data to the service for processing.
    - PUT: Update existing data on the service.
    - DELETE: Remove data from the service.

    **Example Usage:**

    - `GET /api/my_service` - Forwards a GET request to `my_service`.
    - `POST /api/my_service/endpoint` - Forwards a POST request to `my_service/endpoint`.

    :status 200: Success, service response returned.
    :status 500: Service not responding or internal error.
    :status 404: No service found in the service registry.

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
