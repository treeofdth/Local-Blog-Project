from django.urls import path
from . import views

urlpatterns = [
    path('', views.post_list, name='post_list'),
    path('register/', views.register, name='register'),
    path('create/', views.post_create, name='post_create'),
    path('stories/new/', views.story_create, name='story_create'),
    path('stories/<int:id>/delete/', views.story_delete, name='story_delete'),
    path('<int:id>/', views.post_detail, name='post_detail'),
    path('<int:id>/edit/', views.post_edit, name='post_edit'),
    path('<int:id>/delete', views.post_delete, name='post_delete'),
    path('<int:id>/like/', views.like_post, name='like_post'),
    path('comments/<int:id>/delete/', views.comment_delete, name='comment_delete'),

]