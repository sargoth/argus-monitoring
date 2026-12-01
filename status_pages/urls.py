from django.urls import path, include

from status_pages import views

app_name = 'status_pages'

urlpatterns = [
    path('', views.StatusPageListView.as_view(), name='list_status_pages'),
    path('create/', views.StatusPageCreateView.as_view(), name='create_status_page'),
    path('public/<slug:slug>/', views.PublicStatusPageDetailView.as_view(), name='public_status_page'),
    path('<int:pk>/', include([
        path('', views.StatusPageDetailView.as_view(), name='detail_status_page'),
        path('edit/', views.StatusPageUpdateView.as_view(), name='edit_status_page'),
        path('delete/', views.StatusPageDeleteView.as_view(), name='delete_status_page')
    ]))
]
