from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField, TextAreaField, FloatField, IntegerField,
    BooleanField, SubmitField, MultipleFileField
)
from wtforms.validators import DataRequired, Optional, Length, NumberRange, URL


class TourForm(FlaskForm):
    nombre_es = StringField(
        "Nombre (Español)",
        validators=[DataRequired(), Length(max=200)],
        render_kw={"placeholder": "Nombre del tour en español"},
    )
    nombre_en = StringField(
        "Name (English)",
        validators=[DataRequired(), Length(max=200)],
        render_kw={"placeholder": "Tour name in English"},
    )
    descripcion_corta_es = TextAreaField(
        "Descripción corta (Español)",
        validators=[Optional(), Length(max=500)],
        render_kw={"rows": 2, "placeholder": "Resumen breve para tarjetas"},
    )
    descripcion_corta_en = TextAreaField(
        "Short description (English)",
        validators=[Optional(), Length(max=500)],
        render_kw={"rows": 2},
    )
    descripcion_es = TextAreaField(
        "Descripción completa (Español)",
        validators=[DataRequired()],
        render_kw={"rows": 6},
    )
    descripcion_en = TextAreaField(
        "Full description (English)",
        validators=[DataRequired()],
        render_kw={"rows": 6},
    )
    imagen_principal = FileField(
        "Imagen principal",
        validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp", "gif"], "Solo imágenes.")],
    )
    galeria = MultipleFileField(
        "Galería de imágenes",
        validators=[Optional()],
    )
    video_url = StringField(
        "URL del video (YouTube)",
        validators=[Optional(), Length(max=300)],
        render_kw={"placeholder": "https://www.youtube.com/watch?v=..."},
    )
    precio_colones = FloatField(
        "Precio (₡ Colones)",
        validators=[DataRequired(), NumberRange(min=0)],
        render_kw={"placeholder": "25000"},
    )
    precio_dolares = FloatField(
        "Price ($ USD)",
        validators=[DataRequired(), NumberRange(min=0)],
        render_kw={"placeholder": "45"},
    )
    capacidad_maxima = IntegerField(
        "Capacidad máxima de personas",
        validators=[DataRequired(), NumberRange(min=1, max=200)],
        render_kw={"placeholder": "12"},
    )
    duracion = StringField(
        "Duración",
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "4 horas"},
    )
    horarios_disponibles = TextAreaField(
        "Horarios disponibles (uno por línea)",
        validators=[Optional()],
        render_kw={"rows": 4, "placeholder": "7:00 AM\n9:00 AM\n2:00 PM"},
    )
    incluye = TextAreaField(
        "¿Qué incluye? (uno por línea)",
        validators=[Optional()],
        render_kw={"rows": 5, "placeholder": "Transporte\nGuía bilingüe\nEquipo de snorkel"},
    )
    no_incluye = TextAreaField(
        "¿Qué NO incluye? (uno por línea)",
        validators=[Optional()],
        render_kw={"rows": 4, "placeholder": "Comidas\nPropinas"},
    )
    recomendaciones = TextAreaField(
        "Recomendaciones",
        validators=[Optional()],
        render_kw={"rows": 4, "placeholder": "Use ropa cómoda, lleve protector solar..."},
    )
    destacado = BooleanField("Tour destacado en inicio")
    estado = BooleanField("Tour activo (visible al público)")
    submit = SubmitField("Guardar Tour")
