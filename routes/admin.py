"""Rutas del panel administrativo de Eco Natura."""
import json
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required

from extensions import db
from models.tour import Tour
from models.reserva import Reserva
from models.contacto import Contacto
from forms.tour_form import TourForm
from services.upload_service import save_upload, delete_upload
from services.mail_service import (
    enviar_reserva_confirmada_cliente,
    enviar_reserva_cancelada_cliente,
)

admin_bp = Blueprint("admin", __name__)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
@admin_bp.route("/")
@admin_bp.route("/dashboard")
@login_required
def dashboard():
    total_tours = Tour.query.count()
    total_reservas = Reserva.query.count()
    pendientes = Reserva.query.filter_by(estado_reserva="pendiente").count()
    confirmadas = Reserva.query.filter_by(estado_reserva="confirmada").count()
    canceladas = Reserva.query.filter_by(estado_reserva="cancelada").count()
    mensajes_nuevos = Contacto.query.filter_by(leido=False).count()

    proximas = (
        Reserva.query.filter(
            Reserva.estado_reserva != "cancelada",
        )
        .order_by(Reserva.fecha_tour.asc())
        .limit(10)
        .all()
    )

    return render_template(
        "admin/dashboard.html",
        total_tours=total_tours,
        total_reservas=total_reservas,
        pendientes=pendientes,
        confirmadas=confirmadas,
        canceladas=canceladas,
        mensajes_nuevos=mensajes_nuevos,
        proximas=proximas,
    )


# ---------------------------------------------------------------------------
# Gestión de Tours
# ---------------------------------------------------------------------------
@admin_bp.route("/tours")
@login_required
def tours_lista():
    tours = Tour.query.order_by(Tour.fecha_creacion.desc()).all()
    return render_template("admin/tours/lista.html", tours=tours)


@admin_bp.route("/tours/crear", methods=["GET", "POST"])
@login_required
def tour_crear():
    form = TourForm()
    form.estado.data = True  # activo por defecto al GET
    if form.validate_on_submit():
        imagen_path = None
        if form.imagen_principal.data and form.imagen_principal.data.filename:
            imagen_path = save_upload(form.imagen_principal.data)

        # Galería
        galeria = []
        for f in request.files.getlist("galeria"):
            if f and f.filename:
                path = save_upload(f)
                if path:
                    galeria.append(path)

        # Horarios – texto separado por líneas → JSON
        horarios = [h.strip() for h in (form.horarios_disponibles.data or "").splitlines() if h.strip()]
        incluye_list = [i.strip() for i in (form.incluye.data or "").splitlines() if i.strip()]
        no_incluye_list = [i.strip() for i in (form.no_incluye.data or "").splitlines() if i.strip()]

        tour = Tour(
            nombre_es=form.nombre_es.data.strip(),
            nombre_en=form.nombre_en.data.strip(),
            descripcion_corta_es=form.descripcion_corta_es.data.strip() if form.descripcion_corta_es.data else None,
            descripcion_corta_en=form.descripcion_corta_en.data.strip() if form.descripcion_corta_en.data else None,
            descripcion_es=form.descripcion_es.data.strip(),
            descripcion_en=form.descripcion_en.data.strip(),
            imagen_principal=imagen_path,
            video_url=form.video_url.data.strip() if form.video_url.data else None,
            precio_colones=form.precio_colones.data,
            precio_dolares=form.precio_dolares.data,
            capacidad_maxima=form.capacidad_maxima.data,
            duracion=form.duracion.data.strip() if form.duracion.data else None,
            recomendaciones=form.recomendaciones.data.strip() if form.recomendaciones.data else None,
            destacado=form.destacado.data,
            estado=form.estado.data,
        )
        tour.set_galeria(galeria)
        tour.set_horarios(horarios)
        tour.incluye = json.dumps(incluye_list)
        tour.no_incluye = json.dumps(no_incluye_list)

        db.session.add(tour)
        db.session.commit()
        flash("Tour creado exitosamente.", "success")
        return redirect(url_for("admin.tours_lista"))

    return render_template("admin/tours/crear.html", form=form)


@admin_bp.route("/tours/<int:tour_id>/editar", methods=["GET", "POST"])
@login_required
def tour_editar(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    form = TourForm(obj=tour)

    if request.method == "GET":
        form.horarios_disponibles.data = "\n".join(tour.get_horarios())
        form.incluye.data = "\n".join(tour.get_incluye())
        form.no_incluye.data = "\n".join(tour.get_no_incluye())

    if form.validate_on_submit():
        # Imagen principal – solo actualizar si se sube nueva
        if form.imagen_principal.data and form.imagen_principal.data.filename:
            delete_upload(tour.imagen_principal)
            tour.imagen_principal = save_upload(form.imagen_principal.data)

        # Galería adicional
        galeria = tour.get_galeria()
        for f in request.files.getlist("galeria"):
            if f and f.filename:
                path = save_upload(f)
                if path:
                    galeria.append(path)
        tour.set_galeria(galeria)

        horarios = [h.strip() for h in (form.horarios_disponibles.data or "").splitlines() if h.strip()]
        tour.set_horarios(horarios)

        tour.incluye = json.dumps([i.strip() for i in (form.incluye.data or "").splitlines() if i.strip()])
        tour.no_incluye = json.dumps([i.strip() for i in (form.no_incluye.data or "").splitlines() if i.strip()])

        tour.nombre_es = form.nombre_es.data.strip()
        tour.nombre_en = form.nombre_en.data.strip()
        tour.descripcion_corta_es = form.descripcion_corta_es.data.strip() if form.descripcion_corta_es.data else None
        tour.descripcion_corta_en = form.descripcion_corta_en.data.strip() if form.descripcion_corta_en.data else None
        tour.descripcion_es = form.descripcion_es.data.strip()
        tour.descripcion_en = form.descripcion_en.data.strip()
        tour.video_url = form.video_url.data.strip() if form.video_url.data else None
        tour.precio_colones = form.precio_colones.data
        tour.precio_dolares = form.precio_dolares.data
        tour.capacidad_maxima = form.capacidad_maxima.data
        tour.duracion = form.duracion.data.strip() if form.duracion.data else None
        tour.recomendaciones = form.recomendaciones.data.strip() if form.recomendaciones.data else None
        tour.destacado = form.destacado.data
        tour.estado = form.estado.data

        db.session.commit()
        flash("Tour actualizado exitosamente.", "success")
        return redirect(url_for("admin.tours_lista"))

    return render_template("admin/tours/editar.html", form=form, tour=tour)


@admin_bp.route("/tours/<int:tour_id>/eliminar", methods=["POST"])
@login_required
def tour_eliminar(tour_id):
    tour = Tour.query.get_or_404(tour_id)
    # Desactivar en vez de borrar si tiene reservas
    if tour.reservas.count() > 0:
        tour.estado = False
        db.session.commit()
        flash("El tour tiene reservas asociadas. Ha sido desactivado.", "warning")
    else:
        delete_upload(tour.imagen_principal)
        for img in tour.get_galeria():
            delete_upload(img)
        db.session.delete(tour)
        db.session.commit()
        flash("Tour eliminado.", "success")
    return redirect(url_for("admin.tours_lista"))


@admin_bp.route("/tours/<int:tour_id>/galeria/<int:idx>/eliminar", methods=["POST"])
@login_required
def tour_eliminar_imagen(tour_id, idx):
    tour = Tour.query.get_or_404(tour_id)
    galeria = tour.get_galeria()
    if 0 <= idx < len(galeria):
        delete_upload(galeria.pop(idx))
        tour.set_galeria(galeria)
        db.session.commit()
        flash("Imagen eliminada.", "success")
    return redirect(url_for("admin.tour_editar", tour_id=tour_id))


# ---------------------------------------------------------------------------
# Gestión de Reservas
# ---------------------------------------------------------------------------
@admin_bp.route("/reservas")
@login_required
def reservas_lista():
    q = request.args.get("q", "").strip()
    estado_f = request.args.get("estado", "").strip()
    fecha_f = request.args.get("fecha", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Reserva.query.join(Tour)
    if q:
        busqueda = f"%{q}%"
        query = query.filter(
            db.or_(
                Reserva.nombre_cliente.ilike(busqueda),
                Reserva.correo.ilike(busqueda),
            )
        )
    if estado_f in Reserva.ESTADOS:
        query = query.filter(Reserva.estado_reserva == estado_f)
    if fecha_f:
        from datetime import datetime as dt
        try:
            fecha_dt = dt.strptime(fecha_f, "%Y-%m-%d").date()
            query = query.filter(Reserva.fecha_tour == fecha_dt)
        except ValueError:
            pass

    pagination = query.order_by(Reserva.fecha_reserva.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template(
        "admin/reservas/lista.html",
        pagination=pagination,
        reservas=pagination.items,
        q=q,
        estado_f=estado_f,
        fecha_f=fecha_f,
    )


@admin_bp.route("/reservas/<int:reserva_id>")
@login_required
def reserva_detalle(reserva_id):
    reserva = Reserva.query.get_or_404(reserva_id)
    return render_template("admin/reservas/detalle.html", reserva=reserva)


@admin_bp.route("/reservas/<int:reserva_id>/cambiar-estado", methods=["POST"])
@login_required
def reserva_cambiar_estado(reserva_id):
    reserva = Reserva.query.get_or_404(reserva_id)
    nuevo_estado = request.form.get("estado", "").strip()
    if nuevo_estado not in Reserva.ESTADOS:
        flash("Estado no válido.", "danger")
        return redirect(url_for("admin.reserva_detalle", reserva_id=reserva_id))

    reserva.estado_reserva = nuevo_estado
    db.session.commit()

    if nuevo_estado == "confirmada":
        print(f"[ADMIN] Enviando correo de confirmación para reserva #{reserva.id}")
        try:
            ok = enviar_reserva_confirmada_cliente(reserva)
            if ok:
                flash("Reserva confirmada y correo enviado al cliente.", "success")
            else:
                flash("Reserva confirmada, pero el correo no pudo enviarse.", "warning")
        except Exception as exc:
            print(f"[ADMIN] ❌ Error enviando correo de confirmación: {exc}")
            flash("Reserva confirmada, pero ocurrió un error al enviar el correo.", "warning")
    elif nuevo_estado == "cancelada":
        print(f"[ADMIN] Enviando correo de cancelación para reserva #{reserva.id}")
        try:
            ok = enviar_reserva_cancelada_cliente(reserva)
            if ok:
                flash("Reserva cancelada y correo enviado al cliente.", "warning")
            else:
                flash("Reserva cancelada, pero el correo no pudo enviarse.", "warning")
        except Exception as exc:
            print(f"[ADMIN] ❌ Error enviando correo de cancelación: {exc}")
            flash("Reserva cancelada, pero ocurrió un error al enviar el correo.", "warning")
    else:
        flash("Estado de reserva actualizado.", "info")

    return redirect(url_for("admin.reserva_detalle", reserva_id=reserva_id))


# ---------------------------------------------------------------------------
# Mensajes de Contacto
# ---------------------------------------------------------------------------
@admin_bp.route("/contactos")
@login_required
def contactos_lista():
    page = request.args.get("page", 1, type=int)
    pagination = Contacto.query.order_by(Contacto.fecha_envio.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template("admin/contactos/lista.html", pagination=pagination, contactos=pagination.items)


@admin_bp.route("/contactos/<int:contacto_id>/leido", methods=["POST"])
@login_required
def contacto_marcar_leido(contacto_id):
    contacto = Contacto.query.get_or_404(contacto_id)
    contacto.leido = True
    db.session.commit()
    return redirect(url_for("admin.contactos_lista"))
