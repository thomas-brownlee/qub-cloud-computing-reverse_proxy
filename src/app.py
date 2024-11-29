import endpoint
import os
import socket


hostname = socket.gethostname() 
PORT = os.getenv("PORT", '80')          # Defaults to local setup
HOST = os.getenv("HOST", '127.0.0.1')   # Defaults to local host
NETWORK_IP = socket.gethostbyname(hostname)


if __name__ == "__main__":
    endpoint.app.run(host=HOST, port=PORT)
