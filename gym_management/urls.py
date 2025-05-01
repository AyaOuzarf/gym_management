from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
     # Inclure les routes de users
    path('payments/', include('apps.payments.urls')),
    path('', include('apps.users.urls')),
]
