from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('articles/',include(('articles.urls','articles'),namespace='articles')),
    path('users/',include(('users.urls','users'),namespace='users')),
    path('accounts/',include('allauth.urls')),
    path('moderator/',include(('moderator.urls','moderator'),namespace='moderator')),
]
urlpatterns+= static(settings.STATIC_URL,document_root=settings.STATIC_ROOT)
urlpatterns+= static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)

