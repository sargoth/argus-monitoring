from django.urls import path

from monitors import api_views

app_name = "monitors_api"

urlpatterns = [
    path('', api_views.MonitorAPIView.as_view(), name='list_monitors'),
    path('<int:pk>/', api_views.MonitorDetailAPIView.as_view(), name='detail_monitor')
]
