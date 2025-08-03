from django.db import models
from abstract.base_model import BaseModel

# Create your models here.

class ProjectCategory(BaseModel):
    category_name = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField()

    def __str__(self):
        return self.category_name

    db_table = 'project_category'
    verbose_name = 'Project Category'
    verbose_name_plural = 'Project Category'
    ordering = ['category_type']


class Project(BaseModel):
    category = models.ForeignKey(ProjectCategory, on_delete=models.CASCADE, blank=True, null=True)
    full_name = models.CharField(max_length=255, blank=True, null=True)
    domain = models.CharField(max_length=255, blank=True, null=True, unique=True)
    project_code = models.CharField(max_length=255, blank=True, null=True)
    icon = models.ImageField(upload_to="project/image/", blank=True, null=True)
    api_key = models.CharField(max_length=200, default='DEFAULT_KEY')
    secret_key = models.CharField(max_length=200, default='DEFAULT_KEY')

    def __str__(self):
        return self.full_name

    class Meta:
        db_table = 'project'
        verbose_name = 'Project'
        verbose_name_plural = 'Projects'
        ordering = ['full_name']
