USE taller4;

INSERT INTO usuarios (username, password_hash, nombre, rol)
VALUES
  ('admin', 'plain:123456', 'Administrador', 'admin');

INSERT INTO aseguradoras (nombre, contacto, telefono, email)
VALUES
  ('ASSA', 'Anthony Trejos', '6000-0001', 'contacto@assa.test'),
  ('ANCON', 'Luis Molina', '6000-0002', 'contacto@ancon.test');

INSERT INTO juzgados (nombre, ciudad, direccion)
VALUES
  ('Juzgado 5to (Pedregal)', 'Ciudad', 'Avenida Central 123'),
  ('Alcaldia de Panama', 'Ciudad', 'Calle 50');

INSERT INTO expedientes (numero, aseguradora_id, juzgado_id, asegurado, abogado, estado, fecha_apertura)
VALUES
  ('EXP-001', 1, 1, 'Katherine Kent', 'Joel Arauz Rodriguez', 'pendiente', '2019-01-07'),
  ('EXP-002', 2, 2, 'Candice Henry', 'Michelle Vega', 'en_curso', '2019-01-07');

INSERT INTO agenda (expediente_id, fecha, hora, descripcion, estado)
VALUES
  (1, '2019-01-07', '09:00:00', 'Audiencia preliminar', 'pendiente'),
  (2, '2019-01-07', '11:00:00', 'Seguimiento', 'en_curso');
