# Taller 4 - Sistema web con Flask, MariaDB y API REST

Aplicacion basada en un prototipo de escritorio web para gestionar usuarios, aseguradoras, juzgados, expedientes y agenda diaria. Incluye interfaz de login/registro, conexion a MariaDB y endpoints REST para consumir la informacion desde clientes externos.

## Entregables incluidos

- Codigo fuente en Flask: [app.py](/C:/Users/eynar/PycharmProjects/Taller2%20db/app.py)
- Conector y acceso a base de datos: [db.py](/C:/Users/eynar/PycharmProjects/Taller2%20db/db.py)
- Esquema SQL: [schema.sql](/C:/Users/eynar/PycharmProjects/Taller2%20db/schema.sql)
- Datos de prueba: [seed.sql](/C:/Users/eynar/PycharmProjects/Taller2%20db/seed.sql)
- Documento de lecciones aprendidas: [lessons_learned.md](/C:/Users/eynar/PycharmProjects/Taller2%20db/lessons_learned.md)
- Resumen del diseno relacional: [database_schema.md](/C:/Users/eynar/PycharmProjects/Taller2%20db/database_schema.md)

## Requisitos

- Python 3.10 o superior
- MariaDB o MySQL en `localhost:3306`
- Paquetes de [requirements.txt](/C:/Users/eynar/PycharmProjects/Taller2%20db/requirements.txt)

## Configuracion

1. Crear un archivo `.env` a partir de `.env.example`.
2. Crear la base de datos y tablas:

```powershell
mysql -u root -p < schema.sql
```

3. Cargar datos de prueba:

```powershell
mysql -u root -p < seed.sql
```

4. Instalar dependencias:

```powershell
pip install -r requirements.txt
```

5. Ejecutar la aplicacion:

```powershell
python app.py
```

## Funcionalidades implementadas

- Login web con sesion Flask
- Registro de usuario desde la pantalla principal
- Dashboard con agenda diaria, contador de expedientes y calendario mensual
- CRUD REST para `usuarios`, `aseguradoras`, `juzgados`, `expedientes` y `agenda`
- Endpoints de autenticacion para login y registro via API

## Acceso de prueba

Si se carga [seed.sql](/C:/Users/eynar/PycharmProjects/Taller2%20db/seed.sql), la demo queda disponible con:

- Usuario: `admin`
- Contrasena: `123456`

Tambien puedes crear usuarios nuevos desde `http://localhost:5000/`.

## Endpoints principales

Base URL: `http://localhost:5000`

- `GET /`
- `POST /login`
- `POST /register`
- `GET /dashboard?date=YYYY-MM-DD`
- `GET /logout`
- `GET /api/status`
- `POST /api/auth/login`
- `POST /api/auth/register`
- `GET|POST|PUT|DELETE /api/usuarios`
- `GET|POST|PUT|DELETE /api/aseguradoras`
- `GET|POST|PUT|DELETE /api/juzgados`
- `GET|POST|PUT|DELETE /api/expedientes`
- `GET|POST|PUT|DELETE /api/agenda`

## Sugerencia para el repositorio

Al subir a GitHub o al repositorio institucional, incluye:

- Codigo fuente completo
- `schema.sql` y `seed.sql`
- `README.md`
- `lessons_learned.md`
- Capturas del funcionamiento si el docente las solicita
