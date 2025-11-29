"""
URL configuration for auction_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
# KEY UPDATE: We added register_view, login_view, and logout_view to this line
# Update the import line to include create_auction_view
from django.conf import settings  # <--- NEW
from django.conf.urls.static import static
from api.views import auction_list_view, place_bid_view, register_view, login_view, logout_view, create_auction_view,profile_view, checkout_view  
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    

    # Frontend Pages
    path('', auction_list_view, name='auction-list'), # Homepage
    path('bid/<int:auction_id>/', place_bid_view, name='place-bid'),

    # --- NEW AUTHENTICATION PATHS ---
    path('register/', register_view, name='register'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    

    path('create-auction/', create_auction_view, name='create-auction'),
    path('profile/', profile_view, name='profile'),

    path('checkout/<int:auction_id>/', checkout_view, name='checkout'),
    
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)