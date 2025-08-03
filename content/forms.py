from django import forms
from content.models import ContentData
from component.models import ComponentMapping
from external.exclude import exclude_list

from django import forms

FIELD_TYPE_MAPPING = {
    "text": forms.CharField,
    "number": forms.IntegerField,
    "textarea": forms.CharField,
    "textbox": forms.CharField,
    "image": forms.ImageField,
    "url": forms.URLField,
    "boolean": forms.BooleanField,
    "date": forms.DateField,
    "email": forms.EmailField,
}

def generate_dynamic_form(component_mapping: ComponentMapping, initial_data=None):
    fields = {}

    for prop in component_mapping.component_properties:
        field_name = prop.get("field_name")
        field_type = prop.get("field_type")

        form_field_class = FIELD_TYPE_MAPPING.get(field_type)
        if form_field_class:
            kwargs = {
                "label": field_name.capitalize(),
                "required": False,
                "initial": initial_data.get(field_name) if initial_data else None
            }

            if field_type in ["textarea", "textbox"]:
                kwargs["widget"] = forms.Textarea()

            fields[field_name] = form_field_class(**kwargs)

    return type("DynamicComponentForm", (forms.Form,), fields)




class ContentDataForm(forms.ModelForm):
    class Meta:
        model = ContentData
        exclude = exclude_list
