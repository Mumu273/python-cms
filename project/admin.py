from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from .models import Project


admin.site.register(Project)
