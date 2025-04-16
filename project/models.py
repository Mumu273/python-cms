from django.db import models
from abstract.base_model import BaseModel

# Create your models here.

class Project(BaseModel):
    full_name = models.CharField(max_length=255, blank=True, null=True)
    domain = models.CharField(max_length=255, blank=True, null=True, unique=True)
    project_code = models.CharField(max_length=255, blank=True, null=True)
    icon = models.ImageField(upload_to="project/image/", blank=True, null=True)

    def __str__(self):
        return self.full_name

    class Meta:
        db_table = 'project'
        verbose_name = 'Project'
        verbose_name_plural = 'Projects'
        ordering = ['full_name']
