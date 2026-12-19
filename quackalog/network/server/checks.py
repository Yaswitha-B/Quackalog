import json

NAME_LENGTH = 100
TEXT_BYTES = 30_000


# The duck asked for something it can't have. The text is for the person to read.
class Refused(Exception):
    pass


# Every field comes from outside, so each is checked before it is used.
def text_in(body, field, size=len, most=NAME_LENGTH):
    value = body.get(field)
    if not isinstance(value, str) or not 0 < size(value) <= most:
        raise Refused(f"The {field.replace('_', ' ')} is missing or too long.")
    return value


# Measured as it is sent: one Telugu or Hindi letter takes 6 bytes there.
def sent_bytes(value):
    return len(json.dumps(value))


def long_text_in(body, field):
    return text_in(body, field, sent_bytes, TEXT_BYTES)


def choice_in(body, field, choices):
    value = text_in(body, field)
    if value not in choices:
        raise Refused(f"The {field} must be one of: {', '.join(sorted(choices))}.")
    return value


def number_in(body, field, most):
    value = body.get(field)
    if type(value) is not int or value < 1:
        raise Refused(f"The {field} must be a number above 0.")
    return min(value, most)


def list_in(body, field):
    value = body.get(field)
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise Refused(f"The {field} must be a list of texts.")
    return value
