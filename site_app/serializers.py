from rest_framework import serializers
from .models import Site, Request

class SiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Site
        fields = '__all__'


class RequestSerializer(serializers.ModelSerializer):
    siteName = serializers.CharField(source='site.siteName', read_only=True)

    class Meta:
        model = Request
        fields = ['requestNo', 'site', 'siteName', 'requestDetails']
