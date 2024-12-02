""" Holds a Utility function to return the api responce from a json object """

import json

from flask import Response

from service_message import ServiceMessage


def generate_response(response_content: dict | Response, status_code=200, headers=None):
    """
    Generate a JSON HTTP response.

    Args:
        response_content: The content to include in the response body. Must be JSON serializable.
        status_code: The HTTP status code for the response (default is 200).
        headers: A dictionary of additional headers to include in the response (default is None).

    Returns:
        A Flask Response object with the specified content, status, and headers.

    Raises:
        ValueError: If the response_content cannot be converted to JSON.
    """   
    json_content = None
    if isinstance(response_content, dict):
        json_content = response_content

    elif isinstance(response_content, Response):
        try:
            json_content = response_content.get_json()
        except (TypeError, ValueError):
            return generate_response(ServiceMessage.bad_json_request)
    else:
        return generate_response(ServiceMessage.non_dict_or_invalid_responce)

    if isinstance(json_content, dict):
        try:
            json_content = json.dumps(json_content)
        except (TypeError, ValueError):
            return generate_response(ServiceMessage.non_json_responce)

    response = Response(
        response=json_content,
        status=status_code,
        mimetype="application/json",
    )

    # Default headers
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Content-Type"] = "application/json"

    # Additional headers if provided
    if headers:
        for key, value in headers.items():
            response.headers[key] = value

    return response
