import calendar
import os
from datetime import date, datetime
from typing import Any

from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from db import execute, query_all, query_one

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")


def json_error(message: str, status_code: int = 400):
    return jsonify({"error": message}), status_code


def normalize_agenda_row(row: dict[str, Any]):
    if row.get("hora") is not None:
        row["hora"] = str(row["hora"])[:5]
    if row.get("fecha") is not None:
        row["fecha"] = str(row["fecha"])
    return row


def get_dashboard_date(selected_date_raw: str | None):
    if selected_date_raw:
        try:
            return datetime.strptime(selected_date_raw, "%Y-%m-%d").date()
        except ValueError:
            pass

    latest_agenda = query_one("SELECT MAX(fecha) AS fecha FROM agenda")
    if latest_agenda and latest_agenda["fecha"]:
        return latest_agenda["fecha"]
    return date.today()


def build_calendar(selected_date: date):
    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdatescalendar(selected_date.year, selected_date.month)
    month_label = selected_date.strftime("%B %Y")
    return {
        "month_label": month_label,
        "weekdays": ["S", "M", "T", "W", "T", "F", "S"],
        "weeks": weeks,
    }


def create_user_account(username: str, password: str, nombre: str, rol: str = "usuario"):
    return execute(
        "INSERT INTO usuarios (username, password_hash, nombre, rol) VALUES (%s, %s, %s, %s)",
        (username, generate_password_hash(password), nombre, rol),
        return_lastrowid=True,
    )


def verify_password(stored_hash: str, password: str):
    if stored_hash.startswith("plain:"):
        return stored_hash.split("plain:", 1)[1] == password
    return check_password_hash(stored_hash, password)


@app.get("/")
def login_form():
    if session.get("user"):
        return redirect(url_for("dashboard"))

    active_mode = request.args.get("mode", "login")
    if active_mode not in {"login", "register"}:
        active_mode = "login"

    return render_template(
        "login.html",
        active_mode=active_mode,
        error=request.args.get("error"),
        register_error=request.args.get("register_error"),
        register_success=request.args.get("register_success"),
        form_data={
            "nombre": request.args.get("nombre", ""),
            "username": request.args.get("username", ""),
            "login_username": request.args.get("login_username", ""),
        },
    )


@app.get("/dashboard")
def dashboard():
    if not session.get("user"):
        return redirect(url_for("login_form"))

    selected_date = get_dashboard_date(request.args.get("date"))
    selected_date_iso = selected_date.isoformat()
    agenda_rows = query_all(
        """
        SELECT ag.id, ag.fecha, ag.hora, ag.descripcion, ag.estado,
               e.id AS expediente_id, e.numero AS expediente_numero, e.asegurado,
               a.nombre AS aseguradora,
               j.nombre AS juzgado
        FROM agenda ag
        JOIN expedientes e ON ag.expediente_id = e.id
        JOIN aseguradoras a ON e.aseguradora_id = a.id
        JOIN juzgados j ON e.juzgado_id = j.id
        WHERE ag.fecha=%s
        ORDER BY ag.hora
        """,
        (selected_date_iso,),
    )

    for row in agenda_rows:
        normalize_agenda_row(row)

    counts = {"pendiente": 0, "en_curso": 0, "cerrado": 0}
    rows = query_all("SELECT estado, COUNT(*) AS total FROM expedientes GROUP BY estado")
    for row in rows:
        counts[row["estado"]] = row["total"]

    calendar_data = build_calendar(selected_date)

    return render_template(
        "dashboard.html",
        user=session.get("user"),
        today=selected_date_iso,
        current_day=selected_date.day,
        current_month=selected_date.month,
        month_label=calendar_data["month_label"],
        calendar_data=calendar_data,
        agenda=agenda_rows,
        counts=counts,
    )


@app.post("/login")
def login():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password")
    if not username or not password:
        return redirect(url_for("login_form", error="1", login_username=username, mode="login"))

    user = query_one(
        "SELECT id, username, password_hash, nombre, rol, activo FROM usuarios WHERE username=%s",
        (username,),
    )
    if not user or not user["activo"]:
        return redirect(url_for("login_form", error="1", login_username=username, mode="login"))

    if not verify_password(user["password_hash"], password):
        return redirect(url_for("login_form", error="1", login_username=username, mode="login"))

    session["user"] = {
        "id": user["id"],
        "username": user["username"],
        "nombre": user["nombre"],
        "rol": user["rol"],
    }
    return redirect(url_for("dashboard"))


@app.post("/register")
def register():
    nombre = (request.form.get("nombre") or "").strip()
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    confirm_password = request.form.get("confirm_password") or ""

    if not nombre or not username or not password:
        return redirect(
            url_for(
                "login_form",
                mode="register",
                register_error="Completa todos los campos",
                nombre=nombre,
                username=username,
            )
        )

    if len(password) < 6:
        return redirect(
            url_for(
                "login_form",
                mode="register",
                register_error="La contrasena debe tener al menos 6 caracteres",
                nombre=nombre,
                username=username,
            )
        )

    if password != confirm_password:
        return redirect(
            url_for(
                "login_form",
                mode="register",
                register_error="Las contrasenas no coinciden",
                nombre=nombre,
                username=username,
            )
        )

    try:
        user_id = create_user_account(username, password, nombre)
    except IntegrityError:
        return redirect(
            url_for(
                "login_form",
                mode="register",
                register_error="El usuario ya existe",
                nombre=nombre,
                username=username,
            )
        )

    session["user"] = {
        "id": user_id,
        "username": username,
        "nombre": nombre,
        "rol": "usuario",
    }
    return redirect(url_for("dashboard", register_success="1"))


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login_form"))


@app.get("/api/status")
def api_status():
    return jsonify({"status": "ok", "service": "taller4-api"})


@app.post("/api/auth/login")
def api_login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return json_error("username y password son requeridos")

    user = query_one(
        "SELECT id, username, password_hash, nombre, rol, activo FROM usuarios WHERE username=%s",
        (username,),
    )
    if not user or not user["activo"]:
        return json_error("Credenciales invalidas", 401)

    if not verify_password(user["password_hash"], password):
        return json_error("Credenciales invalidas", 401)

    return jsonify(
        {
            "message": "Login correcto",
            "user": {
                "id": user["id"],
                "username": user["username"],
                "nombre": user["nombre"],
                "rol": user["rol"],
            },
        }
    )


@app.post("/api/auth/register")
def api_register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    nombre = (data.get("nombre") or "").strip()
    rol = data.get("rol", "usuario")

    if not username or not password or not nombre:
        return json_error("username, password y nombre son requeridos")
    if len(password) < 6:
        return json_error("La contrasena debe tener al menos 6 caracteres")

    try:
        user_id = create_user_account(username, password, nombre, rol)
    except IntegrityError:
        return json_error("El usuario ya existe", 409)

    return jsonify({"id": user_id, "message": "Usuario creado"}), 201


# Usuarios
@app.get("/api/usuarios")
def list_usuarios():
    rows = query_all(
        "SELECT id, username, nombre, rol, activo, created_at FROM usuarios ORDER BY id"
    )
    return jsonify(rows)


@app.get("/api/usuarios/<int:user_id>")
def get_usuario(user_id: int):
    row = query_one(
        "SELECT id, username, nombre, rol, activo, created_at FROM usuarios WHERE id=%s",
        (user_id,),
    )
    if not row:
        return json_error("Usuario no encontrado", 404)
    return jsonify(row)


@app.post("/api/usuarios")
def create_usuario():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    nombre = data.get("nombre")
    rol = data.get("rol", "usuario")

    if not username or not password or not nombre:
        return json_error("username, password y nombre son requeridos")

    try:
        user_id = create_user_account(username, password, nombre, rol)
    except IntegrityError:
        return json_error("El usuario ya existe", 409)
    return jsonify({"id": user_id}), 201


@app.put("/api/usuarios/<int:user_id>")
def update_usuario(user_id: int):
    data = request.get_json(silent=True) or {}
    fields = []
    params = []

    for key in ("username", "nombre", "rol", "activo"):
        if key in data:
            fields.append(f"{key}=%s")
            params.append(data[key])

    if "password" in data:
        fields.append("password_hash=%s")
        params.append(generate_password_hash(data["password"]))

    if not fields:
        return json_error("No hay campos para actualizar")

    params.append(user_id)
    execute(f"UPDATE usuarios SET {', '.join(fields)} WHERE id=%s", params)
    return jsonify({"status": "updated"})


@app.delete("/api/usuarios/<int:user_id>")
def delete_usuario(user_id: int):
    execute("DELETE FROM usuarios WHERE id=%s", (user_id,))
    return jsonify({"status": "deleted"})


# Aseguradoras
@app.get("/api/aseguradoras")
def list_aseguradoras():
    rows = query_all("SELECT * FROM aseguradoras ORDER BY id")
    return jsonify(rows)


@app.get("/api/aseguradoras/<int:aseguradora_id>")
def get_aseguradora(aseguradora_id: int):
    row = query_one("SELECT * FROM aseguradoras WHERE id=%s", (aseguradora_id,))
    if not row:
        return json_error("Aseguradora no encontrada", 404)
    return jsonify(row)


@app.post("/api/aseguradoras")
def create_aseguradora():
    data = request.get_json(silent=True) or {}
    nombre = data.get("nombre")
    if not nombre:
        return json_error("nombre es requerido")

    aseguradora_id = execute(
        "INSERT INTO aseguradoras (nombre, contacto, telefono, email, activo) VALUES (%s, %s, %s, %s, %s)",
        (
            nombre,
            data.get("contacto"),
            data.get("telefono"),
            data.get("email"),
            data.get("activo", 1),
        ),
        return_lastrowid=True,
    )
    return jsonify({"id": aseguradora_id}), 201


@app.put("/api/aseguradoras/<int:aseguradora_id>")
def update_aseguradora(aseguradora_id: int):
    data = request.get_json(silent=True) or {}
    fields = []
    params = []
    for key in ("nombre", "contacto", "telefono", "email", "activo"):
        if key in data:
            fields.append(f"{key}=%s")
            params.append(data[key])
    if not fields:
        return json_error("No hay campos para actualizar")
    params.append(aseguradora_id)
    execute(f"UPDATE aseguradoras SET {', '.join(fields)} WHERE id=%s", params)
    return jsonify({"status": "updated"})


@app.delete("/api/aseguradoras/<int:aseguradora_id>")
def delete_aseguradora(aseguradora_id: int):
    execute("DELETE FROM aseguradoras WHERE id=%s", (aseguradora_id,))
    return jsonify({"status": "deleted"})


# Juzgados
@app.get("/api/juzgados")
def list_juzgados():
    rows = query_all("SELECT * FROM juzgados ORDER BY id")
    return jsonify(rows)


@app.get("/api/juzgados/<int:juzgado_id>")
def get_juzgado(juzgado_id: int):
    row = query_one("SELECT * FROM juzgados WHERE id=%s", (juzgado_id,))
    if not row:
        return json_error("Juzgado no encontrado", 404)
    return jsonify(row)


@app.post("/api/juzgados")
def create_juzgado():
    data = request.get_json(silent=True) or {}
    nombre = data.get("nombre")
    if not nombre:
        return json_error("nombre es requerido")
    juzgado_id = execute(
        "INSERT INTO juzgados (nombre, ciudad, direccion, activo) VALUES (%s, %s, %s, %s)",
        (nombre, data.get("ciudad"), data.get("direccion"), data.get("activo", 1)),
        return_lastrowid=True,
    )
    return jsonify({"id": juzgado_id}), 201


@app.put("/api/juzgados/<int:juzgado_id>")
def update_juzgado(juzgado_id: int):
    data = request.get_json(silent=True) or {}
    fields = []
    params = []
    for key in ("nombre", "ciudad", "direccion", "activo"):
        if key in data:
            fields.append(f"{key}=%s")
            params.append(data[key])
    if not fields:
        return json_error("No hay campos para actualizar")
    params.append(juzgado_id)
    execute(f"UPDATE juzgados SET {', '.join(fields)} WHERE id=%s", params)
    return jsonify({"status": "updated"})


@app.delete("/api/juzgados/<int:juzgado_id>")
def delete_juzgado(juzgado_id: int):
    execute("DELETE FROM juzgados WHERE id=%s", (juzgado_id,))
    return jsonify({"status": "deleted"})


# Expedientes
@app.get("/api/expedientes")
def list_expedientes():
    rows = query_all(
        """
        SELECT e.id, e.numero, e.asegurado, e.abogado, e.estado,
               e.fecha_apertura, e.fecha_cierre,
               a.id AS aseguradora_id, a.nombre AS aseguradora,
               j.id AS juzgado_id, j.nombre AS juzgado
        FROM expedientes e
        JOIN aseguradoras a ON e.aseguradora_id = a.id
        JOIN juzgados j ON e.juzgado_id = j.id
        ORDER BY e.id
        """
    )
    return jsonify(rows)


@app.get("/api/expedientes/<int:expediente_id>")
def get_expediente(expediente_id: int):
    row = query_one(
        """
        SELECT e.id, e.numero, e.asegurado, e.abogado, e.estado,
               e.fecha_apertura, e.fecha_cierre,
               a.id AS aseguradora_id, a.nombre AS aseguradora,
               j.id AS juzgado_id, j.nombre AS juzgado
        FROM expedientes e
        JOIN aseguradoras a ON e.aseguradora_id = a.id
        JOIN juzgados j ON e.juzgado_id = j.id
        WHERE e.id=%s
        """,
        (expediente_id,),
    )
    if not row:
        return json_error("Expediente no encontrado", 404)
    return jsonify(row)


@app.post("/api/expedientes")
def create_expediente():
    data = request.get_json(silent=True) or {}
    required = ("numero", "aseguradora_id", "juzgado_id", "asegurado", "abogado", "fecha_apertura")
    if not all(data.get(k) for k in required):
        return json_error("numero, aseguradora_id, juzgado_id, asegurado, abogado y fecha_apertura son requeridos")

    expediente_id = execute(
        """
        INSERT INTO expedientes (numero, aseguradora_id, juzgado_id, asegurado, abogado, estado, fecha_apertura, fecha_cierre)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            data["numero"],
            data["aseguradora_id"],
            data["juzgado_id"],
            data["asegurado"],
            data["abogado"],
            data.get("estado", "pendiente"),
            data["fecha_apertura"],
            data.get("fecha_cierre"),
        ),
        return_lastrowid=True,
    )
    return jsonify({"id": expediente_id}), 201


@app.put("/api/expedientes/<int:expediente_id>")
def update_expediente(expediente_id: int):
    data = request.get_json(silent=True) or {}
    fields = []
    params = []
    for key in (
        "numero",
        "aseguradora_id",
        "juzgado_id",
        "asegurado",
        "abogado",
        "estado",
        "fecha_apertura",
        "fecha_cierre",
    ):
        if key in data:
            fields.append(f"{key}=%s")
            params.append(data[key])
    if not fields:
        return json_error("No hay campos para actualizar")
    params.append(expediente_id)
    execute(f"UPDATE expedientes SET {', '.join(fields)} WHERE id=%s", params)
    return jsonify({"status": "updated"})


@app.delete("/api/expedientes/<int:expediente_id>")
def delete_expediente(expediente_id: int):
    execute("DELETE FROM expedientes WHERE id=%s", (expediente_id,))
    return jsonify({"status": "deleted"})


# Agenda
@app.get("/api/agenda")
def list_agenda():
    date_filter = request.args.get("date") or date.today().isoformat()
    rows = query_all(
        """
        SELECT ag.id, ag.fecha, ag.hora, ag.descripcion, ag.estado,
               e.id AS expediente_id, e.numero AS expediente_numero, e.asegurado,
               a.nombre AS aseguradora,
               j.nombre AS juzgado
        FROM agenda ag
        JOIN expedientes e ON ag.expediente_id = e.id
        JOIN aseguradoras a ON e.aseguradora_id = a.id
        JOIN juzgados j ON e.juzgado_id = j.id
        WHERE ag.fecha=%s
        ORDER BY ag.hora
        """,
        (date_filter,),
    )
    for row in rows:
        normalize_agenda_row(row)
    return jsonify({"date": date_filter, "items": rows})


@app.post("/api/agenda")
def create_agenda():
    data = request.get_json(silent=True) or {}
    required = ("expediente_id", "fecha", "hora")
    if not all(data.get(k) for k in required):
        return json_error("expediente_id, fecha y hora son requeridos")
    agenda_id = execute(
        """
        INSERT INTO agenda (expediente_id, fecha, hora, descripcion, estado)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            data["expediente_id"],
            data["fecha"],
            data["hora"],
            data.get("descripcion"),
            data.get("estado", "pendiente"),
        ),
        return_lastrowid=True,
    )
    return jsonify({"id": agenda_id}), 201


@app.put("/api/agenda/<int:agenda_id>")
def update_agenda(agenda_id: int):
    data = request.get_json(silent=True) or {}
    fields = []
    params = []
    for key in ("expediente_id", "fecha", "hora", "descripcion", "estado"):
        if key in data:
            fields.append(f"{key}=%s")
            params.append(data[key])
    if not fields:
        return json_error("No hay campos para actualizar")
    params.append(agenda_id)
    execute(f"UPDATE agenda SET {', '.join(fields)} WHERE id=%s", params)
    return jsonify({"status": "updated"})


@app.delete("/api/agenda/<int:agenda_id>")
def delete_agenda(agenda_id: int):
    execute("DELETE FROM agenda WHERE id=%s", (agenda_id,))
    return jsonify({"status": "deleted"})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.getenv("FLASK_DEBUG") == "1")
