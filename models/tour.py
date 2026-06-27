import json
from datetime import datetime
from extensions import db


class Tour(db.Model):
    __tablename__ = "tours"

    id = db.Column(db.Integer, primary_key=True)
    nombre_es = db.Column(db.String(200), nullable=False)
    nombre_en = db.Column(db.String(200), nullable=False)
    descripcion_es = db.Column(db.Text, nullable=False)
    descripcion_en = db.Column(db.Text, nullable=False)
    descripcion_corta_es = db.Column(db.String(500), nullable=True)
    descripcion_corta_en = db.Column(db.String(500), nullable=True)
    imagen_principal = db.Column(db.String(300), nullable=True)
    # JSON: lista de rutas de imágenes
    galeria_imagenes = db.Column(db.Text, nullable=True)
    video_url = db.Column(db.String(300), nullable=True)
    precio_colones = db.Column(db.Float, nullable=False, default=0)
    precio_dolares = db.Column(db.Float, nullable=False, default=0)
    capacidad_maxima = db.Column(db.Integer, nullable=False, default=10)
    duracion = db.Column(db.String(100), nullable=True)
    # JSON: lista de strings con horarios disponibles
    horarios_disponibles = db.Column(db.Text, nullable=True)
    # JSON o texto con lista de items incluidos
    incluye = db.Column(db.Text, nullable=True)
    no_incluye = db.Column(db.Text, nullable=True)
    recomendaciones = db.Column(db.Text, nullable=True)
    destacado = db.Column(db.Boolean, default=False)
    estado = db.Column(db.Boolean, default=True)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    # Relación con reservas
    reservas = db.relationship("Reserva", backref="tour", lazy="dynamic")

    # -----------------------------------------------------------------------
    # Helpers para campos JSON
    # -----------------------------------------------------------------------
    def get_galeria(self):
        try:
            return json.loads(self.galeria_imagenes) if self.galeria_imagenes else []
        except (ValueError, TypeError):
            return []

    def set_galeria(self, lista):
        self.galeria_imagenes = json.dumps(lista)

    def get_horarios(self):
        try:
            return json.loads(self.horarios_disponibles) if self.horarios_disponibles else []
        except (ValueError, TypeError):
            return []

    def set_horarios(self, lista):
        self.horarios_disponibles = json.dumps(lista)

    def get_incluye(self):
        try:
            return json.loads(self.incluye) if self.incluye else []
        except (ValueError, TypeError):
            return [line.strip() for line in (self.incluye or "").split("\n") if line.strip()]

    def get_no_incluye(self):
        try:
            return json.loads(self.no_incluye) if self.no_incluye else []
        except (ValueError, TypeError):
            return [line.strip() for line in (self.no_incluye or "").split("\n") if line.strip()]

    # -----------------------------------------------------------------------
    # Disponibilidad por fecha y horario
    # -----------------------------------------------------------------------
    def cupos_reservados(self, fecha, horario):
        from models.reserva import Reserva
        total = (
            db.session.query(db.func.sum(Reserva.cantidad_personas))
            .filter(
                Reserva.tour_id == self.id,
                Reserva.fecha_tour == fecha,
                Reserva.horario_tour == horario,
                Reserva.estado_reserva != "cancelada",
            )
            .scalar()
        )
        return total or 0

    def cupos_disponibles(self, fecha, horario):
        return max(0, self.capacidad_maxima - self.cupos_reservados(fecha, horario))

    def embed_video_url(self):
        """Convierte URL de YouTube a formato embed."""
        if not self.video_url:
            return None
        url = self.video_url
        if "watch?v=" in url:
            video_id = url.split("watch?v=")[-1].split("&")[0]
            return f"https://www.youtube.com/embed/{video_id}"
        if "youtu.be/" in url:
            video_id = url.split("youtu.be/")[-1].split("?")[0]
            return f"https://www.youtube.com/embed/{video_id}"
        return url

    def __repr__(self):
        return f"<Tour {self.nombre_es}>"
