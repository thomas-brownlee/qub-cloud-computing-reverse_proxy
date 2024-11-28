import threading
import time
import json
import requests  # Install requests if not already available


class JSONUpdater:
    def __init__(self, api_url, update_interval=5):
        """
        Initialize the JSONUpdater class.

        :param api_url: The API endpoint to fetch data from.
        :param update_interval: Time interval (in seconds) between API updates.
        """
        self.api_url = api_url
        self.update_interval = update_interval
        self.json_object = {}  # The main JSON object to store updated data
        self.running = False
        self.thread = None

    def _fetch_data(self):
        """
        Fetch data from the API and update the JSON object.
        """
        try:
            response = requests.get(self.api_url)
            response.raise_for_status()
            data = response.json()
            # Update the JSON object with data from the API
            self.json_object.update(data)
        except requests.RequestException as e:
            print(f"Error fetching data from API: {e}")

    def _background_task(self):
        """
        Background task to periodically update the JSON object.
        """
        while self.running:
            self._fetch_data()
            time.sleep(self.update_interval)

    def start_background_updates(self):
        """
        Start the background thread to update the JSON object.
        """
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._background_task, daemon=True)
            self.thread.start()

    def stop_background_updates(self):
        """
        Stop the background thread.
        """
        self.running = False
        if self.thread:
            self.thread.join()

    def get_json_object(self):
        """
        Get the current JSON object.

        :return: The current JSON object.
        """
        return json.dumps(self.json_object)


# Example Usage:
if __name__ == "__main__":
    # Example API URL (replace with a real endpoint)
    api_url = "https://jsonplaceholder.typicode.com/todos/1"

    updater = JSONUpdater(api_url, update_interval=10)
    updater.start_background_updates()

    # Simulate front-end calls to get the JSON object
    try:
        for _ in range(5):  # Replace with actual front-end interactions
            print("Front-end request:")
            print(updater.get_json_object())
            time.sleep(3)
    finally:
        updater.stop_background_updates()
