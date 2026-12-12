from django.db import IntegrityError
from rest_framework.response import Response
from rest_framework.views import exception_handler
from twitch.services.exceptions import ServiceError


def custom_exception_handler(exc, context):
    if isinstance(exc, ServiceError):
        return Response({"detail": str(exc)}, status=exc.status_code)

    if isinstance(exc, IntegrityError):
        return Response(
            {"detail": "El registro ya existe (restricción de unicidad)."},
            status=409,
        )

    return exception_handler(exc, context)