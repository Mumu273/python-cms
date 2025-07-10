from django.shortcuts import render

from rest_framework.viewsets import ReadOnlyModelViewSet
from project.models import Project
from .serializers import ProjectSerializer
from rest_framework import status
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from authentication.auth_backend import ProjectJWTAuthentication
from external.permissions.projectpermission import IsProjectAuthenticated

@extend_schema(tags=['Project'])
class ProjectAPIView(ReadOnlyModelViewSet):
    model_class = Project
    queryset = model_class.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsProjectAuthenticated]
    authentication_classes = [ProjectJWTAuthentication]
    lookup_field = 'id'

    def get_queryset(self):
        queryset = self.model_class.objects.all()
        return queryset


    def get_serializer_class(self):
        serializer_class = ProjectSerializer
        return serializer_class

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        obj = queryset.filter(project_code__icontains=kwargs['project_code']).first()
        serializer_class = self.get_serializer_class()
        data = {
            kwargs['project_code']: serializer_class(obj, many=False, context={'request': self.request}).data
        }
        return Response(data, status=status.HTTP_200_OK)

