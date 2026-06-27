import os
import re
from flask import Flask

from config import config
from extensions import db, login_manager, csrf, mail, migrate


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    # Asegurar carpeta instance y uploads
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    # Inicializar extensiones
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    # Configurar Flask-Login
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Debes iniciar sesión para acceder al panel."
    login_manager.login_message_category = "warning"

    # Registrar blueprints
    from routes.public import public_bp
    from routes.admin import admin_bp
    from routes.auth import auth_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(auth_bp, url_prefix="/auth")

    # Manejadores de errores
    from flask import render_template

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    # Sitemap y Robots
    from flask import Response
    import datetime

    @app.route("/sitemap.xml")
    def sitemap():
        from models.tour import Tour
        tours = Tour.query.filter_by(estado=True).all()
        xml = render_template("sitemap.xml", tours=tours, now=datetime.datetime.utcnow())
        return Response(xml, mimetype="application/xml")

    @app.route("/robots.txt")
    def robots():
        txt = render_template("robots.txt")
        return Response(txt, mimetype="text/plain")

    # ── Rutas de desarrollo (solo DEBUG) ───────────────────────
    if app.config.get("DEBUG"):
        from flask_mail import Message as MailMessage

        @app.route("/test-email")
        def test_email():
            destinatario = app.config.get("MAIL_USERNAME") or app.config.get("EMPRESA_CORREO_ADMIN")
            print(f"[TEST-EMAIL] ▶ Enviando correo de prueba a {destinatario} ...")
            try:
                msg = MailMessage(
                    subject="[Eco Natura] Correo de prueba Flask-Mail",
                    recipients=[destinatario],
                    html=(
                        "<h2>¡Funciona! 🌿</h2>"
                        "<p>El sistema de correos de <strong>Eco Natura Tours</strong> "
                        "está configurado correctamente con Flask-Mail y Gmail SMTP.</p>"
                    ),
                    sender=app.config["MAIL_DEFAULT_SENDER"],
                )
                mail.send(msg)
                print(f"[TEST-EMAIL] ✅ Correo de prueba enviado correctamente a {destinatario}")
                return (
                    f"<h2>✅ Correo enviado correctamente</h2>"
                    f"<p>Se envió un correo de prueba a <strong>{destinatario}</strong>.</p>"
                    f"<p>Revisa tu bandeja de entrada (y carpeta de spam).</p>"
                ), 200
            except Exception as exc:
                print(f"[TEST-EMAIL] ❌ Error al enviar correo de prueba: {exc}")
                return (
                    f"<h2>❌ Error al enviar el correo</h2>"
                    f"<pre>{exc}</pre>"
                    f"<p>Verifica las variables MAIL_USERNAME, MAIL_PASSWORD y MAIL_SERVER en tu .env</p>"
                ), 500

        @app.route("/debug-contacto/<int:reserva_id>")
        def debug_contacto(reserva_id):
            from models.reserva import Reserva as ReservaModel
            reserva = ReservaModel.query.get_or_404(reserva_id)

            correo   = reserva.correo or ""
            telefono = reserva.telefono or ""

            # Construir mailto
            import urllib.parse
            subject  = f"Reserva #{reserva.id} - Eco Natura"
            mailto   = f"mailto:{correo}?subject={urllib.parse.quote(subject)}"

            # Construir wa.me usando la misma lógica del filtro wa_numero
            numero   = re.sub(r"\D", "", telefono)
            if len(numero) == 8:
                numero = "506" + numero
            wa_url   = f"https://wa.me/{numero}" if numero else "(sin teléfono)"

            # Validaciones
            valida_correo   = "@" in correo and "." in correo.split("@")[-1]
            valida_whatsapp = numero.isdigit() and len(numero) >= 10 if numero else False

            # Pruebas automáticas de normalización
            casos = [
                ("86688951",       "50686688951"),
                ("50686688951",    "50686688951"),
                ("+506 8668-8951", "50686688951"),
            ]
            resultados = []
            for entrada, esperado in casos:
                n = re.sub(r"\D", "", entrada)
                if len(n) == 8:
                    n = "506" + n
                ok = n == esperado
                resultados.append((entrada, f"https://wa.me/{n}", ok))

            print(f"[CONTACTO] Correo:   {correo}")
            print(f"[CONTACTO] Teléfono: {telefono}")
            print(f"[CONTACTO] mailto:   {mailto}")
            print(f"[CONTACTO] wa.me:    {wa_url}")

            filas_test = "".join(
                f"<tr style='color:{'green' if ok else 'red'}'>"
                f"<td>{entrada}</td>"
                f"<td>{url}</td>"
                f"<td>{'✅ OK' if ok else '❌ FALLO'}</td>"
                f"</tr>"
                for entrada, url, ok in resultados
            )

            return f"""<!doctype html>
<html lang='es'>
<head><meta charset='UTF-8'><title>Debug Contacto #{reserva.id}</title>
<style>body{{font-family:monospace;padding:2rem;max-width:860px;margin:auto}}
table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:.4rem .7rem;text-align:left}}
th{{background:#f0f0f0}}.ok{{color:green}}.fail{{color:red}}</style>
</head>
<body>
<h2>🔍 Debug Contacto — Reserva #{reserva.id} ({reserva.nombre_cliente})</h2>
<h3>Datos almacenados</h3>
<table>
  <tr><th>Campo</th><th>Valor</th><th>Válido</th></tr>
  <tr><td>Correo</td><td>{correo}</td><td class='{'ok' if valida_correo else 'fail'}'>{'✅' if valida_correo else '❌ inválido'}</td></tr>
  <tr><td>Teléfono</td><td>{telefono or '(vacío)'}</td><td class='{'ok' if valida_whatsapp else 'fail'}'>{'✅' if valida_whatsapp else '❌ inválido o vacío'}</td></tr>
</table>
<h3>URLs generadas</h3>
<table>
  <tr><th>Tipo</th><th>URL</th></tr>
  <tr><td>mailto</td><td><a href='{mailto}'>{mailto}</a></td></tr>
  <tr><td>wa.me</td><td><a href='{wa_url}' target='_blank'>{wa_url}</a></td></tr>
</table>
<h3>Pruebas automáticas de normalización WhatsApp</h3>
<table>
  <tr><th>Entrada</th><th>URL generada</th><th>Resultado</th></tr>
  {filas_test}
</table>
<p><a href='/admin/reservas/{reserva.id}'>&larr; Volver a la reserva</a></p>
</body></html>""", 200

    # ── Filtro Jinja2: normaliza teléfono para wa.me ───────────
    @app.template_filter("wa_numero")
    def wa_numero_filter(telefono):
        """Normaliza un número de teléfono al formato requerido por wa.me.

        Casos soportados:
          86688951         → 50686688951  (8 dígitos CR → agrega 506)
          50686688951      → 50686688951  (11 dígitos con 506, sin cambio)
          +506 8668-8951   → 50686688951  (con prefijo +, espacios y guiones)
          +506 86688951    → 50686688951
        """
        if not telefono:
            return ""
        numero = re.sub(r"\D", "", str(telefono))   # solo dígitos
        if len(numero) == 8:                         # número local CR
            numero = "506" + numero
        print(f"[CONTACTO] WhatsApp normalizado: {telefono!r} → {numero}")
        return numero

    # ── Inyección global de configuración de WhatsApp ──────────
    @app.context_processor
    def inject_whatsapp():
        wa_raw = app.config.get("EMPRESA_WHATSAPP", "50686688951").lstrip("+")
        # Formatear para mostrar: +506 XXXX-XXXX
        if wa_raw.startswith("506") and len(wa_raw) == 11:
            wa_display = f"+{wa_raw[:3]} {wa_raw[3:7]}-{wa_raw[7:]}"
        else:
            wa_display = f"+{wa_raw}"
        return {
            "whatsapp_wa": wa_raw,
            "whatsapp_display": wa_display,
        }

    return app


# Crear la aplicación
app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        # Crear admin por defecto si no existe
        from models.admin_user import AdminUser
        from werkzeug.security import generate_password_hash
        if not AdminUser.query.first():
            admin = AdminUser(
                usuario="admin",
                password_hash=generate_password_hash("admin123"),
                nombre="Administrador",
                correo="admin@econatura.cr",
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Usuario admin creado: admin / admin123")
        print("🌿 Eco Natura arrancando en http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
