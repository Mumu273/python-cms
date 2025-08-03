from django.shortcuts import render
from project.models import Project, ProjectCategory
from component.models import ComponentMapping


def sidebar_view(request):
    projects = Project.objects.filter(is_active=True)
    categories = ProjectCategory.objects.filter(is_active=True)
    component_mapping = ComponentMapping.objects.filter(is_active=True)
    context = {
        "projects": projects,
        "categories": categories,
        "component_mapping": component_mapping
    }
    return render(request, "partials/sidebar.html", context)
