""" Main application for the reverse proxy"""

import json
import os
from json.decoder import JSONDecodeError

import requests
from flask import Flask, Response, request

app = Flask(__name__)

services: dict | None = None

services_config = os.getenv("SERVICE_CONFIG")
SERVICE_NAME = os.getenv("SERVICE_NAME")
HOST = os.getenv("HOST")
PORT = int(os.getenv("PORT"))


@app.route(f"/api/{SERVICE_NAME}/service/ping", methods=["GET"])
def ping():
    """
    Handles the ping request to check the status of the service.

    Returns a JSON response indicating the service is active with a 200 status code.

    :return: JSON response with status "active".
    :status 200: Service is active and responding.

    **Credit: ChatGPT Generated PyDoc**
    """
    return Response({"status": "active"}, 200, mimetype="application/json")


@app.route(f"/api/{SERVICE_NAME}/service/add", methods=["POST"])
def add_service():
    """
    Adds services to the services list
    """
    api_return = {"error": True, "message": "", "answer": 0}

    if not request.is_json:
        api_return["answer"] = "Request needs to be in JSON format"
        return Response(api_return, 400, mimetype="application/json")

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            api_return["message"] = "Invalid data format, Expected JSON"
            return Response(api_return, 400, mimetype="application/json")

        services.update(data)
        api_return["error"] = False
        api_return["message"] = "function successfull"
        return Response(api_return, 200, mimetype="application/json")

    except JSONDecodeError:
        api_return["message"] = "Invalid Json in body"
        return Response(api_return, 400, mimetype="application/json")
    except ValueError as val_error:
        api_return["message"] = f"ValueError: {val_error}"
        return Response(api_return, 400, mimetype="application/json")

@app.route(f"/api/{SERVICE_NAME}/service/list", methods=["GET"])
def add_service():
    """
    Gets the list of services on the proxy
    """
    return Response(services, 200, mimetype="application/json")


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
    default_error = {"error": True, "message": "", "answer": 0}

    host_address = services.get(service)
    if host_address is None:
        default_error["message"] = "Service: was not found in service list"
        return Response(default_error, 404, mimetype="application/json")

    # Attempts to connect to the service host
    try:
        requests.get(host_address, timeout=10)
    except requests.exceptions.RequestException:
        default_error["message"] = "Service is not running or is incorrect"
        return Response(default_error, 404, mimetype="application/json")

    # Bundles the request into its parts
    internal_endpoint = f"/{service_endpoint}" if service_endpoint else ""
    query_string = "&".join(f"{key}={value}" for key, value in request.args.items())
    query_string = f"?{query_string}" if query_string else ""

    internal_request = f"{host_address}{internal_endpoint}{query_string}"

    # Switches to the correct http method
    match request.method:
        case "GET":
            resp = requests.get(internal_request, timeout=30)
        case "POST":
            resp = requests.post(internal_request, timeout=30)
        case "PUT":
            resp = requests.put(internal_request, timeout=30)
        case "DELETE":
            resp = requests.delete(internal_request, timeout=30)
        case _:
            default_error["message"] = "Method is not allowed for this endpoint"
            return Response(default_error, 405, mimetype="application/json")

    # List of headers needing to be excluded
    excluded_headers = [
        "content-encoding",
        "content-length",
        "transfer-encoding",
        "connection",
    ]

    # Generate a list of the headers that are to be passed back to client
    headers = []
    for name, value in resp.raw.headers.items():
        if name.lower() not in excluded_headers:
            headers.append((name, value))

    return Response(resp.content, resp.status_code, headers)


if "__main__" == __name__:
    with open(services_config, encoding="utf-8", errors="ignore") as f:
        services = json.load(f)
    app.run(host=HOST, port=PORT)
