from django.urls import path
from .views_front import *

urlpatterns = [
    path('', home),
    path('about/', about_page, name='about_page'),
    path('science/', science_page, name='science_page'),
    path('map/', map_page),
    path('login/', login_page),
    path('register/', register_page),
    path('profile/', profile_page),
    path('contacts/', contacts_page),

    path(
        'applications/create/',
        application_create_page
    ),
]
