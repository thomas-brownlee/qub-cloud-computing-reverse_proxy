""" Hold the message needed to be processed """
import dataclasses


@dataclasses.dataclass
class ServiceMessage():
    """ Holds the json message that are commonally needed """
    PING_MESSAGE: tuple = {"status": "active"}, 200
    
    BAD_JSON_REQUEST: tuple = {
        "error": True,
        "message":"Services reply could not be converted to JSON.",
        "answer":0
    }, 400

    NO_SERVICE_FOUND: tuple = {
        "error": True,
        "message":"Service doesn't exist in service list",
        "answer":0
        }, 404

    SERVICE_NOT_RESPONDING:tuple = {
    "error": True,
    "error_msg": "Service not live or doesnt exist",
    }, 404
