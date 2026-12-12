from __future__ import annotations


class ServiceError(Exception):
    status_code = 500


class BadRequestError(ServiceError):
    status_code = 400


class NotFoundError(ServiceError):
    status_code = 404


class ConflictError(ServiceError):
    status_code = 409


class TwitchError(ServiceError):
    status_code = 502


class TwitchAuthError(TwitchError):
    status_code = 503


class TwitchUnavailableError(TwitchError):
    status_code = 502


class TwitchNotFoundError(TwitchError):
    status_code = 404