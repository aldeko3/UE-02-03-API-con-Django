from rest_framework import serializers
from .models import FavoriteStreamer, Playlist, PlaylistItem, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = "__all__"


class FavoriteStreamerSerializer(serializers.ModelSerializer):
    class Meta:
        model = FavoriteStreamer
        fields = "__all__"
        read_only_fields = ("twitch_streamer_id", "created_at")


class PlaylistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Playlist
        fields = "__all__"


class PlaylistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlaylistItem
        fields = "__all__"
        read_only_fields = ("video_title", "streamer_login", "video_url", "added_at")