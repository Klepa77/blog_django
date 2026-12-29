from django.urls import path

from moderator import views

urlpatterns = [
    path('moderation/<int:pk>/approve', views.moderation_approve,
         name='moderation_approve'),
    path('moderation/<int:pk>/reject', views.moderation_reject,
         name='moderation_reject'),
    path('moderator/', views.moderator_dashboard, name='moderator_dashboard'),
    path('moderator/bulk', views.moderation_bulk, name='moderation_bulk'),
    path('moderator/comment/<int:pk>/delete', views.moderation_comment_delete,
         name='moderation_comment_delete'),
    path('moderator/user/<int:pk>/block', views.moderation_user_block,
         name='moderation_user_block'),
    path('moderator/user/<int:pk>/trust',views.moderation_user_trust,
         name='moderation_user_trust'),

]
