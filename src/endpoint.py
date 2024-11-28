from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)
service_url = None 
discovered_containers = {}

def generate_responce(response, status_code=200):
    reply = json.dumps(response)
    r = Response(response=reply, status=200, mimetype="application/json")
    r.headers["Content-Type"] = "application/json"
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r

@app.route('/', methods=['GET'])
def index():
    return "Reverse Proxy"

@app.route("/announce", methods=["POST"])
def handle_announcement():
    data = request.get_json()
    if not data or "hostname" not in data or "ip" not in data or "port" not in data:
        return generate_responce({"error": "Invalid data"}, 400)
    
    service_name = data['service_name']
    url_address = f"{data["ip_address"]}:{data["port"]}"
    container_id = f"{data["containerId"]}"
    # Add the container to the discovered list if not already present.
    if discovered_containers.get(service_name) is None:
        content = { 
            url_address:{
                "container_id":container_id
            }
        }
        discovered_containers.append(content)
    

    return generate_responce({"message": "Announcement received"})

@app.route("/containers", methods=["GET"])
def get_containers():
    if discovered_containers == []:
        return generate_responce({"Error":"no containers exist"}) #TODO fix
    return generate_responce({"containers":discovered_containers})
