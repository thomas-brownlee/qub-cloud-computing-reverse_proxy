from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)
service_url = None 
discovered_containers = []

def generate_responce(response, status_code=200):
    reply = json.dumps(response)
    r = Response(response=reply, status=200, mimetype="application/json")
    r.headers["Content-Type"] = "application/json"
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r

@app.route('/', methods=['GET'])
def index():
    response = {"string": "string"}
    return generate_responce(response)

@app.route("/announce", methods=["POST"])
def handle_announcement():
    data = request.get_json()
    if not data or "hostname" not in data or "ip" not in data:
        return generate_responce({"error": "Invalid data"}, 400)

    # Add the container to the discovered list if not already present.
    container_info = {"hostname": data["hostname"], "ip": data["ip"]}
    if container_info not in discovered_containers:
        discovered_containers.append(container_info)
        print(f"Discovered new container: {container_info}")

    return generate_responce({"message": "Announcement received"})

@app.route("/containers", methods=["GET"])
def get_containers():
    if discovered_containers is []:
        return generate_responce({"Error":"no containers exist"})
    return generate_responce({"containers":discovered_containers})
