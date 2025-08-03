from django.db import models

from project.models import Project
from abstract.base_model import BaseModel
from external.enums import MenuStatus
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from language.models import Language

def get_language():
    return Language.objects.filter(code="en").first().id

class Menu(BaseModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, blank=True, null=True)
    lang = models.ForeignKey(Language, on_delete=models.CASCADE, default=get_language)
    menu_title = models.CharField(max_length=255, blank=True, null=True)
    menu_slug = models.SlugField(max_length=255, unique=True, blank=True, null=True)
    is_published = models.BooleanField(default=True)
    meta_title = models.CharField(max_length=255, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)
    meta_tags = models.TextField(blank=True, null=True)


    def save(self, *args, **kwargs):
        if not self.menu_slug:  # Generate the slug if it doesn't exist
            # Customize the slug based on 'description' (e.g., using the first 10 words)
            menu_title = str(self.menu_title)
            menu_title = menu_title.lower().split()
            base_slug = f"{self.project.project_code}-" + "-".join(menu_title)   # Get a portion of the description
            menu_slug = slugify(base_slug)  # Generate the slug from that portion

            counter = 1
            while Menu.objects.filter(menu_slug=menu_slug).exclude(id=self.id).exists():
                menu_slug = f"{base_slug}-{counter}"
                counter += 1

            # Add any custom modifications if needed, e.g., converting to lowercase, removing unwanted characters
            self.menu_slug = menu_slug

        super().save(*args, **kwargs)

    def __str__(self):
        return self.menu_title

    class Meta:
        db_table = 'menu'
        ordering = ['menu_title']
        verbose_name = 'Menu'
