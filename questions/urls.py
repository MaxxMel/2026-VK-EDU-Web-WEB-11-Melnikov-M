from django.urls import path

from . import views


app_name = 'questions'

urlpatterns = [
    path('', views.index, name='index'),
    path('hot/', views.hot, name='hot'),
    path('tag/<str:tag_name>/', views.tag, name='tag'),
    path('question/<int:question_id>/', views.question, name='question'),
    path('ask/', views.ask, name='ask'),
    path('ajax/question/vote/', views.vote_question, name='vote_question'),
    path('ajax/answer/vote/', views.vote_answer, name='vote_answer'),
    path('ajax/answer/correct/', views.mark_correct, name='mark_correct'),
]
