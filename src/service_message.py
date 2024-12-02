""" Hold the message needed to be processed """

import dataclasses


@dataclasses.dataclass
class ServiceMessage:
    """Holds the json message that are commonally needed"""

    ping_message: tuple[dict, int] = {"status": "active"}, 200

    bad_json_request: tuple[dict, int] = {
        "error": True,
        "message": "Services reply could not be converted to JSON.",
        "answer": 0,
    }, 400

    no_service_found: tuple[dict, int] = {
        "error": True,
        "message": "Service doesn't exist in service list",
        "answer": 0,
    }, 404

    service_not_responding: tuple[dict, int] = {
        "error": True,
        "message": "Service not live or doesnt exist",
        "answer": 0,
    }, 404

    non_json_responce: tuple[dict, int] = {
        "error": True,
        "message": "Service replied with a non json responce",
        "answer": 0,
    }, 500

    non_dict_or_invalid_responce: tuple[dict, int] = {
        "error": True,
        "message": "Service replied with a non json responce",
        "answer": 0,
    }, 500
