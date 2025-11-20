-- Limpiar tablas si existen (para pruebas)
DROP TABLE IF EXISTS metrica_simulacion;
DROP TABLE IF EXISTS ejecucion_simulacion;
DROP TABLE IF EXISTS escenario;
DROP TABLE IF EXISTS dispositivo;

-- Tabla 1: Escenarios (Cloud vs Edge)
CREATE TABLE escenario (
    id_escenario SERIAL PRIMARY KEY,
    nombre VARCHAR(50) UNIQUE NOT NULL -- 'Cloud' o 'Edge'
);

-- Tabla 2: Dispositivos (Sensores)
CREATE TABLE dispositivo (
    id_dispositivo SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL -- 'Sensor de Movimiento', 'Gateway de Borde'
);

-- Tabla 3: Ejecuciones (Cada vez que corres el script)
CREATE TABLE ejecucion_simulacion (
    id_ejecucion SERIAL PRIMARY KEY,
    id_escenario INT REFERENCES escenario(id_escenario),
    tiempo_inicio_simulacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    duracion_total_segundos INT NOT NULL
);

-- Tabla 4: Métricas (Los datos para el dashboard)
CREATE TABLE metrica_simulacion (
    id_metrica SERIAL PRIMARY KEY,
    id_ejecucion INT REFERENCES ejecucion_simulacion(id_ejecucion),
    id_dispositivo INT REFERENCES dispositivo(id_dispositivo),
    tiempo_simulado_seg INT NOT NULL,
    
    -- Métricas Clave
    latencia_ms DECIMAL(10, 2) NOT NULL,
    datos_enviados_kb DECIMAL(10, 2) NOT NULL,
    consumo_energia_wh DECIMAL(10, 4) NOT NULL,
    
    -- Columna de filtro (para saber si el paquete se procesó localmente o se envió)
    procesado_en_edge BOOLEAN DEFAULT FALSE
);

-- Insertar los datos base
INSERT INTO escenario (nombre) VALUES ('Cloud'), ('Edge');
INSERT INTO dispositivo (nombre) VALUES ('Sensor de Temperatura (Cloud)'), ('Gateway (Edge)');