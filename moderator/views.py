import datetime

from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import user_passes_test
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from articles import moderator_stub
from articles.emails import send_moderation_result
from articles.models import Post, Category, Comment
from users.models import Profile


# Create your views here.
def is_moderator(user):
    return user.is_authenticated and user.is_staff


def _back(request):
    next_url = request.POST.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={
        request.get_host()}):
        return redirect(next_url)
    return redirect('articles:moderation')


@require_POST
@user_passes_test(is_moderator, login_url='users:sign_in')
def moderation_approve(request, pk):
    post_data = get_object_or_404(Post, pk=pk)
    post_data.status = Post.Status.PUBLISHED
    post_data.moderation_note = ""
    post_data.moderated_by = request.user
    post_data.moderated_at = timezone.now()
    post_data.save(update_fields=['moderation_note', 'moderated_by',
                                  'moderated_at', 'status'])
    send_moderation_result(request, post_data)
    messages.success(request, f'{post_data.title} опубликован')
    return _back(request)


@require_POST
@user_passes_test(is_moderator, login_url='users:sign_in')
def moderation_reject(request, pk):
    post_data = get_object_or_404(Post, pk=pk)
    note = request.POST.get('note', '').strip()
    if not note:
        messages.error(request, 'Укажите причину отказа')
        return _back(request)

    post_data.status = Post.Status.REJECTED
    post_data.moderation_note = note
    post_data.moderated_by = request.user
    post_data.moderated_at = timezone.now()
    post_data.save(update_fields=['moderation_note', 'moderated_by',
                                  'moderated_at', 'status'])
    send_moderation_result(request, post_data)
    messages.success(request, f'{post_data.title} отклонен')
    return _back(request)


MODERATOR_TABS = [
    ('overview', 'Обзор'),
    ('queue', 'Очередь'),
    ('history', 'История'),
    ('comments', 'Комментарии'),
    ('users', 'Пользователи'),
    ('reports', 'Жалобы'),

]
STUB_TABS = {'reports'}
WEEKDAYS = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']
REJECT_REASONS = ['Мало текста', 'Реклама', 'Дубликат', 'Не по теме',
                  'Оформление']


def _overview_context(moderator):
    now = timezone.now()
    week_ago = now - datetime.timedelta(days=7)
    pending = Post.objects.pending()

    my_week = Post.objects.filter(moderated_by=moderator,
                                  moderated_at__gte=week_ago)
    oldest = pending.order_by('date_created').values_list('date_created',
                                                          flat=True).first()
    stats = {
        'pending': pending.count(),
        'approved_week': my_week.filter(status=Post.Status.PUBLISHED).count(),
        'rejected_week': my_week.filter(status=Post.Status.REJECTED).count(),
        'oldest_pending': oldest,
        'new_users_week': User.objects.filter(
            date_joined__gte=week_ago).count(),
    }

    today = timezone.localdate()
    first_day = today - datetime.timedelta(days=6)
    rows = (my_week.filter(moderated_at__date__gte=first_day)
    .annotate(day=TruncDate('moderated_at'))
    .values('day')
    .annotate(
        approved=Count('pk', filter=Q(status=Post.Status.PUBLISHED)),
        rejected=Count('pk', filter=Q(status=Post.Status.REJECTED)),
    ))

    by_day = {r['day']: r for r in rows}
    peak = max([r['approved'] + r['rejected'] for r in by_day.values()] or [
        0]) or 1
    week_chart = []
    for i in range(7):
        d = first_day + datetime.timedelta(days=i)
        approved = by_day.get(d, {}).get('approved', 0)
        rejected = by_day.get(d, {}).get('rejected', 0)
        week_chart.append({
            'day': WEEKDAYS[d.weekday()],
            'date': d,
            'is_today': d == today,
            'approved': approved,
            'rejected': rejected,
            'approved_pct': round(approved / peak * 100),
            'rejected_pct': round(rejected / peak * 100),
        })

    return {
        'stats': stats,
        'week_chart': week_chart,
        'chart_empty': not by_day,
        'waiting_longest': pending.select_related('author', ).order_by(
            'date_created')[:3],
        'recent_decisions': (
            Post.objects.exclude(status=Post.Status.PENDING)
            .filter(moderated_at__isnull=False)
            .select_related('moderated_by')
            .order_by('-moderated_at')[:4])
    }


def _queue_context(request):
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    order = request.GET.get('order', '')

    posts = Post.objects.pending().select_related('author', 'category')
    posts = posts.filter(title__icontains=q) if q else posts
    posts = posts.filter(category=category) if category else posts

    posts = posts.order_by(
        '-date_created' if order == 'new' else 'date_created')

    return {
        'queue': Paginator(posts, 10).get_page(request.GET.get('page')),
        'categories': Category.objects.all(),
        'reject_reasons': REJECT_REASONS,
        'filters': {
            'q': q,
            'category': category,
            'order': order,
        }
    }


def _history_context(request):
    status = request.GET.get('status', '')
    posts = (Post.objects.exclude(status=Post.Status.PENDING)
             .filter(moderated_at__isnull=False)
             .select_related('moderated_by', 'author')
             .order_by('-moderated_at')
             )
    if status in (Post.Status.PUBLISHED, Post.Status.REJECTED):
        posts = posts.filter(status=status)
    return {
        'history': Paginator(posts, 10).get_page(request.GET.get('page')),
        'history_filter': status,
        'reject_reasons': REJECT_REASONS,
    }


def _users_context(request):
    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')
    users = (User.objects.select_related('profile')
             .annotate(posts_count=Count('post', distinct=True),
                       rejected_count=Count('post', distinct=True, filter=Q(
                           post__status=Post.Status.REJECTED)))
             .order_by('-date_joined'))
    if q:
        users = users.filter(Q(username__icontains=q) | Q(email__icontains=q))
    if status == 'trusted':
        users = users.filter(profile__is_trusted=True)
    elif status == 'blocked':
        users = users.filter(is_active=False)
    elif status == 'new':
        users = users.filter(date_joined__gte=timezone.now()
                                              - datetime.timedelta(days=7))
    return {
        'users': Paginator(users, 10).get_page(request.GET.get('page')),
        'filters': {'q': q, 'status': status}
    }


def comments_context(request):
    comments = (Comment.objects.select_related('user', 'post')
                .annotate(likes_count=Count('likes', distinct=True),
                          dislikes_count=Count('dislikes', distinct=True), )
                .order_by('-dislikes_count', '-date_created')
                )
    return {
        'comments': Paginator(comments, 10).get_page(request.GET.get('page')),
    }


def is_moderator(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_moderator, login_url='users:sign_in')
def moderator_dashboard(request):
    tab = request.GET.get('tab')
    if tab not in dict(MODERATOR_TABS):
        tab = 'overview'
    context = _overview_context(request.user)
    reports = moderator_stub.reports()
    counters = {
        'queue': context['stats']['pending'],
        'reports': len(reports),
    }
    context.update({
        'tab': tab,
        'tabs': [(key, title, counters.get(key)) for key, title in
                 MODERATOR_TABS],
        'is_stub': tab in STUB_TABS,
        'reports': reports
    })
    tab_context = {
        'queue': _queue_context,
        'history': _history_context,
        'comments': comments_context,
        'users': _users_context,
    }.get(tab)
    if tab_context:
        context.update(tab_context(request))

    params = request.GET.copy()
    params.pop('page', None)
    context['qs'] = params.urlencode()

    return render(request, 'dashboard.html', context)


def publish(post_data, moderator):
    post_data.status = Post.Status.PUBLISHED
    post_data.moderation_note = ''
    post_data.moderated_by = moderator
    post_data.moderated_at = timezone.now()
    post_data.save(update_fields=['moderation_note', 'status', 'moderated_by',
                                  'moderated_at'])


def reject(post_data, moderator, note):
    post_data.status = Post.Status.REJECTED
    post_data.moderation_note = note
    post_data.moderated_by = moderator
    post_data.moderated_at = timezone.now()
    post_data.save(update_fields=['moderation_note', 'status', 'moderated_by',
                                  'moderated_at'])


def moderation_bulk(request):
    ids = request.POST.getlist('ids')
    action = request.POST.get('action')
    note = request.POST.get('note').strip()
    posts = Post.objects.pending().filter(pk__in=ids).select_related('author')

    if not posts:
        messages.error(request, 'Не выбрано ни одного поста')
        return _back(request)
    if action == 'reject' and not note:
        messages.error(request, 'Укажите причину отклонения')
        return _back(request)
    if action not in ('approve', 'reject'):
        return _back(request)

    for post_data in posts:
        if action == 'approve':
            publish(post_data, request.user)
        else:
            reject(post_data, request.user, note)
        send_moderation_result(request, post_data)

    done = 'Опубликовано' if action == 'approve' else 'Отклонено'
    messages.success(request, f'{done}:{len(posts)}')
    return _back(request)


@user_passes_test(is_moderator, login_url='/users/sign_in')
@require_POST
def moderation_comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    comment.delete()
    messages.success(request, 'Комментарий удален')
    return _back(request)


@user_passes_test(is_moderator, login_url='/users/sign_in')
@require_POST
def moderation_user_block(request, pk):
    target = get_object_or_404(User, pk=pk)
    if target.is_staff or target == request.user:
        messages.error(request, 'Модератора заблокировать нельзя')
        return _back(request)
    target.is_active = not target.is_active
    target.save(update_fields=['is_active'])
    messages.success(request, f"{target.username}:"
                              f"{'разблокирован' if target.is_active else 'заблокирован'}")
    return _back(request)


@user_passes_test(is_moderator, login_url='/users/sign_in')
@require_POST
def moderation_user_trust(request, pk):
    target = get_object_or_404(User, pk=pk)
    profile, _ = Profile.objects.get_or_create(user=target)
    profile.is_trusted = not profile.is_trusted
    profile.save(update_fields=['is_trusted'])
    messages.success(request, f"{target.username}:"
                              f"{'Доверенный автор' if profile.is_trusted 
                              else 'Доверие снято '}")
    return _back(request)
