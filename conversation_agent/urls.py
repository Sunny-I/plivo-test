from django.urls import path
from . import views

app_name = 'conversation_agent'

urlpatterns = [
    path('', views.conversation_home, name='home'),
    path('analyze/', views.analyze_conversation, name='analyze'),
]
