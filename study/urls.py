from django.urls import path

from .views import (
    CardCreateView,
    CardUpdateView,
    HomeView,
    TopicCreateView,
    TopicDetailView,
    TopicListView,
    quiz_play_view,
    quiz_result_view,
    quiz_setup_view,
    statistics_view,
)

app_name = 'study'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('topics/', TopicListView.as_view(), name='topic_list'),
    path('topics/add/', TopicCreateView.as_view(), name='topic_add'),
    path('topics/<slug:slug>/', TopicDetailView.as_view(), name='topic_detail'),
    path('cards/add/', CardCreateView.as_view(), name='card_add'),
    path('cards/<int:pk>/edit/', CardUpdateView.as_view(), name='card_edit'),
    path('quiz/', quiz_setup_view, name='quiz_setup'),
    path('quiz/play/', quiz_play_view, name='quiz_play'),
    path('quiz/result/<int:pk>/', quiz_result_view, name='quiz_result'),
    path('statistics/', statistics_view, name='statistics'),
]
