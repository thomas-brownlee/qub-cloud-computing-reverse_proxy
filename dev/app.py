import requests
import socket
import time
import endpoint
import os

LISTENER_URL = "http://reverse-proxy:5000"

PORT = os.getenv("PORT", '80')
SERVICE_NAME = os.getenv('SERVICE_NAME', "default")


def announce():
    container_id = socket.gethostname()  # Get container's hostname.
    ip_address = socket.gethostbyname(container_id)  # Get container's IP address.
    response = requests.get(f"{LISTENER_URL}/")
    print (f"Responce is live: {response}")
    for _ in range(60):
        try:
            print(f"Announcing from {container_id} ({ip_address})...")
            response = requests.post(f"{LISTENER_URL}/announce", json={
                "containerId": container_id,
                "ipAddress": ip_address, 
                "port":PORT, 
                "serviceName":SERVICE_NAME
                })
            print(f"Response from listener: {response.status_code} - {response.text}")
            return
        except Exception as e:
            print(f"Failed to announce: {e}")
            time.sleep(5)
    raise RuntimeError("Failed to connect to reverse proxy after retries.")


if __name__ == "__main__":
    announce()
    endpoint.run_service()

