from .models import Post


def moderation(request):
    user = getattr(request, 'user', None)
    if user is not None and user.is_authenticated() and user.is_staff:
        return {'pending_posts_count': Post.objects.pending().count()}

    return {}
