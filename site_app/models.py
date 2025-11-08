from django.db import models

# Create your models here.
class Site(models.Model):
    siteName = models.CharField(max_length=20, unique=True)
    region = models.CharField(max_length=50)
    latitude = models.FloatField()
    longitude = models.FloatField()
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.siteName

class Request(models.Model):
    requestNo = models.AutoField(primary_key=True)
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name='requests')
    requestDetails = models.TextField()

    def __str__(self):
        return f"Request {self.requestNo} for {self.site.siteName}"