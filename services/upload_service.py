"""Utilidades para manejo de archivos subidos."""
import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app


def allowed_file(filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config["ALLOWED_EXTENSIONS"]


def save_upload(file_storage, subfolder="tours"):
    """Guarda un FileStorage y devuelve la ruta relativa al directorio static."""
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        return None
    ext = file_storage.filename.rsplit(".", 1)[-1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    dest_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], subfolder)
    os.makedirs(dest_dir, exist_ok=True)
    file_storage.save(os.path.join(dest_dir, filename))
    return f"uploads/{subfolder}/{filename}"


def delete_upload(relative_path):
    """Elimina un archivo del disco dado su ruta relativa a /static/."""
    if not relative_path:
        return
    full_path = os.path.join(current_app.root_path, "static", relative_path)
    if os.path.isfile(full_path):
        try:
            os.remove(full_path)
        except OSError:
            pass
