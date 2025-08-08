from django.urls import path
from . import views
from .views_extra import schedule_delete
app_name='chat'
urlpatterns = [path('', views.landing, name='landing'), path('inbox/', views.inbox, name='inbox'), path('thread/<int:thread_id>/', views.thread_view, name='thread'), path('create_private/<int:other_id>/', views.create_private, name='create_private'), path('create_group/', views.create_group, name='create_group'), path('profile/', views.profile_settings, name='profile'), path('block/<int:user_id>/', views.block_user, name='block'), path('upload/', views.upload_media, name='upload_media'), path('signup/', views.signup, name='signup'), path('api/schedule_delete/', schedule_delete, name='schedule_delete'),]
