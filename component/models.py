from django.db import models
from abstract.base_model import BaseModel
from external.enums import ComponentEnum
from project.models import Project

# Create your models here.

class ComponentMapping(BaseModel):
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, blank=True, null=True)
    component_name = models.CharField(max_length=255)
    component_property_single = models.JSONField(blank=True, null=True)
    component_property_group = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.component_name if self.component_name else ""

    class Meta:
        db_table = 'component_mapping'
        ordering = ['component_name']
        verbose_name = 'component mapping'

