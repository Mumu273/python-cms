from django.db import models
from abstract.base_model import BaseModel
from component.models import ComponentMapping
from menu.models import Menu
from language.models import Language


class ContentData(BaseModel):
    component = models.ForeignKey(ComponentMapping, on_delete=models.CASCADE, blank=True, null=True)
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, blank=True, null=True)
    lang = models.ForeignKey(Language, on_delete=models.CASCADE, blank=True, null=True)
    data_single = models.JSONField(blank=True, null=True)
    data_group = models.JSONField(blank=True, null=True)
    is_published = models.BooleanField(default=True)

    def __str__(self):
        return (f"Data for the {self.component.component_name if self.component.component_name else 'unknown component'} "
                f"of {self.menu.menu_title if self.menu.menu_title else 'unknown menu'}")

    class Meta:
        db_table = 'content_data'
        ordering = ['component']
        verbose_name = 'content data'
