from django import forms
from content.models import ContentData
from component.models import ComponentMapping
from external.exclude import exclude_list

FIELD_TYPE_MAPPING = {
    "text": forms.CharField,
    "number": forms.IntegerField,
    "textarea": forms.CharField,
    "image": forms.ImageField,
    "url" : forms.URLField,
    "boolean": forms.BooleanField,
    "date": forms.DateField,
    "email": forms.EmailField
    # Add more field types as needed
}

def generate_dynamic_form(component_mapping: ComponentMapping):
    fields = {}

    for prop in component_mapping.component_properties:
        field_name = prop.get("field_name")
        field_type = prop.get("field_type")

        form_field_class = FIELD_TYPE_MAPPING.get(field_type)
        if form_field_class:
            kwargs = {"label": field_name.capitalize(), "required": False}
            if field_type == "TextField":
                kwargs["widget"] = forms.Textarea
            fields[field_name] = form_field_class(**kwargs)

    DynamicComponentForm = type("DynamicComponentForm", (forms.Form,), fields)
    return DynamicComponentForm



class ContentDataForm(forms.ModelForm):
    class Meta:
        model = ContentData
        exclude = exclude_list
