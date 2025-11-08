import pandas as pd
from django.http import HttpResponse
from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Site, Request
from .serializers import SiteSerializer, RequestSerializer
from django_filters.rest_framework import DjangoFilterBackend


# ---------- SITE VIEWSET ----------
class SiteViewSet(viewsets.ModelViewSet):
    queryset = Site.objects.all()
    serializer_class = SiteSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['region', 'active']  

    # ---------- EXPORT TO CSV ----------
    @action(detail=False, methods=['get'])
    def export(self, request):
        export_format = request.query_params.get('format', 'csv')
        sites = self.get_queryset()
        df = pd.DataFrame(list(sites.values()))

        if export_format == 'excel':
            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = 'attachment; filename="sites.xlsx"'
            df.to_excel(response, index=False)
        else:
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="sites.csv"'
            df.to_csv(path_or_buf=response, index=False)

        return response


# ---------- SITE UPLOAD API ----------
class SiteUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            if file.name.endswith('.csv'):
                df = pd.read_csv(file)
            else:
                df = pd.read_excel(file)
        except Exception as e:
            return Response({"error": f"Invalid file: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # Validate required columns
        required_columns = {'SiteName', 'Region', 'Latitude', 'Longitude', 'Active'}
        if not required_columns.issubset(df.columns):
            return Response({"error": f"Missing columns. Required: {required_columns}"}, status=status.HTTP_400_BAD_REQUEST)

        created, errors = [], []
        for _, row in df.iterrows():
            data = {
                'siteName': row['SiteName'],
                'region': row['Region'],
                'latitude': row['Latitude'],
                'longitude': row['Longitude'],
                'active': bool(row['Active']),
            }
            serializer = SiteSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                created.append(serializer.data)
            else:
                errors.append({'site': row['SiteName'], 'errors': serializer.errors})

        return Response({
            'created_count': len(created),
            'error_count': len(errors),
            'errors': errors
        })


# ---------- REQUEST CRUD ----------
class RequestViewSet(viewsets.ModelViewSet):
    queryset = Request.objects.all()
    serializer_class = RequestSerializer
