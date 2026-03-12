# Diseno de la base de datos

La base de datos `taller4` esta formada por cinco entidades principales.

## Tablas

### `usuarios`

- `id`: llave primaria
- `username`: usuario unico para autenticacion
- `password_hash`: contrasena en hash
- `nombre`: nombre completo
- `rol`: tipo de usuario
- `activo`: estado logico del usuario

### `aseguradoras`

- `id`: llave primaria
- `nombre`: nombre comercial
- `contacto`, `telefono`, `email`: datos de contacto
- `activo`: estado logico

### `juzgados`

- `id`: llave primaria
- `nombre`: nombre del juzgado
- `ciudad`, `direccion`: ubicacion
- `activo`: estado logico

### `expedientes`

- `id`: llave primaria
- `numero`: identificador unico del expediente
- `aseguradora_id`: relacion con `aseguradoras`
- `juzgado_id`: relacion con `juzgados`
- `asegurado`, `abogado`: participantes
- `estado`: `pendiente`, `en_curso` o `cerrado`
- `fecha_apertura`, `fecha_cierre`: control del ciclo del expediente

### `agenda`

- `id`: llave primaria
- `expediente_id`: relacion con `expedientes`
- `fecha`, `hora`: programacion de la audiencia o actividad
- `descripcion`: detalle adicional
- `estado`: seguimiento del evento

## Relaciones

- Una `aseguradora` puede tener muchos `expedientes`.
- Un `juzgado` puede tener muchos `expedientes`.
- Un `expediente` puede tener muchos registros en `agenda`.

## Diagrama relacional simplificado

```text
aseguradoras (1) ---- (N) expedientes (N) ---- (1) juzgados
                              |
                              |
                             (1)
                              |
                             (N)
                            agenda

usuarios
  entidad independiente para autenticacion y administracion
```
