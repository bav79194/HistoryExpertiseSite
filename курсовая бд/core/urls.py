from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView, LoginView, EstimateView,
    AreaViewSet, WorkTypeViewSet, AreaTypeViewSet, ApplicationViewSet,
    ExpertViewSet, ScientificProjectViewSet, MuseumExhibitViewSet, ContactViewSet
)

router = DefaultRouter()
router.register(r'areas', AreaViewSet)
router.register(r'work-types', WorkTypeViewSet)
router.register(r'area-types', AreaTypeViewSet)
router.register(r'applications', ApplicationViewSet, basename='applications')
router.register(r'experts', ExpertViewSet)
router.register(r'scientific-projects', ScientificProjectViewSet)
router.register(r'museum-exhibits', MuseumExhibitViewSet)
router.register(r'contacts', ContactViewSet)

urlpatterns = [
    path('estimate/', EstimateView.as_view()),
    path('auth/register/', RegisterView.as_view()),
    path('auth/login/', LoginView.as_view()),
    path('auth/token/refresh/', TokenRefreshView.as_view()),
    path('', include(router.urls)),
]
