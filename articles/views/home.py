from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from articles.models import *
from django.http import JsonResponse


def fetch_tags(request):
    search = request.GET.get('search')
    tags = Tag.objects.filter(name__icontains=search)
    tags = list(tags.values_list('name', flat=True)) if search else []
    return JsonResponse({'tags': tags, 'count': len(tags)})


@login_required(login_url='/users/sign_in')
def favorite(request, pk):
    article = Post.objects.get(pk=pk)
    favorite_post, created = Favorite.objects.get_or_create(user=request.user,
                                                            post=article)
    if not created:
        favorite_post.delete()

    return redirect('articles:post', pk=pk)


@login_required(login_url='/users/sign_in')
def hide_this_author(request, pk, ):
    author = get_object_or_404(User, id=pk)
    if request.user == author:
        return JsonResponse({'error': 'you cannot hide yourself'})
    obj, created = HiddenAuthor.objects.get_or_create(author=author,
                                                      user=request.user)
    if not created:
        obj.delete()
    return redirect('articles:home')


@login_required(login_url='/users/sign_in')
def show_hidden_authors(request):
    hidden_authors = HiddenAuthor.objects.filter(user=request.user)
    return render(request, 'hidden_authors.html',
                  {'hidden_authors': hidden_authors}, )
