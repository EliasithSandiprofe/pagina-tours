# 🌿 Eco Natura Tours

Plataforma de reservas de tours turísticos para Quepos y Manuel Antonio, Costa Rica.  
Construida con **Python Flask**, **Bootstrap 5** y **SQLite/PostgreSQL**.

---

## Requisitos previos

- Python 3.11 o superior
- Git

---

## Instalación y ejecución local

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/eco-natura.git
cd eco-natura
```

### 2. Crear y activar el entorno virtual

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
cp .env.example .env
```

Edita `.env` y configura al menos `SECRET_KEY`.  
Deja `DATABASE_URL` vacío para usar SQLite automáticamente.

### 5. Crear la base de datos y el usuario admin

```bash
python app.py
```

Esto:
- Crea la carpeta `instance/` con `eco_natura.db`
- Crea las tablas automáticamente
- Genera el usuario administrador por defecto: **admin / admin123**

> ⚠️ Cambia la contraseña del admin desde el panel después del primer inicio.

### 6. Ejecutar el servidor de desarrollo

```bash
flask run
```

La aplicación estará disponible en `http://localhost:5000`  
Panel de administración: `http://localhost:5000/auth/login`

---

## Estructura del proyecto

```
eco-natura/
├── app.py                  # Fábrica de la aplicación
├── config.py               # Configuraciones por entorno
├── models/                 # Modelos SQLAlchemy
├── forms/                  # Formularios WTForms
├── routes/                 # Blueprints (public, admin, auth)
├── services/               # Lógica de emails y uploads
├── templates/              # Plantillas Jinja2
│   ├── admin/
│   ├── emails/
│   └── errors/
├── static/
│   ├── css/
│   ├── js/
│   └── img/
├── requirements.txt
├── Procfile
└── .env.example
```

---

## Subir a GitHub

```bash
git init
git add .
git commit -m "feat: proyecto inicial Eco Natura Tours"
git remote add origin https://github.com/tu-usuario/eco-natura.git
git push -u origin main
```

---

## Despliegue en Render

1. Crea una cuenta en [render.com](https://render.com) y conecta tu repositorio de GitHub.
2. Crea un nuevo **Web Service**:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Environment:** `Python 3`
3. Crea una base de datos **PostgreSQL** en Render y copia la **Internal Database URL**.
4. Agrega las variables de entorno en el panel de Render:

| Variable | Valor |
|---|---|
| `SECRET_KEY` | Clave secreta larga y aleatoria |
| `DATABASE_URL` | URL interna de PostgreSQL de Render |
| `MAIL_SERVER` | `smtp.gmail.com` |
| `MAIL_PORT` | `587` |
| `MAIL_USE_TLS` | `True` |
| `MAIL_USERNAME` | Tu correo Gmail |
| `MAIL_PASSWORD` | Contraseña de aplicación de Gmail |
| `ADMIN_EMAIL` | Correo del administrador |
| `FLASK_ENV` | `production` |

5. Despliega. En el primer arranque se crearán las tablas y el usuario admin automáticamente.

---

## Credenciales por defecto

| Usuario | Contraseña |
|---|---|
| `admin` | `admin123` |

> Cambia la contraseña después del primer despliegue.

---

## Licencia

MIT – Proyecto educativo CTP Quepos, 2026.
