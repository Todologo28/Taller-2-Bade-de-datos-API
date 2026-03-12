CREATE DATABASE IF NOT EXISTS taller4
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE taller4;

CREATE TABLE IF NOT EXISTS usuarios (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  nombre VARCHAR(100) NOT NULL,
  rol VARCHAR(50) NOT NULL DEFAULT 'usuario',
  activo TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS aseguradoras (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  contacto VARCHAR(120),
  telefono VARCHAR(30),
  email VARCHAR(120),
  activo TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS juzgados (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  ciudad VARCHAR(120),
  direccion VARCHAR(200),
  activo TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS expedientes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  numero VARCHAR(60) NOT NULL UNIQUE,
  aseguradora_id INT NOT NULL,
  juzgado_id INT NOT NULL,
  asegurado VARCHAR(120) NOT NULL,
  abogado VARCHAR(120) NOT NULL,
  estado ENUM('pendiente', 'en_curso', 'cerrado') NOT NULL DEFAULT 'pendiente',
  fecha_apertura DATE NOT NULL,
  fecha_cierre DATE NULL,
  CONSTRAINT fk_expediente_aseguradora
    FOREIGN KEY (aseguradora_id) REFERENCES aseguradoras(id)
    ON UPDATE CASCADE ON DELETE RESTRICT,
  CONSTRAINT fk_expediente_juzgado
    FOREIGN KEY (juzgado_id) REFERENCES juzgados(id)
    ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS agenda (
  id INT AUTO_INCREMENT PRIMARY KEY,
  expediente_id INT NOT NULL,
  fecha DATE NOT NULL,
  hora TIME NOT NULL,
  descripcion VARCHAR(255),
  estado ENUM('pendiente', 'en_curso', 'cerrado') NOT NULL DEFAULT 'pendiente',
  CONSTRAINT fk_agenda_expediente
    FOREIGN KEY (expediente_id) REFERENCES expedientes(id)
    ON UPDATE CASCADE ON DELETE RESTRICT
);
