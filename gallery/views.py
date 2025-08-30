import json, secrets
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse
from django.http import JsonResponse, HttpResponseForbidden, Http404
from django.db.models import Q, Count
from django.contrib import messages

from .models import Photo, Album, FavoritePhoto, FavoriteAlbum
from .forms import PhotoForm, AlbumForm

class PhotoListView(ListView):
    model = Photo
    template_name = 'gallery/photo_list.html'
    context_object_name = 'photos'
    paginate_by = 12

    def get_queryset(self):
        # Only public photos in main list
        return Photo.objects.filter(is_public=True).select_related('author', 'album').order_by('-created_at')


class RequireOwnerOrAdmin(UserPassesTestMixin):
    def test_func(self):
        obj = self.get_object()
        return self.request.user.is_staff or (hasattr(obj, 'author') and obj.author == self.request.user)


class PhotoDetailView(LoginRequiredMixin, DetailView):
    model = Photo
    template_name = 'gallery/photo_detail.html'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if obj.is_public or obj.author == self.request.user:
            return obj
        raise Http404("Фото недоступно.")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        photo = self.object
        # Favorited users list
        ctx['favorited_users'] = [fp.user for fp in photo.favorited_by.select_related('user').all()]
        # For buttons state
        ctx['is_favorited'] = self.request.user.is_authenticated and FavoritePhoto.objects.filter(user=self.request.user, photo=photo).exists()
        # precompute share link for template convenience
        if photo.share_token:
            from django.urls import reverse
            ctx['share_link'] = self.request.build_absolute_uri(reverse('photo_by_token', args=[photo.share_token]))
        return ctx


class PhotoCreateView(LoginRequiredMixin, CreateView):
    model = Photo
    form_class = PhotoForm
    template_name = 'gallery/photo_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        form.instance.author = self.request.user
        # Ensure album belongs to user
        album = form.cleaned_data.get('album')
        if album and album.author != self.request.user:
            return HttpResponseForbidden("Нельзя загружать в чужой альбом.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('gallery:photo_detail', args=[self.object.pk])


class PhotoUpdateView(LoginRequiredMixin, RequireOwnerOrAdmin, UpdateView):
    model = Photo
    form_class = PhotoForm
    template_name = 'gallery/photo_form.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        album = form.cleaned_data.get('album')
        if album and album.author != self.request.user and not self.request.user.is_staff:
            return HttpResponseForbidden("Нельзя перемещать в чужой альбом.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('gallery:photo_detail', args=[self.object.pk])


class PhotoDeleteView(LoginRequiredMixin, RequireOwnerOrAdmin, DeleteView):
    model = Photo
    template_name = 'gallery/photo_confirm_delete.html'
    success_url = reverse_lazy('home')


class AlbumDetailView(LoginRequiredMixin, DetailView):
    model = Album
    template_name = 'gallery/album_detail.html'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if obj.is_public or obj.author == self.request.user:
            return obj
        raise Http404("Альбом недоступен.")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        album = self.object
        ctx['is_favorited'] = self.request.user.is_authenticated and FavoriteAlbum.objects.filter(user=self.request.user, album=album).exists()
        return ctx


class AlbumCreateView(LoginRequiredMixin, CreateView):
    model = Album
    form_class = AlbumForm
    template_name = 'gallery/album_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('gallery:album_detail', args=[self.object.pk])


class AlbumUpdateView(LoginRequiredMixin, RequireOwnerOrAdmin, UpdateView):
    model = Album
    form_class = AlbumForm
    template_name = 'gallery/album_form.html'

    def get_success_url(self):
        return reverse('gallery:album_detail', args=[self.object.pk])


class AlbumDeleteView(LoginRequiredMixin, RequireOwnerOrAdmin, DeleteView):
    model = Album
    template_name = 'gallery/album_confirm_delete.html'
    success_url = reverse_lazy('home')


@login_required
def favorites_view(request):
    fav_photos = Photo.objects.filter(favorited_by__user=request.user).select_related('author', 'album')
    fav_albums = Album.objects.filter(favorited_by__user=request.user).select_related('author')
    return render(request, 'gallery/favorites.html', {'fav_photos': fav_photos, 'fav_albums': fav_albums})


@login_required
def api_favorite_add(request):
    if request.method != "POST":
        return JsonResponse({'ok': False, 'error': 'POST only'}, status=405)
    try:
        data = json.loads(request.body.decode('utf-8'))
        kind = data.get('type')
        obj_id = int(data.get('id'))
    except Exception:
        return JsonResponse({'ok': False, 'error': 'Bad JSON'}, status=400)

    if kind == "photo":
        photo = get_object_or_404(Photo, pk=obj_id, is_public=True)
        FavoritePhoto.objects.get_or_create(user=request.user, photo=photo)
        return JsonResponse({'ok': True, 'status': 'added'})
    elif kind == "album":
        album = get_object_or_404(Album, pk=obj_id, is_public=True)
        FavoriteAlbum.objects.get_or_create(user=request.user, album=album)
        return JsonResponse({'ok': True, 'status': 'added'})
    return JsonResponse({'ok': False, 'error': 'Unknown type'}, status=400)


@login_required
def api_favorite_remove(request):
    if request.method != "POST":
        return JsonResponse({'ok': False, 'error': 'POST only'}, status=405)
    try:
        data = json.loads(request.body.decode('utf-8'))
        kind = data.get('type')
        obj_id = int(data.get('id'))
    except Exception:
        return JsonResponse({'ok': False, 'error': 'Bad JSON'}, status=400)

    if kind == "photo":
        FavoritePhoto.objects.filter(user=request.user, photo_id=obj_id).delete()
        return JsonResponse({'ok': True, 'status': 'removed'})
    elif kind == "album":
        FavoriteAlbum.objects.filter(user=request.user, album_id=obj_id).delete()
        return JsonResponse({'ok': True, 'status': 'removed'})
    return JsonResponse({'ok': False, 'error': 'Unknown type'}, status=400)


def photo_token_view(request, token: str):
    photo = get_object_or_404(Photo, share_token=token)
    # render same detail, but public path and without login
    return render(request, 'gallery/photo_detail.html', {
        'object': photo,
        'photo': photo,
        'favorited_users': [fp.user for fp in photo.favorited_by.select_related('user').all()],
        'is_favorited': False,
        'token_view': True,
    })


@login_required
def generate_share_token(request, pk: int):
    photo = get_object_or_404(Photo, pk=pk)
    if photo.author != request.user and not request.user.is_staff:
        return HttpResponseForbidden("Недостаточно прав")

    if photo.share_token:
        messages.info(request, "Ссылка уже была сгенерирована ранее.")
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'ok': True, 'already': True, 'link': request.build_absolute_uri(reverse('photo_by_token', args=[photo.share_token]))})
        return redirect('gallery:photo_detail', pk=photo.pk)

    token = secrets.token_urlsafe(16)
    photo.share_token = token
    photo.save(update_fields=['share_token'])
    link = request.build_absolute_uri(reverse('photo_by_token', args=[token]))

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'ok': True, 'link': link})

    messages.success(request, "Ссылка доступа сгенерирована.")
    return redirect('gallery:photo_detail', pk=photo.pk)
