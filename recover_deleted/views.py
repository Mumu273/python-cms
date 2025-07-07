from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from project.models import Project, ProjectCategory
from menu.models import *
from component.models import *
from content.models import *
from django.http import HttpResponse, HttpResponseBadRequest

def recover_deleted(request, model_name, obj_id):
    if model_name.lower() == "project":
        project = Project.objects.filter(id=obj_id).first()
        project.is_active = True
        project.save()
        return redirect('project_list')
    else:
        messages.error(request, "There was an error with your request.")