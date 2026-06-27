"""Servicio centralizado de envío de correos electrónicos."""
from flask import current_app, render_template
from flask_mail import Message
from extensions import mail


def _send(subject, recipients, template, **kwargs):
    """Función base para enviar correos renderizando plantillas."""
    dest = recipients if isinstance(recipients, list) else [recipients]
    print(f"[MAIL] ▶ Intentando enviar: '{subject}' → {dest}")
    try:
        html_body = render_template(template, **kwargs)
        msg = Message(
            subject=subject,
            recipients=dest,
            html=html_body,
            sender=current_app.config["MAIL_DEFAULT_SENDER"],
        )
        mail.send(msg)
        print(f"[MAIL] ✅ Enviado correctamente: '{subject}' → {dest}")
        return True
    except Exception as exc:
        print(f"[MAIL] ❌ Falló el envío: '{subject}' → {dest} | Error: {exc}")
        current_app.logger.error(f"Error enviando correo: {exc}")
        return False


# ---------------------------------------------------------------------------
# Correos de reservas
# ---------------------------------------------------------------------------

def enviar_reserva_admin(reserva):
    """Notifica al administrador sobre una nueva reserva."""
    return _send(
        subject=f"🌿 Nueva Reserva #{reserva.id} – {reserva.tour.nombre_es}",
        recipients=[current_app.config["EMPRESA_CORREO_ADMIN"]],
        template="emails/nueva_reserva_admin.html",
        reserva=reserva,
    )


def enviar_reserva_pendiente_cliente(reserva):
    """Envía confirmación de reserva pendiente al cliente."""
    return _send(
        subject=f"Tu reserva en Eco Natura está pendiente de confirmación – #{reserva.id}",
        recipients=[reserva.correo],
        template="emails/reserva_pendiente_cliente.html",
        reserva=reserva,
    )


def enviar_reserva_confirmada_cliente(reserva):
    """Notifica al cliente que su reserva fue confirmada."""
    return _send(
        subject=f"✅ Tu reserva ha sido confirmada – Eco Natura #{reserva.id}",
        recipients=[reserva.correo],
        template="emails/reserva_confirmada_cliente.html",
        reserva=reserva,
    )


def enviar_reserva_cancelada_cliente(reserva):
    """Notifica al cliente que su reserva fue cancelada."""
    return _send(
        subject=f"❌ Tu reserva ha sido cancelada – Eco Natura #{reserva.id}",
        recipients=[reserva.correo],
        template="emails/reserva_cancelada_cliente.html",
        reserva=reserva,
    )


def enviar_contacto_admin(contacto):
    """Notifica al administrador sobre un nuevo mensaje de contacto."""
    return _send(
        subject=f"📩 Nuevo mensaje de contacto – {contacto.nombre}",
        recipients=[current_app.config["EMPRESA_CORREO_ADMIN"]],
        template="emails/nuevo_contacto_admin.html",
        contacto=contacto,
    )
