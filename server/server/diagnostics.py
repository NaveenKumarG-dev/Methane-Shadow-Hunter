"""Only server-generated identifiers and fixed labels enter shared logs."""
from logging import Formatter
from uuid import UUID, uuid4


class SafeFormatter(Formatter):
    def format(self, record):
        request = getattr(record, "request", None)
        request_id = getattr(request, "request_id", None)
        correlation = request_id.hex if isinstance(request_id, UUID) else "-"
        return f"event=service severity={record.levelno} request={correlation}"


def correlate(get_response):
    def middleware(request):
        request.request_id = uuid4()
        response = get_response(request)
        response["X-Request-ID"] = request.request_id.hex
        response["Cache-Control"] = "no-store"
        return response

    return middleware
