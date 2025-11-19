import psycopg2
from flask import Flask, jsonify
from flask_cors import CORS

DB_HOST = "localhost"
DB_NAME = "neogreenedge"
DB_USER = "postgres"
DB_PASS = ""

app = Flask(__name__)
CORS(app)

def get_db_connection():
    return psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)

@app.route('/api/datos/resumen', methods=['GET'])
def get_datos_resumen():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # CAMBIO: Agregamos MAX(m.fecha_hora) al SELECT
        sql_query = """
        WITH UltimasEjecuciones AS (
            SELECT id_escenario, MAX(id_ejecucion) AS ultima_id_ejecucion
            FROM ejecucion_simulacion
            GROUP BY id_escenario
        )
        SELECT
            e.nombre AS escenario,
            AVG(m.latencia_ms) AS latencia_promedio,
            SUM(m.datos_enviados_kb) AS datos_totales,
            SUM(m.consumo_energia_wh) AS energia_total,
            COUNT(CASE WHEN m.procesado_en_edge = TRUE THEN 1 END) AS filtrados,
            COUNT(CASE WHEN m.datos_enviados_kb > 0 THEN 1 END) AS enviados,
            MAX(m.fecha_hora) AS ultima_actualizacion  -- Nueva columna
        FROM metrica_simulacion m
        JOIN ejecucion_simulacion ej ON m.id_ejecucion = ej.id_ejecucion
        JOIN escenario e ON ej.id_escenario = e.id_escenario
        WHERE ej.id_ejecucion IN (SELECT ultima_id_ejecucion FROM UltimasEjecuciones)
        GROUP BY e.nombre;
        """

        cursor.execute(sql_query)
        rows = cursor.fetchall()
        
        resultados = {}
        for row in rows:
            # Obtenemos el objeto datetime original de la base de datos
            fecha_obj = row[6]
            
            # CAMBIO: Formateamos la fecha aquí mismo en Python.
            # %d/%m/%Y = día/mes/año
            # %H:%M:%S = hora:minuto:segundo (formato 24h)
            fecha_formateada = fecha_obj.strftime("%d/%m/%Y, %H:%M:%S")

            resultados[row[0]] = {
                "latencia": float(row[1]),
                "datos": float(row[2]),
                "energia": float(row[3]),
                "filtrados": int(row[4]),
                "enviados": int(row[5]),
                "fecha": fecha_formateada  # Enviamos el TEXTO listo
            }

        cursor.close()
        conn.close()
        return jsonify(resultados)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)