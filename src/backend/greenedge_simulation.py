import psycopg2
import random
from datetime import datetime, timedelta

# --- CONFIGURACIÓN ---
DB_HOST = "localhost"
DB_NAME = "neogreenedge"
DB_USER = "postgres" 
DB_PASS = ""

# Parámetros
SIMULACION_DURACION_SEGUNDOS = 3600 
PAQUETES_POR_SEGUNDO = 1
PAQUETE_TAMANO_KB = 0.5
EDGE_FILTER_THRESHOLD = 25.0
LATENCIA_CLOUD_AVG_MS = 72.6
LATENCIA_EDGE_AVG_MS = 41.0
ENERGY_PER_KB_TRANSMIT_CLOUD_WH = 0.0005
ENERGY_PER_KB_TRANSMIT_EDGE_WH = 0.0001
ENERGY_PER_PACKET_PROCESS_EDGE_WH = 0.00002

def get_db_connection():
    try:
        return psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
    except Exception as e:
        print(f"Error DB: {e}")
        return None

def crear_ejecucion(cursor, id_escenario, duracion):
    cursor.execute(
        "INSERT INTO ejecucion_simulacion (id_escenario, duracion_total_segundos) VALUES (%s, %s) RETURNING id_ejecucion",
        (id_escenario, duracion),
    )
    return cursor.fetchone()[0]

# CAMBIO: Se recibe fecha_hora como argumento
def registrar_metrica(cursor, id_ejecucion, id_dispositivo, segundo, fecha_hora, latencia, datos_kb, energia, procesado_edge=False):
    cursor.execute(
        """
        INSERT INTO metrica_simulacion 
        (id_ejecucion, id_dispositivo, tiempo_simulado_seg, fecha_hora, latencia_ms, datos_enviados_kb, consumo_energia_wh, procesado_en_edge)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (id_ejecucion, id_dispositivo, segundo, fecha_hora, latencia, datos_kb, energia, procesado_edge),
    )

def run_simulation(conn):
    # CAMBIO CRÍTICO AQUÍ:
    # En lugar de iniciar "ahora", iniciamos "hace 1 hora".
    # Así, cuando el bucle termine de sumar los 3600 segundos, 
    # el último dato coincidirá exactamente con el momento actual ("ahora").
    tiempo_inicio_real = datetime.now() - timedelta(seconds=SIMULACION_DURACION_SEGUNDOS)

    print(f"Simulando datos desde: {tiempo_inicio_real} hasta: {datetime.now()}")

    with conn.cursor() as cursor:
        # --- CLOUD ---
        print("Simulando CLOUD...")
        id_cloud = crear_ejecucion(cursor, 1, SIMULACION_DURACION_SEGUNDOS)
        
        for seg in range(SIMULACION_DURACION_SEGUNDOS):
            # CAMBIO: Calculamos el timestamp para este segundo específico
            timestamp_actual = tiempo_inicio_real + timedelta(seconds=seg)
            
            latencia = LATENCIA_CLOUD_AVG_MS + random.uniform(-5, 5)
            datos = PAQUETE_TAMANO_KB
            energia = datos * ENERGY_PER_KB_TRANSMIT_CLOUD_WH
            
            registrar_metrica(cursor, id_cloud, 1, seg, timestamp_actual, latencia, datos, energia, False)

        # --- EDGE ---
        print("Simulando EDGE...")
        id_edge = crear_ejecucion(cursor, 2, SIMULACION_DURACION_SEGUNDOS)
        
        for seg in range(SIMULACION_DURACION_SEGUNDOS):
            # CAMBIO: Calculamos el timestamp
            timestamp_actual = tiempo_inicio_real + timedelta(seconds=seg)
            
            lectura = random.uniform(20.0, 30.0)
            energia_proc = ENERGY_PER_PACKET_PROCESS_EDGE_WH
            
            if lectura > EDGE_FILTER_THRESHOLD:
                latencia = LATENCIA_EDGE_AVG_MS + random.uniform(-2, 2)
                datos = PAQUETE_TAMANO_KB
                energia = energia_proc + (datos * ENERGY_PER_KB_TRANSMIT_EDGE_WH)
                registrar_metrica(cursor, id_edge, 2, seg, timestamp_actual, latencia, datos, energia, False)
            else:
                energia = energia_proc
                registrar_metrica(cursor, id_edge, 2, seg, timestamp_actual, 0.5, 0, energia, True)

        conn.commit()

if __name__ == "__main__":
    conn = get_db_connection()
    if conn:
        run_simulation(conn)
        conn.close()
        print("Simulación finalizada.")