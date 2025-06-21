from django.db import models
from abstract.base_model import BaseModel
from external.enums import ComponentEnum

# Create your models here.

class ComponentMapping(BaseModel):
    component_name = models.CharField(max_length=255, blank=True, null=True, choices=ComponentEnum.choices())
    component_property_single = models.JSONField(blank=True, null=True)
    component_property_group = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.component_name

    class Meta:
        db_table = 'component_mapping'
        ordering = ['component_name']
        verbose_name = 'component mapping'

