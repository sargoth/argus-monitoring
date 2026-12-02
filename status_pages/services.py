from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from io import BytesIO
from uuid import uuid4

from status_pages.validators import validate_logo_size


def re_encode_logo(logo) -> SimpleUploadedFile:
    try:
        logo.seek(0)
        source = BytesIO(logo.read())

        with Image.open(source) as image:
            original_format = image.format

            if original_format in ["PNG", "WEBP"]:
                converted_image = image.convert("RGBA")
            elif original_format == "JPEG":
                converted_image = image.convert("RGB")
            else:
                raise ValidationError("Invalid file format. Only WEBP, PNG, and JPEG images are allowed.")

            raw_data = converted_image.tobytes()
            new_image = Image.frombytes(converted_image.mode, converted_image.size, raw_data)

            buffer = BytesIO()
            new_image.save(buffer, format=original_format)

            final_image = SimpleUploadedFile(
                name=f"{uuid4().hex}.{original_format.lower()}",
                content=buffer.getvalue(),
                content_type=f"image/{original_format.lower()}"
            )

            validate_logo_size(final_image)
    except (OSError, ValueError, Image.DecompressionBombError):
        raise ValidationError("Unable to process the uploaded image. Please upload a valid WEBP, PNG or JPEG file.")

    return final_image
