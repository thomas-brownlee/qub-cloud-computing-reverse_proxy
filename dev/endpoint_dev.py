from flask import Flask, request, Response
import json
import os

app = Flask(__name__)

PORT = os.getenv("PORT")          # Defaults to local setup
HOST = os.getenv("HOST")   # Defaults to local host
SERVICE_NAME = os.getenv("SERVICE_NAME")

@app.route(f'/api/{SERVICE_NAME}/ping', methods=['GET'])
def index():
    response = {"status": "online"}
    return generate_responce(response, 200)

app = Flask(__name__)

@app.errorhandler(Exception)
def handle_exception(e):
    """
    Catch all exceptions and return a standardized error response.
    """
    # Default error message and status code
    error_response = {
        "error": "An unexpected error occurred.",
        "details": str(e)
    }
    status_code = 500  # Default to Internal Server Error

    # If the exception is HTTPException, extract the status code
    if hasattr(e, 'code') and isinstance(e.code, int):
        status_code = e.code
        error_response["error"] = e.name if hasattr(e, 'name') else "HTTP Error"

    return generate_responce(error_response, status_code) 


def generate_responce(response, status_code=200):
    reply = json.dumps(response)
    r = Response(response=reply, status=status_code, mimetype="application/json")
    r.headers["Content-Type"] = "application/json"
    r.headers["Access-Control-Allow-Origin"] = "*"
    return r

def run_service():
    app.run(host=HOST, port=HOST)