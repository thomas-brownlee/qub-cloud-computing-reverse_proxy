import json
import os
import socket

import requests
from flask import Flask, Response, request
from requests.exceptions import ConnectionError, RequestException
from urllib3.exceptions import MaxRetryError

app = Flask(__name__)

services = None
services_config = "C:\\Git_source\\reverse_proxy\\src\\base_config.json"

HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", 80))  # Defaults to local setup


def generate_responce(response_content, status_code=200):
    try:
        response_content = json.dumps(response_content)
    except (TypeError, ValueError):
        raise ValueError("response_content could not be converted to JSON.")

    responce = Response(
        response=response_content, status=status_code, mimetype="application/json"
    )
    responce.headers["Access-Control-Allow-Origin"] = "*"
    responce.headers["Content-Type"] = "application/json"
    return responce


@app.route("/ping")
def ping():
    return generate_responce({"status": "active"}, 200)


@app.route(
    "/api/<service>",
    defaults={"service_endpoint": None},
    methods=["GET", "POST", "PUT", "DELETE"],
)
@app.route(
    "/api/<service>/<service_endpoint>", methods=["GET", "POST", "PUT", "DELETE"]
)
def reverse_proxy(service, service_endpoint):
    host_address = services.get(service)
    if host_address is None:
        return generate_responce(
            {"error": True, "message": "Service doesn't exist in service list"}, 404
        )

    try:
        responce = requests.get(host_address)
        status = responce.status_code
    except:
        return generate_responce({"error": "Service not live or doesnt exist"}, 404)
    if status == 200:
        return generate_responce({"error": "Service not live or doesnt exist"}, 404)

    internal_endpoint = f"/{service_endpoint}" if service_endpoint else ""
    query_string = "&".join(f"{key}={value}" for key, value in request.args.items())
    query_string = f"?{query_string}" if query_string else ""

    internal_request = f"{host_address}{internal_endpoint}{query_string}"
    print(f"internal_request: {internal_request}")
    responce = None
    status_code = 500
    try:
        responce = requests.get(internal_request)
        responce.raise_for_status()
        status_code = responce.status_code
    except ConnectionError as e:
        print(f"Connection error: {e}")
    except MaxRetryError as e:
        print(f"Max retries exceeded: {e}")
    except socket.gaierror as e:
        print(f"DNS resolution failed: {e}")
    except RequestException as e:
        print(f"An error occurred: {e}")
    except Exception as e:
        return generate_responce({"error": str(e), "error_code": 500}, 500)
    return generate_responce(responce, status_code)


if "__main__" == __name__:
    with open(services_config) as f:
        services = json.load(f)
    app.run(host=HOST, port=PORT)
