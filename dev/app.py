import requests
import socket
import time
import endpoint_dev
import os

REVERSE_PROXY_HOST = os.getenv("REVERSE_PROXY")
PORT = os.getenv("PORT")
SERVICE_NAME = os.getenv('SERVICE_NAME')


def announce():
    print(f"pinging to: {REVERSE_PROXY_HOST}/api/reverse-proxy/service/ping")
    response = requests.get(f"{REVERSE_PROXY_HOST}/api/reverse-proxy/service/ping")
    container_id = socket.gethostname()  # Get container's hostname.
    ip_address = socket.gethostbyname(container_id)  # Get container's IP address.
    print (f"Responce is live: {response}")
    for _ in range(60):
        try:
            print(f"Announcing from {container_id} ({ip_address})...")
            response = requests.post(f"{REVERSE_PROXY_HOST}/api/reverse-proxy/service/announce", json={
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
    try:
        if REVERSE_PROXY_HOST is not None:
            announce()
        endpoint_dev.run_service()
    except Exception as E:
        print(E)
