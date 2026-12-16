from django .urls import path

from moderator import views

urlpatterns = [
path('moderation/<int:pk>/approve',views.moderation_approve,
         name='moderation_approve'),
    path('moderation/<int:pk>/reject',views.moderation_reject,
         name='moderation_reject'),
    path('moderator/',views.moderator_dashboard,name='moderator_dashboard'),
    path('moderation/bulk',views.moderation_bulk,name='moderation_bulk'),

]