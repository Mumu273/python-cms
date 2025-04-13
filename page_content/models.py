from django.db import models
from abstract.base_model import BaseModel
from menu.models import Menu
from component.models import ComponentMapping

# Create your models here.

class PageContent(BaseModel):
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, blank=True, null=True)
    component = models.ForeignKey(ComponentMapping, on_delete=models.CASCADE, blank=True, null=True)

    def __str__(self):
        return self.menu.menu_title

    class Meta:
        db_table = 'page_content'
        ordering = ['component']
        verbose_name = 'Page Content'
