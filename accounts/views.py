from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from gallery.models import Album, Photo
from .forms import RegisterForm

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.save()
            messages.success(request, "Регистрация успешна! Войдите с вашими данными.")
            return redirect("accounts:login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})

@login_required
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    is_owner = request.user == profile_user

    public_albums = Album.objects.filter(author=profile_user, is_public=True).order_by("-created_at")
    public_photos_wo_album = Photo.objects.filter(author=profile_user, album__isnull=True, is_public=True).order_by("-created_at")

    private_albums = Album.objects.filter(author=profile_user, is_public=False).order_by("-created_at") if is_owner else []
    private_photos_wo_album = Photo.objects.filter(author=profile_user, album__isnull=True, is_public=False).order_by("-created_at") if is_owner else []

    return render(request, "accounts/profile.html", {
        "profile_user": profile_user,
        "is_owner": is_owner,
        "public_albums": public_albums,
        "public_photos_wo_album": public_photos_wo_album,
        "private_albums": private_albums,
        "private_photos_wo_album": private_photos_wo_album,
    })
