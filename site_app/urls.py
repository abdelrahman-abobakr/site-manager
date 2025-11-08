# site_app/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SiteViewSet, RequestViewSet, SiteUploadView

router = DefaultRouter()

router.register(r'sites', SiteViewSet, basename='site')
router.register(r'requests', RequestViewSet, basename='request')

urlpatterns = [
    path('sites/upload/', SiteUploadView.as_view(), name='site-upload'),
    path('', include(router.urls)),

]
