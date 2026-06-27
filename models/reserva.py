from datetime import datetime
from extensions import db


class Reserva(db.Model):
    __tablename__ = "reservas"

    ESTADOS = ["pendiente", "confirmada", "cancelada"]

    id = db.Column(db.Integer, primary_key=True)
    tour_id = db.Column(db.Integer, db.ForeignKey("tours.id"), nullable=False)
    nombre_cliente = db.Column(db.String(200), nullable=False)
    telefono = db.Column(db.String(50), nullable=True)
    correo = db.Column(db.String(150), nullable=False)
    pais = db.Column(db.String(100), nullable=True)
    fecha_tour = db.Column(db.Date, nullable=False)
    horario_tour = db.Column(db.String(50), nullable=False)
    cantidad_personas = db.Column(db.Integer, nullable=False, default=1)
    comentarios = db.Column(db.Text, nullable=True)
    estado_reserva = db.Column(db.String(30), nullable=False, default="pendiente")
    fecha_reserva = db.Column(db.DateTime, default=datetime.utcnow)

    def estado_badge(self):
        colores = {
            "pendiente": "warning",
            "confirmada": "success",
            "cancelada": "danger",
        }
        return colores.get(self.estado_reserva, "secondary")

    def __repr__(self):
        return f"<Reserva {self.id} – {self.nombre_cliente}>"
