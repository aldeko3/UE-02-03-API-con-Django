from django.shortcuts import render
from django.conf import settings
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import FavoriteStreamer, Playlist, PlaylistItem, User
from .serializers import (
    FavoriteStreamerSerializer,
    PlaylistItemSerializer,
    PlaylistSerializer,
    UserSerializer,
)
from .services.twitch_service import (
    get_streamer_data,
    get_streamer_videos,
    get_video_by_id,
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class FavoriteStreamerViewSet(viewsets.ModelViewSet):
    queryset = FavoriteStreamer.objects.all()
    serializer_class = FavoriteStreamerSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user_id = self.request.query_params.get("user")
        if user_id is not None:
            queryset = queryset.filter(user_id=user_id)
        return queryset

    def perform_create(self, serializer):
        login = serializer.validated_data["twitch_streamer_login"]
        streamer = get_streamer_data(
            login,
            settings.TWITCH_CLIENT_ID,
            settings.TWITCH_CLIENT_SECRET,
        )
        serializer.save(
            twitch_streamer_id=streamer["twitch_streamer_id"],
            twitch_streamer_login=streamer["login"],
        )


class PlaylistViewSet(viewsets.ModelViewSet):
    queryset = Playlist.objects.all()
    serializer_class = PlaylistSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user_id = self.request.query_params.get("user")
        if user_id is not None:
            queryset = queryset.filter(user_id=user_id)
        return queryset


class PlaylistItemViewSet(viewsets.ModelViewSet):
    queryset = PlaylistItem.objects.all()
    serializer_class = PlaylistItemSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        playlist_id = self.request.query_params.get("playlist")
        if playlist_id is not None:
            queryset = queryset.filter(playlist_id=playlist_id)
        return queryset

    def perform_create(self, serializer):
        video_id = serializer.validated_data["twitch_video_id"]
        video = get_video_by_id(
            video_id,
            settings.TWITCH_CLIENT_ID,
            settings.TWITCH_CLIENT_SECRET,
        )
        serializer.save(
            video_title=video["title"],
            streamer_login=video["streamer_login"],
            video_url=video["url"],
        )


class StreamerViewSet(viewsets.ViewSet):
    lookup_field = "login"

    def retrieve(self, _request, login=None):
        data = get_streamer_data(
            login,
            settings.TWITCH_CLIENT_ID,
            settings.TWITCH_CLIENT_SECRET,
        )
        return Response(data)

    @action(detail=True, methods=["get"], url_path="videos")
    def videos(self, request, login=None):
        data = get_streamer_videos(
            login,
            settings.TWITCH_CLIENT_ID,
            settings.TWITCH_CLIENT_SECRET,
        )
        return Response(data)