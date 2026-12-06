from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('note/<int:note_id>/', views.detail, name='detail'),
    path('search/', views.search, name='search'),
    path('signup/', views.signup, name='signup'),
    path('note/new/', views.create, name='create'),
]