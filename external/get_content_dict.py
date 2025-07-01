import os
import uuid

from django.core.files.uploadedfile import InMemoryUploadedFile

from core import settings


def get_content_value(request, value):
    target_dict = {}
    if isinstance(value, InMemoryUploadedFile):
        file_obj = value
        if not file_obj.name.startswith("none"):
            file_name = f"{uuid.uuid4()}_{file_obj.name}"
            file_path = os.path.join("uploads", "content_data", file_name)

            full_path = os.path.join(settings.MEDIA_ROOT, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)

            with open(full_path, 'wb+') as destination:
                for chunk in file_obj.chunks():
                    destination.write(chunk)
            return_value = request.build_absolute_uri(settings.MEDIA_URL + file_path)
        else:
            return_value = file_obj.name
    else:
        return_value = value

    return return_value