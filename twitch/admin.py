from django.contrib import admin
from .models import User, FavoriteStreamer, Playlist, PlaylistItem

# Register your models here.
admin.site.register([User, FavoriteStreamer, Playlist, PlaylistItem])