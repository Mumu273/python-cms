from django.shortcuts import render

from rest_framework.viewsets import ReadOnlyModelViewSet

from external.swagger.swagger_query_params import set_query_params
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
    lookup_field = 'id'

    def get_queryset(self):
        queryset = self.model_class.objects.all()
        return queryset


    def get_serializer_class(self):
        serializer_class = ProjectSerializer
        return serializer_class

    @extend_schema(
        parameters=set_query_params(
            'list', [
                {"name": 'project_code', 'description': 'Enter project code'}
            ])
    )

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        obj = queryset.filter(project_code=request.query_params.get('project_code')).first()
        serializer_class = self.get_serializer_class()

        if obj:
            data = {
                obj.project_code: serializer_class(obj, many=False, context={'request': self.request}).data
            }
        else:
            data = {}
        return Response(data, status=status.HTTP_200_OK)

