from django import forms
from .models import Photo, Album

class PhotoForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ['image', 'caption', 'album', 'is_public']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user is not None:
            # Only user's own albums
            self.fields['album'].queryset = Album.objects.filter(author=user)

    def clean(self):
        cleaned = super().clean()
        album = cleaned.get('album')
        is_public = cleaned.get('is_public')
        if album and album.author != self.initial.get('author') and self.instance.author_id is None:
            # in create with initial set in view; or enforce with request in view
            pass
        if album and album.is_public is False and is_public:
            raise forms.ValidationError("Фото в приватном альбоме не может быть публичным.")
        return cleaned

class AlbumForm(forms.ModelForm):
    class Meta:
        model = Album
        fields = ['title', 'description', 'is_public']
