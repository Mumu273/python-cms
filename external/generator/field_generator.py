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

def generate_dynamic_form(component_property, initial_data=None):
    fields = {}

    for prop in component_property:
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

            # Add extra fields for image
            if field_type == "image":
                fields[f"{field_name}_title"] = forms.CharField(
                    label="Image Title",
                    required=False,
                    initial=initial_data.get(f"{field_name}_title") if initial_data else None
                )
                fields[f"{field_name}_alt_text"] = forms.CharField(
                    label="Alt Text",
                    required=False,
                    initial=initial_data.get(f"{field_name}_alt_text") if initial_data else None
                )

    return type("DynamicComponentForm", (forms.Form,), fields)



