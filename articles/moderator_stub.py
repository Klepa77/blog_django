import datetime

from django.utils import timezone


def _ago(**kw):
    return timezone.now() - datetime.timedelta(**kw)


def reports():
    return [
        {
            'pk': 1,
            'kind': 'comment',
            'target': 'Полная ерунда , автор вообще не разбирается!',
            'post': {'pk': 95, 'title': 'Пагинация в Django'},
            'reason':'Оскорбления',
            'reporter':{'username':'John'},
            'created': _ago(hours=2),
        },
        {
            'pk': 2,
            'kind': 'comment',
            'target': 'Переходите по ссылке , чтобы получить...',
            'post': {'pk': 93, 'title': 'Отличия prefetch_related от select_related'},
            'reason': 'Спам',
            'reporter': {'username': 'Alex'},
            'created': _ago(hours=6),
        },
        {
            'pk': 3,
            'kind': 'post',
            'target': 'Docker compose для Django+Postgres',
            'post': {'pk': 91, 'title': 'Docker compose для Django+Postgres'},
            'reason': 'Плагиат',
            'reporter': {'username': 'Same'},
            'created': _ago(days=1),
        },
    ]
