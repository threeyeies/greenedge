import psycopg2
from flask import Flask, jsonify
from flask_cors import CORS

DB_HOST = "localhost"
DB_NAME = "greenedge"
DB_USER = "postgres" 
DB_PASS = "" 

# --- Configuración de Flask ---
app = Flask(__name__)
CORS(app)  # Permite solicitudes desde el archivo HTML

def get_db_connection():
    """Se conecta a la base de datos."""
    conn = psycopg2.connect(
        host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS
    )
    return conn

@app.route('/api/datos/resumen', methods=['GET'])
def get_datos_resumen():
    """
    Endpoint que devuelve las métricas *agregadas* (promedios, sumas)
    para el dashboard.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # SQL para obtener métricas agregadas de la última ejecución de CADA escenario
        sql_query = """
        WITH UltimasEjecuciones AS (
            SELECT
                id_escenario,
                MAX(id_ejecucion) AS ultima_id_ejecucion
            FROM ejecucion_simulacion
            GROUP BY id_escenario
        )
        SELECT
            e.nombre AS escenario,
            AVG(m.latencia_ms) AS latencia_promedio,
            SUM(m.datos_enviados_kb) AS datos_totales_enviados_kb,
            SUM(m.consumo_energia_wh) AS energia_total_wh,
            COUNT(CASE WHEN m.procesado_en_edge = TRUE THEN 1 END) AS paquetes_filtrados,
            COUNT(CASE WHEN m.datos_enviados_kb > 0 THEN 1 END) AS paquetes_enviados
        FROM metrica_simulacion m
        JOIN ejecucion_simulacion ej ON m.id_ejecucion = ej.id_ejecucion
        JOIN escenario e ON ej.id_escenario = e.id_escenario
        WHERE ej.id_ejecucion IN (SELECT ultima_id_ejecucion FROM UltimasEjecuciones)
        GROUP BY e.nombre;
        """

        cursor.execute(sql_query)
        rows = cursor.fetchall()
        
        # Formatear los resultados como un diccionario
        resultados = {}
        for row in rows:
            nombre_escenario = row[0]
            resultados[nombre_escenario] = {
                "latencia_promedio_ms": float(row[1]),
                "datos_totales_enviados_kb": float(row[2]),
                "energia_total_wh": float(row[3]),
                "paquetes_filtrados": int(row[4]),
                "paquetes_enviados_nube": int(row[5])
            }

        cursor.close()
        conn.close()
        
        return jsonify(resultados)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Iniciando servidor Flask en http://127.0.0.1:5000")
    app.run(debug=True, port=5000)