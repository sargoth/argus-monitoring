from django.contrib import admin
from django.urls import path, include

from config import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('monitors/', include('monitors.urls')),
    path('incidents/', include('incidents.urls'))
]
