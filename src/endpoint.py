from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)
service_url = None 
discovered_containers: dict = {}

def generate_responce(response, status_code=200):
    reply = json.dumps(response)
    r = Response(response=reply, status=status_code, mimetype="application/json")
    r.headers["Content-Type"] = "application/json"
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r

@app.route('/', methods=['GET'])
def index():
    return "Reverse Proxy"

@app.route("/announce", methods=["POST"])
def handle_announcement():
    data = request.get_json()
    
    # Validate input data
    if not data or "containerId" not in data or "ipAddress" not in data or "port" not in data or "serviceName" not in data:
        return generate_responce({"error": "Invalid data"}), 400
    
    service_name = data['serviceName']
    url_address = f"{data['ipAddress']}:{data['port']}"
    container_id = data['containerId']
    
    if discovered_containers.get(service_name) is None:
        discovered_containers.update({service_name:[]})
    
    if url_address not in discovered_containers[service_name]:
        discovered_containers[service_name].append(url_address)

    return generate_responce({"message": "Announcement received"}), 200

@app.route("/containers", methods=["GET"])
def get_containers():
    if discovered_containers == []:
        return generate_responce({"Error":"no containers exist"})
    return generate_responce({"containers":discovered_containers})
