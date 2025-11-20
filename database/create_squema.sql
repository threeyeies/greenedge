-- Limpiar tablas previas para aplicar cambios
DROP TABLE IF EXISTS metrica_simulacion;
DROP TABLE IF EXISTS ejecucion_simulacion;
DROP TABLE IF EXISTS escenario;
DROP TABLE IF EXISTS dispositivo;

-- Tabla 1: Escenarios
CREATE TABLE escenario (
    id_escenario SERIAL PRIMARY KEY,
    nombre VARCHAR(50) UNIQUE NOT NULL
);

-- Tabla 2: Dispositivos
CREATE TABLE dispositivo (
    id_dispositivo SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL
);

-- Tabla 3: Ejecuciones
CREATE TABLE ejecucion_simulacion (
    id_ejecucion SERIAL PRIMARY KEY,
    id_escenario INT REFERENCES escenario(id_escenario),
    tiempo_inicio_simulacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    duracion_total_segundos INT NOT NULL
);

-- Tabla 4: Métricas (Actualizada con fecha_hora)
CREATE TABLE metrica_simulacion (
    id_metrica SERIAL PRIMARY KEY,
    id_ejecucion INT REFERENCES ejecucion_simulacion(id_ejecucion),
    id_dispositivo INT REFERENCES dispositivo(id_dispositivo),
    tiempo_simulado_seg INT NOT NULL,
    
    -- CAMBIO: Nueva columna para persistir fecha y hora exacta
    fecha_hora TIMESTAMP NOT NULL, 
    
    latencia_ms DECIMAL(10, 2) NOT NULL,
    datos_enviados_kb DECIMAL(10, 2) NOT NULL,
    consumo_energia_wh DECIMAL(10, 4) NOT NULL,
    procesado_en_edge BOOLEAN DEFAULT FALSE
);

-- Datos iniciales
INSERT INTO escenario (nombre) VALUES ('Cloud'), ('Edge');
INSERT INTO dispositivo (nombre) VALUES ('Sensor Movimiento (Cloud)'), ('Gateway (Edge)');