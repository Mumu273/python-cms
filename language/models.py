from django.db import models
from abstract.base_model import BaseModel

class Language(BaseModel):
    name = models.CharField(max_length=100, blank=True, null=True)
    flag = models.ImageField(upload_to="language/flag/", blank=True, null=True)
    code = models.CharField(max_length=50)
    locale = models.CharField(max_length=50)
    is_right_direction = models.BooleanField
    id_default = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.locale if self.locale else ""} - {self.name if self.name else ""}"
