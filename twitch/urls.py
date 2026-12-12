from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FavoriteStreamerViewSet,
    PlaylistItemViewSet,
    PlaylistViewSet,
    StreamerViewSet,
    UserViewSet,
)

router = DefaultRouter()
router.register(r"users", UserViewSet)
router.register(r"favorite-streamers", FavoriteStreamerViewSet)
router.register(r"playlists", PlaylistViewSet)
router.register(r"playlist-items", PlaylistItemViewSet)
router.register(r"streamers", StreamerViewSet, basename="streamers")

urlpatterns = [
    path("", include(router.urls)),
]