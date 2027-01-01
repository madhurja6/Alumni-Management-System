from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

from profiles.views import home  # adjust import if you put home() elsewhere

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
    path('accounts/', include('allauth.urls')),
    path('accounts/', include('accounts.urls')),
    path('profile/', include('profiles.urls')),
    path('directory/', include('directory.urls')),
    path('reports/', include('reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
