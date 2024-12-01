from flask import Flask, request, Response
import requests
import json
import os

SERVICE_NAME = os.getenv("SERVICE_NAME", 'reverse-proxy') # Defaults to local setup


app = Flask(__name__)
services: dict = {}


def generate_responce(response, status_code=200):
    reply = json.dumps(response)
    r = Response(response=reply, status=status_code, mimetype="application/json")
    r.headers["Content-Type"] = "application/json"
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r

@app.route(f"/", methods=["GET"])
def entry():
    responce = {
        "service":SERVICE_NAME,
        "error": True,
        "message": "please use correct endpoints"
    }
    return generate_responce(responce, 400)


@app.route(f"/api/{SERVICE_NAME}/services", methods=["GET"])
def proxy_service_list_active():
    if not services:
        return generate_responce({"Error":"no containers exist"})
    return generate_responce({"services":services})


@app.route(f"/api/{SERVICE_NAME}/service/ping", methods=["GET"])
def proxy_service_ping():
    return generate_responce({"service_status":"active"}, 200)


@app.route(f"/api/{SERVICE_NAME}/service/announce", methods=["POST"])
def handle_announcement():
    data = request.get_json()
    
    # Validate input data
    if not data or "containerId" not in data or "ipAddress" not in data or "port" not in data or "serviceName" not in data:
        return generate_responce({"error": "Invalid data"}), 400
    
    service_name = data['serviceName']
    url_address = f"http://{data['ipAddress']}:{data['port']}"
    container_id = data['containerId']
    
    if services.get(service_name) is None:
        services.update({service_name:{}})
    
    if services[service_name].get(url_address) is None:
        services[service_name].update({url_address:{}})
    
    on_file_container = services[service_name][url_address].get(container_id)

    container_info = {
                    "container_id" : container_id,
                    "last_ping": None,
                    "service_active": True,
                }
    
    if on_file_container is None:
        services[service_name][url_address].update(container_info)
    if on_file_container != container_id:
        services[service_name][url_address].clear()
        services[service_name][url_address].update(container_info)

    return generate_responce({"message": "Announcement received"}), 200

@app.route('/api/<service>', defaults={'service_endpoint':None}, methods = ["GET","POST","PUT","DELETE"])
@app.route('/api/<service>/<service_endpoint>', methods=['GET'])
def proxy_route_to_service(service, service_endpoint):
    
    service_lists:dict = services.get(service)
    query_keys = request.args.keys()

    print(query_keys)
    if service_lists is None:
        return "failed" # TODO FIX
    
    service_request = f"{list(service_lists.keys())[0]}"

    if service_endpoint is not None:
        service_request += f"/{service_endpoint}"
    if query_keys is not None:
        query_list = []
        for key in query_keys:
            service_endpoint.append(f"{key}={request.args[key]}")
        service_endpoint += f"?{','.join(query_list)}"
    print(service_endpoint)

    try:
        response = requests.get(service_request)
    except requests.exceptions.RequestException as e:
        return generate_responce({"error321": str(e)}, 500) 
    
    return generate_responce(response.json(), 200)

if __name__ == "__main__":
    print("http://127.0.0.1/api/ronald/macdonalds?text=run%20aways&text2=run%20aways")
    app.run(host="127.0.0.1", port=80)