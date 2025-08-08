from django.urls import path
from . import views

app_name = 'document_agent'

urlpatterns = [
    path('', views.document_home, name='home'),
    path('summarize/', views.summarize_content, name='summarize'),
    path('upload/', views.upload_document, name='upload'),
]
