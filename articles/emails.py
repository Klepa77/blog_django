from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.urls import reverse


def send_moderation_result(request, post):
    if not post.author.email:
        return
    context = {
        'post': post,
        'user': post.author,
        'link': request.build_absolute_uri(reverse('articles:post',
                                                   args=[post.id])),
    }
    send_mail(
        subject='Ваш пост опубликован'
        if post.is_published
        else 'Ваш не прошел модерацию',
        message = render_to_string('emails/moderation_result.txt', context),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[post.author.email],
        fail_silently=True,

    )
