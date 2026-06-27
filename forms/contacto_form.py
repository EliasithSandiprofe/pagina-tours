from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Optional, Length


class ContactoForm(FlaskForm):
    nombre = StringField(
        "Nombre",
        validators=[DataRequired(message="El nombre es requerido."), Length(max=200)],
        render_kw={"placeholder": "Su nombre"},
    )
    correo = StringField(
        "Correo electrónico",
        validators=[DataRequired(message="El correo es requerido."), Email(message="Correo no válido."), Length(max=150)],
        render_kw={"placeholder": "correo@ejemplo.com"},
    )
    telefono = StringField(
        "Teléfono (opcional)",
        validators=[Optional(), Length(max=50)],
        render_kw={"placeholder": "+506 8888-8888"},
    )
    mensaje = TextAreaField(
        "Mensaje",
        validators=[DataRequired(message="El mensaje es requerido."), Length(min=10, max=2000)],
        render_kw={"placeholder": "Escriba su consulta aquí...", "rows": 5},
    )
    submit = SubmitField("Enviar Mensaje")
