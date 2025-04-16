from django import forms
from content.models import ContentData
from component.models import ComponentMapping
from external.exclude import exclude_list

FIELD_TYPE_MAPPING = {
    "Text": forms.CharField,
    "Number": forms.IntegerField,
    "Textarea": forms.CharField,
    "Image": forms.ImageField,
    "URL" : forms.URLField,
    "Yes/No": forms.BooleanField,
    "Date": forms.DateField,
    "Email": forms.EmailField
    # Add more field types as needed
}

def generate_dynamic_form(component_mapping: ComponentMapping):
    class DynamicComponentForm(forms.Form):
        pass

    for prop in component_mapping.component_properties:
        field_name = prop.get("field_name")
        field_type = prop.get("field_type")

        form_field_class = FIELD_TYPE_MAPPING.get(field_type)
        if form_field_class:
            kwargs = {"label": field_name.capitalize(), "required": False}
            if field_type == "TextField":
                kwargs["widget"] = forms.Textarea
            setattr(DynamicComponentForm, field_name, form_field_class(**kwargs))

    return DynamicComponentForm()


class ContentDataForm(forms.ModelForm):
    class Meta:
        model = ContentData
        exclude = exclude_list
