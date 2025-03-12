from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project
from .form import ProjectForm


@login_required
def project_list_view(request):
    project_qs = Project.objects.all()
    context = {"projects": project_qs}
    return render(request, "projects/project_list.html", context)
    # return render(request, "dashboard/index.html", context)


@login_required
def add_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('project_list')
    else:
        form = ProjectForm()
        # full_name = request.POST.get('full_name')
        # project_code = request.POST.get('project_code')
        # icon = request.POST.get('icon')
        #
        # Project.objects.create(full_name=full_name, project_code=project_code, icon=icon)
        # return redirect('project_list')
    return render(request, 'partial/modals/add_project_modal.html', {"form": form})

















































# from django.shortcuts import render
#
# # Create your views here.
#
# from rest_framework.viewsets import ModelViewSet
# from .models import Project
# from .serializers import ProjectSerializer
# from rest_framework import permissions, status
# from drf_spectacular.utils import extend_schema
# from rest_framework.response import Response
#
# @extend_schema(tags=['Project'])
# class ProjectAPIView(ModelViewSet):
#     model_class = Project
#     queryset = model_class.objects.all()
#     serializer_class = ProjectSerializer
#     permission_classes = [permissions.IsAuthenticated]
#     lookup_field = 'id'
#
#     def get_queryset(self):
#         queryset = self.model_class.objects.all()
#         return queryset
#
#     def get_serializer_class(self):
#         serializer_class = ProjectSerializer
#         return serializer_class
#
#     def create(self, request, *args, **kwargs):
#         request_data = request.data
#         serializer_class = self.get_serializer_class()
#         serializer = serializer_class(data=request_data, many=False)
#         if serializer.is_valid(raise_exception=True):
#             serializer.save()
#             return Response({'message': 'Country added successfully.'}, status=status.HTTP_200_OK)
#         return Response({'error': 'Something went wrong.'}, status=status.HTTP_400_BAD_REQUEST)
#
#     def update(self, request, *args, **kwargs):
#         queryset = self.get_queryset()
#         obj = queryset.filter(id=kwargs['id']).first()
#         if obj:
#             serializer_class = self.get_serializer_class()
#             serializer = serializer_class(request.data, obj, many=False)
#             if serializer.is_valid(raise_exception=True):
#                 serializer.save()
#                 return Response({'message': 'Country added successfully.'}, status=status.HTTP_200_OK)
#             return Response(serializer.error_messages, status=status.HTTP_400_BAD_REQUEST)
#         return Response({'message': 'Country not found.'}, status=status.HTTP_400_BAD_REQUEST)
#
#     def list(self, request, *args, **kwargs):
#         serializer_class = self.get_serializer_class()
#         queryset = self.get_queryset()
#         return Response(serializer_class(queryset, many=True).data, status=status.HTTP_200_OK)
#
#     def retrieve(self, request, *args, **kwargs):
#         queryset = self.get_queryset()
#         print(queryset)
#         obj = queryset.filter(id=kwargs['id']).first()
#         if obj:
#             serializer_class = self.get_serializer_class()
#             return Response(serializer_class(obj, many=False).data, status=status.HTTP_200_OK)
#         return Response({'message': 'Country not found.'}, status=status.HTTP_400_BAD_REQUEST)
