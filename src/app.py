""" Main application for the reverse proxy"""

import json
import os
from json.decoder import JSONDecodeError

import aiohttp
import requests
from quart import Quart, Response, request

app = Quart(__name__)

services: dict = {}

services_config = os.getenv("SERVICE_CONFIG")
SERVICE_NAME = os.getenv("SERVICE_NAME")
HOST = os.getenv("HOST")
PORT = os.getenv("PORT")


def auto_discovery():
    """Holds the auto discovery service that is in development"""
    print("Running auto discovery")


@app.route(f"/api/{SERVICE_NAME}/service/ping", methods=["GET"])
async def ping():
    """
    Handles the ping request to check the status of the service.

    Returns a JSON response indicating the service is active with a 200 status code.

    :return: JSON response with status "active".
    :status 200: Service is active and responding.

    **Credit: ChatGPT Generated PyDoc**
    """
    responce = json.dumps({"status": "active"})
    r = Response(response=responce, status=200, mimetype="application/json")
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r


@app.route(f"/api/{SERVICE_NAME}/service/add", methods=["POST"])
async def add_service():
    """
    Adds services to the services list
    """
    api_return = {"error": True, "message": "", "answer": 0}

    if not request.is_json:
        api_return["answer"] = "Request needs to be in JSON format"
        return Response(json.dumps(api_return), 400, mimetype="application/json")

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


@app.route(f"/api/{SERVICE_NAME}/service/remove", methods=["POST"])
async def remove_service():
    """
    Removes a service from the services list.

    """
    api_return = {"error": True, "message": "", "answer": 0}

    if not request.is_json:
        api_return["message"] = "Request needs to be in JSON format"
        return Response(json.dumps(api_return), 400, mimetype="application/json")

    try:
        data = request.get_json()

        # Validate the JSON structure
        if not isinstance(data, dict) or "service" not in data:
            api_return["message"] = (
                "Invalid data format. Expected JSON with 'service' key."
            )
            return Response(json.dumps(api_return), 400, mimetype="application/json")

        service_name = data["service"]

        # Check if service exists
        if service_name not in services:
            api_return["message"] = f"Service '{service_name}' does not exist."
            return Response(json.dumps(api_return), 404, mimetype="application/json")

        # Remove the service
        del services[service_name]

        api_return["error"] = False
        api_return["message"] = f"Service '{service_name}' successfully removed."
        return Response(json.dumps(api_return), 200, mimetype="application/json")

    except JSONDecodeError:
        api_return["message"] = "Invalid Json in body"
        return Response(api_return, 400, mimetype="application/json")
    except ValueError as val_error:
        api_return["message"] = f"ValueError: {val_error}"
        return Response(api_return, 400, mimetype="application/json")


@app.route(f"/api/{SERVICE_NAME}/service/list", methods=["GET"])
async def list_services():
    """
    Gets the list of services on the proxy
    """
    return Response(json.dumps(services), 200, mimetype="application/json")


@app.route(
    "/api/<service>",
    defaults={"service_endpoint": None},
    methods=["GET", "POST", "PUT", "DELETE"],
)
@app.route(
    "/api/<service>/<path:service_endpoint>", methods=["GET", "POST", "PUT", "DELETE"]
)
async def reverse_proxy(service, service_endpoint):
    """
    Builts a proy
    """
    default_error = {"error": True, "message": "", "answer": 0}

    host_address = services.get(service)
    if host_address is None:
        default_error["message"] = f"Service: {service} was not found in service list"

        json_body_return = json.dumps(default_error)
        r = Response(json_body_return, status=404, mimetype="application/json")
        r.headers["Access-Control-Allow-Origin"] = "*"
        return r

    # Attempts to connect to the service host
    try:
        requests.get(host_address, timeout=10)

    except requests.exceptions.RequestException:
        default_error["message"] = "Service is not running or is incorrect"

        json_body_return = json.dumps(default_error)
        r = Response(json_body_return, status=404, mimetype="application/json")
        r.headers["Access-Control-Allow-Origin"] = "*"
        return r

    # Bundles the request into its parts
    internal_endpoint = f"/{service_endpoint}" if service_endpoint else ""
    query_string = "&".join(f"{key}={value}" for key, value in request.args.items())
    query_string = f"?{query_string}" if query_string else ""

    internal_request = f"{host_address}/api/{service}{internal_endpoint}{query_string}"

    json_inter_req_body = (
        await request.json if request.method in ["POST", "PUT"] else None
    )

    async with aiohttp.ClientSession() as session:
        try:
            async with session.request(
                method=request.method,
                url=internal_request,
                headers=dict(request.headers.items()),
                json=json_inter_req_body,
            ) as resp:

                r = Response(
                    response=await resp.text(),
                    status=resp.status,
                    headers=dict(resp.headers),
                )
                r.headers["Access-Control-Allow-Origin"] = "*"
                return r

        except (
            aiohttp.ClientError,
            aiohttp.ClientConnectionError,
            aiohttp.ServerTimeoutError,
        ) as internal_request_error:
            json_body_return = json.dumps(
                {"error": True, "message": internal_request_error}
            )
            r = Response(json_body_return, status=504, mimetype="application/json")
            r.headers["Access-Control-Allow-Origin"] = "*"
            return r


if "__main__" == __name__:
    if services_config is None:
        auto_discovery()
    else:
        try:
            with open(services_config, "r", encoding="utf-8", errors="ignore") as f:
                services = json.load(f)
        except (FileNotFoundError, JSONDecodeError) as e:
            print(f"Error loading services configuration: {e}")

    app.run(host=HOST, port=PORT)
