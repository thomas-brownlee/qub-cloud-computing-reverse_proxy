import endpoint
import os
import socket


hostname = socket.gethostname() 
PORT = os.getenv("PORT", '80')          # Defaults to local setup
HOST = os.getenv("HOST", '127.0.0.1')   # Defaults to local host

DOCKER_TAG = os.getenv("APP_VERSION", "latest")
SERVICE_NAME = os.getenv("COMPOSE_SERVICE", "reverse-proxy")
NETWORK_IP = socket.gethostbyname(hostname)
CONTAINER_HOST = os.getenv("CONTAINER_HOST") 


if __name__ == "__main__":
    print(f"PORT: {PORT}")
    print(f"HOST: {HOST}")
    print(f"DOCKER_TAG: {DOCKER_TAG}")
    print(f"SERVICE_NAME: {SERVICE_NAME}")
    print(f"Netword id: {NETWORK_IP}")
    print(f"CONTAINER_HOST: {CONTAINER_HOST}")
    endpoint.service_url = {
        "char-count": {
        "url": "http://char-count:90",
        "instructions": None
        },
        "full-stop-count":{
           "url": "http://full-stop-count:80" ,
           "instructions": None
        },
        "palidrone-count":{
           "url": "http://palidrone-count:80" ,
           "instructions": None
        },
        "average-length":{
           "url": "http://average-length:80" ,
           "instructions": None
        },
        "spell-checker":{
           "url": "http://spell-checker:5000" ,
           "instructions": None
        },
        "word-count":{
            "url":"http://word-count:80",
            "instructions":None
        }
    }

    #endpoint.app.run(host=HOST, port=PORT)
