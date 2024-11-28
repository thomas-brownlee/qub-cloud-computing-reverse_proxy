import requests
import socket
import time

LISTENER_URL = "http://reverse-proxy:5000"

def wait_for_reverse_proxy(url, retries=5, delay=5):
    for attempt in range(retries):
        try:
            response = requests.get(url)
            if response.status_code == 200:
                print("Reverse proxy is ready.")
                return
        except requests.ConnectionError:
            print(f"Attempt {attempt + 1}/{retries}: Reverse proxy not ready.")
            time.sleep(delay)
    raise RuntimeError("Failed to connect to reverse proxy after retries.")

def announce():
    hostname = socket.gethostname()  # Get container's hostname.
    ip_address = socket.gethostbyname(hostname)  # Get container's IP address.

    response = requests.get(f"{LISTENER_URL}/")
    print (f"Responce is live: {response}")

    try:
        print(f"Announcing from {hostname} ({ip_address})...")
        response = requests.post(f"{LISTENER_URL}/announce", json={"hostname": hostname, "ip": ip_address})
        print(f"Response from listener: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Failed to announce: {e}")

if __name__ == "__main__":
    wait_for_reverse_proxy(f"{LISTENER_URL}/", retries=5, delay=5)
    announce()
