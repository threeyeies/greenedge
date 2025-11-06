import psycopg2
import random
import time
from datetime import datetime


DB_HOST = "localhost"
DB_NAME = "greenedge"
DB_USER = "postgres" 
DB_PASS = "" 

# Parámetros de la simulación
SIMULACION_DURACION_SEGUNDOS = 3600  # 1 hora
PAQUETES_POR_SEGUNDO = 1
PAQUETE_TAMANO_KB = 0.5  # Tamaño de un paquete de sensor (ej. 512 bytes)
EDGE_FILTER_THRESHOLD = 25.0  # Umbral de temperatura (ej. 25°C)
EDGE_FILTER_RATE = 0.9  # 90% de los paquetes son filtrados

# MÉTRICAS BASE (PROMEDIOS DE PACKET TRACER) ---
LATENCIA_CLOUD_AVG_MS = 72.6
LATENCIA_EDGE_AVG_MS = 41.0

# MODELO DE CONSUMO ENERGÉTICO (ASUNCIONES) ---
# Asumimos valores para modelar el impacto
# (Estos valores son para ilustrar la diferencia, no son absolutos)
ENERGY_PER_KB_TRANSMIT_CLOUD_WH = 0.0005  # Más energía para transmisión WAN
ENERGY_PER_KB_TRANSMIT_EDGE_WH = 0.0001   # Menos energía para transmisión LAN
ENERGY_PER_PACKET_PROCESS_EDGE_WH = 0.00002 # Energía extra que gasta el Gateway


# DB FUNCTIONS
def get_db_connection():
    """Establece la conexión a la base de datos PostgreSQL."""
    try:
        conn = psycopg2.connect(
            host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS
        )
        return conn
    except Exception as e:
        print(f"Error al conectar a la DB: {e}")
        return None

def crear_ejecucion(cursor, id_escenario, duracion):
    """Registra una nueva ejecución de simulación en la DB."""
    cursor.execute(
        "INSERT INTO ejecucion_simulacion (id_escenario, duracion_total_segundos) VALUES (%s, %s) RETURNING id_ejecucion",
        (id_escenario, duracion),
    )
    return cursor.fetchone()[0]

def registrar_metrica(cursor, id_ejecucion, id_dispositivo, segundo, latencia, datos_kb, energia, procesado_edge=False):
    """Inserta una fila de métrica en la base de datos."""
    cursor.execute(
        """
        INSERT INTO metrica_simulacion 
        (id_ejecucion, id_dispositivo, tiempo_simulado_seg, latencia_ms, datos_enviados_kb, consumo_energia_wh, procesado_en_edge)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (id_ejecucion, id_dispositivo, segundo, latencia, datos_kb, energia, procesado_edge),
    )

# SIMULATION LOGIC---

def run_simulation(conn):
    """Ejecuta ambos escenarios (Cloud y Edge) y guarda los resultados."""
    
    with conn.cursor() as cursor:
        # --- Escenario 1: CLOUD ---
        print(f"Iniciando simulación CLOUD (Duración: {SIMULACION_DURACION_SEGUNDOS} seg)...")
        id_ejecucion_cloud = crear_ejecucion(cursor, 1, SIMULACION_DURACION_SEGUNDOS)
        id_dispositivo_cloud = 1

        for segundo in range(SIMULACION_DURACION_SEGUNDOS):
            for _ in range(PAQUETES_POR_SEGUNDO):
                # En el modelo Cloud, CADA paquete se envía a la nube
                latencia = LATENCIA_CLOUD_AVG_MS + random.uniform(-5, 5) # Añadir variabilidad
                datos_enviados = PAQUETE_TAMANO_KB
                
                # Energía = Solo transmisión (asumimos que el procesamiento en nube no cuenta)
                energia = datos_enviados * ENERGY_PER_KB_TRANSMIT_CLOUD_WH
                
                registrar_metrica(cursor, id_ejecucion_cloud, id_dispositivo_cloud, 
                                  segundo, latencia, datos_enviados, energia, False)

        print("Simulación CLOUD completada.")
        
        # --- Escenario 2: EDGE ---
        print(f"Iniciando simulación EDGE (Duración: {SIMULACION_DURACION_SEGUNDOS} seg)...")
        id_ejecucion_edge = crear_ejecucion(cursor, 2, SIMULACION_DURACION_SEGUNDOS)
        id_dispositivo_edge = 2
        
        paquetes_enviados_edge = 0
        paquetes_filtrados_edge = 0

        for segundo in range(SIMULACION_DURACION_SEGUNDOS):
            for _ in range(PAQUETES_POR_SEGUNDO):
                
                # Simular una lectura de sensor (ej. temperatura)
                lectura_sensor = random.uniform(20.0, 30.0)
                
                # Costo de procesamiento: El Edge SIEMPRE procesa el paquete
                energia_procesamiento = ENERGY_PER_PACKET_PROCESS_EDGE_WH

                # Lógica de filtrado en el Borde
                if lectura_sensor > EDGE_FILTER_THRESHOLD:
                    # PAQUETE ENVIADO A LA NUBE
                    latencia = LATENCIA_EDGE_AVG_MS + random.uniform(-2, 2)
                    datos_enviados = PAQUETE_TAMANO_KB
                    
                    # Energía = Procesamiento + Transmisión
                    energia_transmision = datos_enviados * ENERGY_PER_KB_TRANSMIT_EDGE_WH
                    energia_total = energia_procesamiento + energia_transmision
                    
                    procesado_edge = False # Se envió a la nube
                    paquetes_enviados_edge += 1
                
                else:
                    # PAQUETE FILTRADO EN EL BORDE
                    latencia = 0.5 # Latencia de procesamiento local
                    datos_enviados = 0 # No se envían datos a la nube
                    
                    # Energía = Solo Procesamiento
                    energia_total = energia_procesamiento
                    
                    procesado_edge = True # Se procesó y filtró
                    paquetes_filtrados_edge += 1

                registrar_metrica(cursor, id_ejecucion_edge, id_dispositivo_edge, 
                                  segundo, latencia, datos_enviados, energia_total, procesado_edge)

        print("Simulación EDGE completada.")
        print(f"  Paquetes enviados a la nube: {paquetes_enviados_edge}")
        print(f"  Paquetes filtrados en el borde: {paquetes_filtrados_edge}")

        # Guardar cambios en la DB
        conn.commit()



if __name__ == "__main__":
    db_conn = get_db_connection()
    if db_conn:
        run_simulation(db_conn)
        db_conn.close()
        print("\nSimulación finalizada. Los datos están en la base de datos PostgreSQL.")
    else:
        print("No se pudo ejecutar la simulación. Revisa la conexión a la DB.")