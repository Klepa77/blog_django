from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

from articles.models import *


def comment_create(request, post_pk):
    post_data = Post.objects.get(pk=post_pk)
    body = request.POST.get('body')
    parent_id = request.POST.get('parent')

    if request.method == 'POST':
        instance = Comment()
        instance.user = request.user
        instance.post = post_data
        instance.body = body
        if parent_id:
            main_comment = Comment.objects.get(pk=parent_id)
            instance.parent = main_comment
        instance.save()
    return redirect('articles:post', pk=post_pk)


@login_required(login_url='/users/sign_in')
def comment_delete(request, comment_pk):
    comment = Comment.objects.get(pk=comment_pk)
    if comment.user != request.user:
        return redirect('users:forbidden')

    if request.method == "POST":
        comment.delete()
    return redirect('articles:post', pk=comment.post.pk)


def comment_likes(request, pk):
    comment = Comment.objects.get(pk=pk)
    if request.user not in comment.likes.all():
        comment.likes.add(request.user)
        comment.dislikes.remove(request.user)
    else:
        comment.likes.remove(request.user)
    return redirect('articles:post', pk=comment.post.pk)


def comment_dislikes(request, pk):
    comment = Comment.objects.get(pk=pk)
    if request.user not in comment.dislikes.all():
        comment.dislikes.add(request.user)
        comment.likes.remove(request.user)
    else:
        comment.dislikes.remove(request.user)
    return redirect('articles:post', pk=comment.post.pk)
