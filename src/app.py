"""
Runs the main functionality of the reverse proxy
"""

import asyncio
import json
import os
from json.decoder import JSONDecodeError

import aiohttp
import quart_cors
from quart import Quart, Response, request

import service_discovery

app = Quart(__name__)
app = quart_cors.cors(app, allow_origin="*")  # Allow all origins

configured_services = {}
services = {}
AUTO_DISCOVERY = True

# Configuration from environment variables
SERVICE_NAME = os.getenv("SERVICE_NAME")
HOST = os.getenv("HOST")
PORT = os.getenv("PORT")


async def update_variable_periodically():
    """Update the services list periodically if auto_discovery is enabled."""
    global services  # pylint: disable=W0603
    await asyncio.sleep(10)
    while AUTO_DISCOVERY:
        services = service_discovery.get_active_services()
        if configured_services:
            services.update(configured_services)
        await asyncio.sleep(30)


@app.before_serving
async def before_serving():
    """Runs before the server starts."""
    # Start the background task
    asyncio.create_task(update_variable_periodically())


@app.route(f"/api/{SERVICE_NAME}/service/ping", methods=["GET"])
async def ping():
    """Handles the ping request to check the status of the service."""
    response = json.dumps({"status": "active"})
    r = Response(response=response, status=200, mimetype="application/json")
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r


@app.route(f"/api/{SERVICE_NAME}/service/add", methods=["POST"])
async def add_service():
    """Adds services to the services list."""
    api_return = {"error": True, "message": "", "answer": 0}

    if not request.is_json:
        api_return["answer"] = "Request needs to be in JSON format"
        return Response(json.dumps(api_return), 400, mimetype="application/json")

    try:
        data = await request.get_json()

        if not isinstance(data, dict):
            api_return["message"] = "Invalid data format, Expected JSON"
            return Response(json.dumps(api_return), 400, mimetype="application/json")

        services.update(data)
        configured_services.update(data)
        api_return["error"] = False
        api_return["message"] = "Function successful"
        return Response(json.dumps(api_return), 200, mimetype="application/json")

    except JSONDecodeError:
        api_return["message"] = "Invalid JSON in body"
        return Response(json.dumps(api_return), 400, mimetype="application/json")
    except ValueError as val_error:
        api_return["message"] = f"ValueError: {val_error}"
        return Response(json.dumps(api_return), 400, mimetype="application/json")


@app.route(f"/api/{SERVICE_NAME}/service/remove", methods=["DELETE"])
async def remove_service():
    """Removes a service from the services list."""
    api_return = {"error": True, "message": "", "answer": 0}

    if not request.is_json:
        api_return["message"] = "Request needs to be in JSON format"
        return Response(json.dumps(api_return), 400, mimetype="application/json")

    try:
        data = await request.get_json()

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
        del configured_services[service_name]

        api_return["error"] = False
        api_return["message"] = f"Service '{service_name}' successfully removed."
        return Response(json.dumps(api_return), 200, mimetype="application/json")

    except JSONDecodeError:
        api_return["message"] = "Invalid JSON in body"
        return Response(json.dumps(api_return), 400, mimetype="application/json")
    except ValueError as val_error:
        api_return["message"] = f"ValueError: {val_error}"
        return Response(json.dumps(api_return), 400, mimetype="application/json")


@app.route(f"/api/{SERVICE_NAME}/service/list", methods=["GET"])
async def list_services():
    """Gets the list of services on the proxy."""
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
    """Handles reverse proxying of requests to services."""
    default_error = {"error": True, "message": "", "answer": 0}

    host_address = services.get(service)
    print(host_address)
    if not host_address or host_address == SERVICE_NAME:
        default_error["message"] = (
            f"Service '{service}' was not found in the service list."
        )
        return Response(
            json.dumps(default_error), status=404, mimetype="application/json"
        )

    # Attempts to connect to the service host
    try:
        async with aiohttp.ClientSession() as session:
            url = f"{host_address}/api/{service}/service/ping"
            async with session.get(url, timeout=10) as resp:
                if resp.status != 200:
                    default_error["message"] = "Service failed to connect."
                    return Response(
                        json.dumps(default_error),
                        status=404,
                        mimetype="application/json",
                    )
    except (aiohttp.ClientConnectionError, aiohttp.ClientResponseError) as error:
        default_error["message"] = (
            f"Unable to connect to service '{service}'. Connection failed.{error}"
        )
        return Response(
            json.dumps(default_error), status=503, mimetype="application/json"
        )
    except asyncio.TimeoutError:
        default_error["message"] = f"Connection to service '{service}' timed out."
        return Response(
            json.dumps(default_error), status=504, mimetype="application/json"
        )

    # Bundles the request into its parts
    internal_endpoint = f"/{service_endpoint}" if service_endpoint else ""
    query_string = "&".join(f"{key}={value}" for key, value in request.args.items())
    query_string = f"?{query_string}" if query_string else ""

    internal_request = f"{host_address}/api/{service}{internal_endpoint}{query_string}"

    json_inter_req_body = (
        await request.json if request.method in ["POST", "PUT"] else None
    )

    try:
        async with aiohttp.ClientSession() as session:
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

    except aiohttp.ClientError as internal_request_error:
        json_body_return = json.dumps(
            {"error": True, "message": str(internal_request_error)}
        )
        return Response(json_body_return, status=504, mimetype="application/json")


if __name__ == "__main__":
    app.run(host=HOST, port=PORT)
