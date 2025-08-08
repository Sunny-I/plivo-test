from django.urls import path
from . import views

app_name = 'image_agent'

urlpatterns = [
    path('', views.image_home, name='home'),
    path('analyze/', views.analyze_image, name='analyze'),
]
