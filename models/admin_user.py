from datetime import datetime
from flask_login import UserMixin
from extensions import db, login_manager


class AdminUser(UserMixin, db.Model):
    __tablename__ = "usuarios_admin"

    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    nombre = db.Column(db.String(150), nullable=False)
    correo = db.Column(db.String(150), unique=True, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<AdminUser {self.usuario}>"


@login_manager.user_loader
def load_user(user_id):
    return AdminUser.query.get(int(user_id))
