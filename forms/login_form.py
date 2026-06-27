from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length


class LoginForm(FlaskForm):
    usuario = StringField(
        "Usuario",
        validators=[DataRequired(message="El usuario es requerido."), Length(min=3, max=80)],
        render_kw={"placeholder": "Usuario", "autofocus": True},
    )
    password = PasswordField(
        "Contraseña",
        validators=[DataRequired(message="La contraseña es requerida.")],
        render_kw={"placeholder": "Contraseña"},
    )
    submit = SubmitField("Iniciar Sesión")
