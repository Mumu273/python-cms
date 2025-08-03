from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from project.models import Project, ProjectCategory
from menu.models import *
from component.models import *
from content.models import *
from django.http import HttpResponse, HttpResponseBadRequest

@login_required
def recover_deleted(request, model_name, obj_id):
    referrer = request.META.get('HTTP_REFERER')

    if model_name == "project":
        obj = Project.objects.filter(id=obj_id).first()
        if obj:
            obj.is_active = True
            obj.save()
            return redirect('project_list')
        else:
            messages.error(request, "Project not found.")
            return redirect(referrer) if referrer else HttpResponseBadRequest("Invalid request.")

    elif model_name == "ProjectCategory":
        obj = ProjectCategory.objects.filter(id=obj_id).first()
        if obj:
            obj.is_active = True
            obj.save()
            return redirect('project_category_list')
        else:
            messages.error(request, "Project category not found.")
            return redirect(referrer) if referrer else HttpResponseBadRequest("Invalid request.")

    elif model_name == "Menu":
        obj = Menu.objects.filter(id=obj_id).first()
        if obj:
            obj.is_active = True
            obj.save()
            return redirect('menu_list', project_id=obj.project.id)
        else:
            messages.error(request, "Menu not found.")
            return redirect(referrer) if referrer else HttpResponseBadRequest("Invalid request.")

    elif model_name == "Component":
        obj = ComponentMapping.objects.filter(id=obj_id).first()
        if obj:
            obj.is_active = True
            obj.save()
            return redirect('component_mapping_list')
        else:
            messages.error(request, "Component not found.")
            return redirect(referrer) if referrer else HttpResponseBadRequest("Invalid request.")

    elif model_name == "Content":
        obj = ContentData.objects.filter(id=obj_id).first()
        if obj:
            obj.is_active = True
            obj.save()
            return redirect('content_data_list', menu_id=obj.menu.id)
        else:
            messages.error(request, "Content not found.")
            return redirect(referrer) if referrer else HttpResponseBadRequest("Invalid request.")

    else:
        messages.error(request, "Invalid model type.")
        return redirect(referrer) if referrer else HttpResponseBadRequest("Invalid request.")