from django.utils.dateparse import parse_datetime
from rest_framework import status
from rest_framework.response import Response


def validation_error_response(serializer) -> Response:
    field_name, field_errors = next(iter(serializer.errors.items()))
    return Response(
        {
            "error": field_errors[0],
            "field": field_name,
        },
        status=status.HTTP_400_BAD_REQUEST,
    )


def bad_request_response(message: str, field: str | None = None) -> Response:
    payload = {"error": message}
    if field:
        payload["field"] = field
    return Response(payload, status=status.HTTP_400_BAD_REQUEST)


def not_found_response(message: str) -> Response:
    return Response({"error": message}, status=status.HTTP_404_NOT_FOUND)


def parse_limit(limit: str | None) -> tuple[int | None, Response | None]:
    if not limit:
        return None, None

    try:
        parsed_limit = int(limit)
    except ValueError:
        return None, bad_request_response("The 'limit' query parameter must be a whole number.")

    if parsed_limit <= 0:
        return None, bad_request_response("The 'limit' query parameter must be greater than 0.")

    return parsed_limit, None


def parse_iso_datetime_param(value: str | None, field_name: str) -> tuple[object | None, Response | None]:
    if not value:
        return None, None

    try:
        parsed_value = parse_datetime(value)
    except ValueError:
        parsed_value = None
    if parsed_value is None:
        return None, bad_request_response(
            f"The '{field_name}' query parameter must be a valid ISO-8601 timestamp."
        )

    return parsed_value, None
