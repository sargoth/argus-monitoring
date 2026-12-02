from django.urls import path, include

from maintenance import views

app_name = 'maintenance_windows'

urlpatterns = [
    path('', views.MaintenanceWindowListView.as_view(), name='list_maintenance_windows'),
    path('create/', views.MaintenanceWindowCreateView.as_view(), name='create_maintenance_window'),
    path('<int:pk>/', include([
        path('', views.MaintenanceWindowDetailView.as_view(), name='detail_maintenance_window'),
        path('edit/', views.MaintenanceWindowUpdateView.as_view(), name='edit_maintenance_window'),
        path('delete/', views.MaintenanceWindowDeleteView.as_view(), name='delete_maintenance_window')
    ]))
]
