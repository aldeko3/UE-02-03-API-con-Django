from __future__ import annotations

import time
from typing import Any

import requests

from twitch.services.exceptions import (
    TwitchAuthError,
    TwitchNotFoundError,
    TwitchUnavailableError,
)

TWITCH_TOKEN_URL = "https://id.twitch.tv/oauth2/token"
TWITCH_API_URL = "https://api.twitch.tv/helix"

_token_cache: dict[str, Any] = {
    "access_token": None,
    "expires_at": 0.0,
}


def get_twitch_token(
    client_id: str | None,
    client_secret: str | None,
) -> str:
    if not client_id or not client_secret:
        raise TwitchAuthError(
            "Faltan las credenciales de Twitch "
            "(TWITCH_CLIENT_ID / TWITCH_CLIENT_SECRET)"
        )

    now = time.time()
    if _token_cache["access_token"] and now < _token_cache["expires_at"]:
        return _token_cache["access_token"]

    payload = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "client_credentials",
    }
    try:
        response = requests.post(TWITCH_TOKEN_URL, data=payload, timeout=10)
    except requests.exceptions.RequestException as exc:
        raise TwitchUnavailableError(
            "No se pudo conectar con la API de autenticación de Twitch"
        ) from exc

    if response.status_code != 200:
        raise TwitchAuthError("No se pudo autenticar con la API de Twitch")

    data = response.json()
    access_token = data.get("access_token")
    if not access_token:
        raise TwitchAuthError(
            "La API de Twitch no devolvió un token válido"
        )

    expires_in = data.get("expires_in", 3600)
    _token_cache["access_token"] = access_token
    _token_cache["expires_at"] = now + expires_in - 60

    return access_token


def _get_headers(token: str, client_id: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Client-Id": client_id,
    }


def _twitch_get(
    path: str,
    params: dict[str, Any],
    client_id: str | None,
    client_secret: str | None,
) -> list[dict]:
    url = f"{TWITCH_API_URL}{path}"
    token = get_twitch_token(client_id, client_secret)

    try:
        response = requests.get(
            url,
            headers=_get_headers(token, client_id),
            params=params,
            timeout=10,
        )
        if response.status_code == 401:
            _token_cache["access_token"] = None
            token = get_twitch_token(client_id, client_secret)
            response = requests.get(
                url,
                headers=_get_headers(token, client_id),
                params=params,
                timeout=10,
            )
    except requests.exceptions.RequestException as exc:
        raise TwitchUnavailableError(
            "No se pudo conectar con la API de Twitch"
        ) from exc

    if response.status_code != 200:
        raise TwitchUnavailableError(
            "La API de Twitch devolvió un error"
        )

    return response.json().get("data", [])


def get_streamer_data(
    login: str,
    client_id: str | None,
    client_secret: str | None,
) -> dict:
    data = _twitch_get(
        "/users",
        {"login": login.lower()},
        client_id,
        client_secret,
    )
    if not data:
        raise TwitchNotFoundError("Streamer no encontrado")

    streamer = data[0]
    return {
        "twitch_streamer_id": streamer["id"],
        "login": streamer["login"],
        "display_name": streamer["display_name"],
        "description": streamer["description"],
        "broadcaster_type": streamer["broadcaster_type"],
        "profile_image_url": streamer["profile_image_url"],
    }


def get_streamer_videos(
    login: str,
    client_id: str | None,
    client_secret: str | None,
) -> dict:
    streamer = get_streamer_data(login, client_id, client_secret)

    data = _twitch_get(
        "/videos",
        {"user_id": streamer["twitch_streamer_id"], "first": 10},
        client_id,
        client_secret,
    )

    return {
        "streamer": streamer["login"],
        "videos": [
            {
                "twitch_video_id": video["id"],
                "title": video["title"],
                "streamer_login": video["user_login"],
                "url": video["url"],
                "duration": video["duration"],
                "view_count": video["view_count"],
                "created_at": video["created_at"],
            }
            for video in data
        ],
    }


def get_video_by_id(
    video_id: str,
    client_id: str | None,
    client_secret: str | None,
) -> dict:
    data = _twitch_get(
        "/videos",
        {"id": video_id},
        client_id,
        client_secret,
    )
    if not data:
        raise TwitchNotFoundError("Vídeo no encontrado en Twitch")

    video = data[0]
    return {
        "twitch_video_id": video["id"],
        "title": video["title"],
        "streamer_login": video["user_login"],
        "url": video["url"],
        "duration": video["duration"],
    }
