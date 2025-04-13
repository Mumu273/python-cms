from django.contrib import admin
from django import forms
from .models import PageContent, ComponentMapping

class DynamicRecordAdminForm(forms.ModelForm):
    class Meta:
        model = PageContent
        fields = ["menu", "component"]  # Initially only show title & component selection

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.component:
            component = self.instance.component
            component_fields = component.component_properties  # Get properties from JSONField

            # Dynamically add fields
            for field_name, field_type in component_fields.items():
                if field_type == "char":
                    self.fields[field_name] = forms.CharField(required=False)
                elif field_type == "int":
                    self.fields[field_name] = forms.IntegerField(required=False)
                elif field_type == "boolean":
                    self.fields[field_name] = forms.BooleanField(required=False)
                # Add more field types as needed

    def clean(self):
        cleaned_data = super().clean()
        dynamic_data = {}

        # Save dynamically generated field values into dynamic_data JSONField
        if self.instance and self.instance.component:
            component_fields = self.instance.component.component_properties

            for field_name in component_fields.keys():
                dynamic_data[field_name] = cleaned_data.get(field_name)

            cleaned_data["dynamic_data"] = dynamic_data  # Store in JSONField

        return cleaned_data

class PageContentAdmin(admin.ModelAdmin):
    form = DynamicRecordAdminForm

admin.site.register(PageContent, PageContentAdmin)
