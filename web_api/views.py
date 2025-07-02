from django.shortcuts import render

from rest_framework.viewsets import ReadOnlyModelViewSet
from project.models import Project
from .serializers import ProjectSerializer
from rest_framework import status
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

@extend_schema(tags=['Project'])
class ProjectAPIView(ReadOnlyModelViewSet):
    model_class = Project
    queryset = model_class.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    lookup_field = 'id'

    def get_queryset(self, project_code):
        queryset = self.model_class.objects.all()
        for obj in queryset:
            if obj.project_code == project_code:
                return obj
        return None


    def get_serializer_class(self):
        serializer_class = ProjectSerializer
        return serializer_class

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset(project_code=kwargs['project_code'])
        serializer_class = self.get_serializer_class()
        data = {
            kwargs['project_code']: serializer_class(queryset, many=False, context={'request': self.request}).data
        }
        return Response(data, status=status.HTTP_200_OK)

