from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from config import views

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('monitors/', include('monitors.urls')),
    path('incidents/', include('incidents.urls')),
    path('status-pages/',include('status_pages.urls')),
    path('maintenance/', include('maintenance.urls'))
]

if settings.DEBUG:
    urlpatterns += static(prefix=settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
