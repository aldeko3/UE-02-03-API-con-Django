from django.db import models

# Create your models here.

class User(models.Model):
    username = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    first_surname = models.CharField(max_length=100)
    second_surname = models.CharField(max_length=100, null=True, blank=True)
    email = models.EmailField(max_length=100, unique=True)
    favorite_category = models.CharField(max_length=100, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.username

class FavoriteStreamer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    twitch_streamer_id = models.CharField(max_length=50)
    twitch_streamer_login = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "favorite_streamers"
        unique_together = ("user", "twitch_streamer_id")

    def __str__(self):
        return f"{self.user.username} -> {self.twitch_streamer_login}"

class Playlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "playlists"

    def __str__(self):
        return f"{self.name} ({self.user.username})"

class PlaylistItem(models.Model):
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
    twitch_video_id = models.CharField(max_length=50)
    video_title = models.CharField(max_length=255)
    streamer_login = models.CharField(max_length=100)
    video_url = models.CharField(max_length=255)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "playlist_items"
        unique_together = ("playlist", "twitch_video_id")

    def __str__(self):
        return self.video_title