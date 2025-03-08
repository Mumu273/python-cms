from django.db import models
from abstract.base_model import BaseModel
from external.enums import Enum

# Create your models here.

class Component(BaseModel):
    component_name = models.CharField(max_length=255, blank=True, null=True)
    component_properties = models.JSONField(default=dict)

    def __str__(self):
        return self.component_name

    class Meta:
        db_table = 'component'
        ordering = ['component_name']
        verbose_name = 'component'

