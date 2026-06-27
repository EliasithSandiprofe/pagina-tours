import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "cambiar-en-produccion-clave-muy-segura-123"
    WTF_CSRF_ENABLED = True

    # Base de datos: SQLite local / PostgreSQL en producción
    _db_url = os.environ.get("DATABASE_URL") or f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'eco_natura.db')}"
    # Render devuelve 'postgres://' — SQLAlchemy necesita 'postgresql://'
    if _db_url.startswith("postgres://"):
        _db_url = _db_url.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_DATABASE_URI = _db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Flask-Mail
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "true").lower() == "true"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "noreply@econatura.cr")

    # Información de la empresa
    EMPRESA_NOMBRE = "Eco Natura Tours"
    EMPRESA_CORREO_ADMIN = os.environ.get("ADMIN_EMAIL", "admin@econatura.cr")
    EMPRESA_WHATSAPP = os.environ.get("WHATSAPP_NUMBER", "50686688951")
    EMPRESA_TELEFONO = os.environ.get("TELEFONO", "+506 2777-0000")
    EMPRESA_DIRECCION = "Quepos, Puntarenas, Costa Rica"

    # Subida de archivos
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # Paginación
    TOURS_POR_PAGINA = 6
    RESERVAS_POR_PAGINA = 20


class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}
