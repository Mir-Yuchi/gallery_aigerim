from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Album(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='albums')
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        # detect privacy change
        old_public = None
        if self.pk:
            try:
                old_public = Album.objects.only('is_public').get(pk=self.pk).is_public
            except Album.DoesNotExist:
                old_public = None
        super().save(*args, **kwargs)
        # If album became private -> make all photos inside private
        if old_public is True and self.is_public is False:
            Photo.objects.filter(album=self).update(is_public=False)


def photo_upload_path(instance, filename):
    return f'photos/user_{instance.author_id}/{timezone.now().strftime("%Y/%m/%d")}/{filename}'

class Photo(models.Model):
    image = models.ImageField(upload_to=photo_upload_path)
    caption = models.CharField(max_length=255)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='photos')
    album = models.ForeignKey(Album, on_delete=models.CASCADE, null=True, blank=True, related_name='photos')
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    share_token = models.CharField(max_length=64, unique=True, null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.caption} by {self.author}'


class FavoritePhoto(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_photos')
    photo = models.ForeignKey(Photo, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'photo')

class FavoriteAlbum(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_albums')
    album = models.ForeignKey(Album, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'album')
