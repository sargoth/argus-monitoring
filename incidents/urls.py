from django.urls import path

from incidents import views

app_name = 'incidents'

urlpatterns = [
    path('', views.IncidentListView.as_view(), name='list_incidents'),
    path('<int:pk>/', views.IncidentDetailView.as_view(), name='detail_incident')
]
