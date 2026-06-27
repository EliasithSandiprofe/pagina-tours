from datetime import date
from flask_wtf import FlaskForm
from wtforms import (
    StringField, TextAreaField, IntegerField, SelectField,
    DateField, SubmitField
)
from wtforms.validators import DataRequired, Email, NumberRange, Optional, Length


class ReservaForm(FlaskForm):
    nombre_cliente = StringField(
        "Nombre completo",
        validators=[DataRequired(message="El nombre es requerido."), Length(max=200)],
        render_kw={"placeholder": "Su nombre completo"},
    )
    telefono = StringField(
        "Teléfono / WhatsApp",
        validators=[Optional(), Length(max=50)],
        render_kw={"placeholder": "+506 8888-8888"},
    )
    correo = StringField(
        "Correo electrónico",
        validators=[DataRequired(message="El correo es requerido."), Email(message="Correo no válido."), Length(max=150)],
        render_kw={"placeholder": "correo@ejemplo.com"},
    )
    pais = StringField(
        "País de residencia",
        validators=[Optional(), Length(max=100)],
        render_kw={"placeholder": "Costa Rica"},
    )
    fecha_tour = DateField(
        "Fecha deseada",
        validators=[DataRequired(message="Seleccione una fecha.")],
        format="%Y-%m-%d",
    )
    horario_tour = SelectField(
        "Horario",
        validators=[DataRequired(message="Seleccione un horario.")],
        choices=[],  # Se llena dinámicamente en la vista
    )
    cantidad_personas = IntegerField(
        "Cantidad de personas",
        validators=[
            DataRequired(message="Indique la cantidad de personas."),
            NumberRange(min=1, message="La cantidad mínima es 1 persona."),
        ],
        render_kw={"min": 1},
    )
    comentarios = TextAreaField(
        "Comentarios adicionales",
        validators=[Optional(), Length(max=1000)],
        render_kw={"placeholder": "Alergias, necesidades especiales, preguntas...", "rows": 4},
    )
    submit = SubmitField("Enviar Reserva")

    def validate_fecha_tour(self, field):
        from wtforms.validators import ValidationError
        if field.data and field.data < date.today():
            raise ValidationError("La fecha debe ser igual o posterior a hoy.")
