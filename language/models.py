from django.db import models
from abstract.base_model import BaseModel

class Language(BaseModel):
    name = models.CharField(max_length=100, blank=True, null=True)
    flag = models.ImageField(upload_to="language/flag/", blank=True, null=True)
    code = models.CharField(max_length=50)
    locale = models.CharField(max_length=50)
    is_right_direction = models.BooleanField(default=False)
    is_default = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.locale if self.locale else ''} - {self.name if self.name else ''}"

    def save(self, *args, **kwargs):
        if self.is_default:
            # Set all others to False
            Language.objects.filter(is_default=True).exclude(id=self.id).update(is_default=False)
        super().save(*args, **kwargs)

    class Meta:
        db_table = "language"
        verbose_name = "Language"
        verbose_name_plural = "Languages"
        ordering = ["name"]