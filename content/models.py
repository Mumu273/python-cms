from django.db import models
from abstract.base_model import BaseModel
from component.models import ComponentMapping


class ContentData(BaseModel):
    component = models.ForeignKey(ComponentMapping, on_delete=models.CASCADE)
    data = models.JSONField()

    def __str__(self):
        return f"Data for {self.component.component_name}"

    class Meta:
        db_table = 'content_data'
        ordering = ['component']
        verbose_name = 'content data'
