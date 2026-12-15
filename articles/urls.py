from django.urls import path
from . import views


urlpatterns=[
    path('',views.home,name='home'),
    path('post/<int:pk>',views.post,name='post'),
    path('post_create/',views.post_create,name='post_create'),
    path('post_edit/<int:pk>',views.post_edit,name='post_edit'),
    path('post_delete/<int:pk>',views.post_delete,name='post_delete'),
    path('comment_create/<int:post_pk>',views.comment_create,
         name='comment_create'),
    path('comment_delete/<int:comment_pk>',views.comment_delete,
         name='comment_delete'),
    path('likes/<int:pk>',views.like,name='likes'),
    path('dislikes/<int:pk>',views.dislike,name='dislikes'),
    path('comment_likes/<int:pk>',views.comment_likes,name='comment_likes'),
    path('comment_dislikes/<int:pk>',views.comment_dislikes,name='comment_dislikes'),
    path('fetch_tags/',views.fetch_tags,name='fetch_tags'),
    path('favorite/<int:pk>',views.favorite,name='favorite'),
    path('hide_this_author/<int:pk>',views.hide_this_author,name='hide_this_author'),
    path('show_hidden_authors/',views.show_hidden_authors,name='show_hidden_authors'),
    path('moderation/',views.moderation,name='moderation'),
    path('moderation/<int:pk>/approve',views.moderation_approve,
         name='moderation_approve'),
    path('moderation/<int:pk>/reject',views.moderation_reject,
         name='moderation_reject'),
    path('moderator/',views.moderator_dashboard,name='moderator_dashboard'),
    path('moderation/bulk',views.moderation_bulk,name='moderation_bulk'),





]