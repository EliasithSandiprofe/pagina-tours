"""Rutas públicas del sitio Eco Natura."""
from flask import Blueprint, render_template, redirect, url_for, flash, request, abort

from extensions import db
from models.tour import Tour
from models.reserva import Reserva
from models.contacto import Contacto
from forms.reserva_form import ReservaForm
from forms.contacto_form import ContactoForm
from services.mail_service import (
    enviar_reserva_admin,
    enviar_reserva_pendiente_cliente,
    enviar_contacto_admin,
)

public_bp = Blueprint("public", __name__)


# ---------------------------------------------------------------------------
# Inicio
# ---------------------------------------------------------------------------
@public_bp.route("/")
def index():
    tours_destacados = Tour.query.filter_by(estado=True, destacado=True).order_by(Tour.fecha_creacion.desc()).limit(6).all()
    if len(tours_destacados) < 3:
        tours_destacados = Tour.query.filter_by(estado=True).order_by(Tour.fecha_creacion.desc()).limit(6).all()
    return render_template("index.html", tours=tours_destacados)


# ---------------------------------------------------------------------------
# Tours
# ---------------------------------------------------------------------------
@public_bp.route("/tours")
def tours():
    page = request.args.get("page", 1, type=int)
    per_page = 6
    pagination = (
        Tour.query.filter_by(estado=True)
        .order_by(Tour.fecha_creacion.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )
    return render_template("tours.html", pagination=pagination, tours=pagination.items)


@public_bp.route("/tours/<int:tour_id>")
def tour_detalle(tour_id):
    tour = Tour.query.filter_by(id=tour_id, estado=True).first_or_404()
    tours_relacionados = (
        Tour.query.filter(Tour.estado == True, Tour.id != tour.id)
        .order_by(Tour.fecha_creacion.desc())
        .limit(3)
        .all()
    )
    return render_template("tour_detalle.html", tour=tour, tours_relacionados=tours_relacionados)


# ---------------------------------------------------------------------------
# Reservas
# ---------------------------------------------------------------------------
@public_bp.route("/reservar/<int:tour_id>", methods=["GET", "POST"])
def reservar(tour_id):
    tour = Tour.query.filter_by(id=tour_id, estado=True).first_or_404()
    form = ReservaForm()

    horarios = tour.get_horarios()
    if horarios:
        form.horario_tour.choices = [(h, h) for h in horarios]
    else:
        form.horario_tour.choices = [("Por coordinar", "Por coordinar")]

    if form.validate_on_submit():
        # Verificar que no supere la capacidad máxima del tour
        if form.cantidad_personas.data > tour.capacidad_maxima:
            flash(
                f"Este tour tiene una capacidad máxima de {tour.capacidad_maxima} personas por reserva.",
                "danger",
            )
            return render_template("reserva.html", form=form, tour=tour)

        # Verificar disponibilidad real (descuenta reservas existentes)
        cupos_libres = tour.cupos_disponibles(form.fecha_tour.data, form.horario_tour.data)
        if form.cantidad_personas.data > cupos_libres:
            flash(
                f"Solo quedan {cupos_libres} cupo{'s' if cupos_libres != 1 else ''} disponible{'s' if cupos_libres != 1 else ''} para esa fecha y horario.",
                "danger",
            )
            return render_template("reserva.html", form=form, tour=tour)

        reserva = Reserva(
            tour_id=tour.id,
            nombre_cliente=form.nombre_cliente.data.strip(),
            telefono=form.telefono.data.strip() if form.telefono.data else None,
            correo=form.correo.data.strip().lower(),
            pais=form.pais.data.strip() if form.pais.data else None,
            fecha_tour=form.fecha_tour.data,
            horario_tour=form.horario_tour.data,
            cantidad_personas=form.cantidad_personas.data,
            comentarios=form.comentarios.data.strip() if form.comentarios.data else None,
            estado_reserva="pendiente",
        )
        db.session.add(reserva)
        db.session.commit()

        # Enviar correos (sin bloquear si falla)
        print(f"[RESERVA] Procesando correos para reserva #{reserva.id}")
        try:
            ok_admin = enviar_reserva_admin(reserva)
            ok_cliente = enviar_reserva_pendiente_cliente(reserva)
            if ok_admin and ok_cliente:
                print(f"[RESERVA] ✅ Ambos correos enviados para reserva #{reserva.id}")
            else:
                print(f"[RESERVA] ⚠ Algún correo no se pudo enviar para reserva #{reserva.id} (admin={ok_admin}, cliente={ok_cliente})")
        except Exception as exc:
            print(f"[RESERVA] ❌ Error inesperado enviando correos para reserva #{reserva.id}: {exc}")

        flash(
            "¡Tu reserva fue recibida exitosamente! Recibirás un correo de confirmación.",
            "success",
        )
        return redirect(url_for("public.reserva_exitosa", reserva_id=reserva.id))

    return render_template("reserva.html", form=form, tour=tour)


@public_bp.route("/reserva/exitosa/<int:reserva_id>")
def reserva_exitosa(reserva_id):
    reserva = Reserva.query.get_or_404(reserva_id)
    return render_template("reserva_exitosa.html", reserva=reserva)


# ---------------------------------------------------------------------------
# Contacto
# ---------------------------------------------------------------------------
@public_bp.route("/contacto", methods=["GET", "POST"])
def contacto():
    form = ContactoForm()
    if form.validate_on_submit():
        contacto_obj = Contacto(
            nombre=form.nombre.data.strip(),
            correo=form.correo.data.strip().lower(),
            telefono=form.telefono.data.strip() if form.telefono.data else None,
            mensaje=form.mensaje.data.strip(),
        )
        db.session.add(contacto_obj)
        db.session.commit()
        enviar_contacto_admin(contacto_obj)
        flash("¡Mensaje enviado! Te responderemos a la brevedad.", "success")
        return redirect(url_for("public.contacto"))
    return render_template("contacto.html", form=form)
