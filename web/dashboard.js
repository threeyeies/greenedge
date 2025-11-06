// dashboard.js

// Esperar a que todo el contenido del DOM esté cargado antes de ejecutar el script
document.addEventListener("DOMContentLoaded", () => {
  // URL de la API de Flask que creamos
  const API_URL = "http://127.0.0.1:5000/api/datos/resumen";

  // Función principal para cargar los datos
  async function cargarDatosDelDashboard() {
    try {
      const response = await fetch(API_URL);
      if (!response.ok) {
        throw new Error(`Error HTTP: ${response.status}`);
      }
      const datos = await response.json();

      // Una vez que tenemos los datos, actualizamos la UI
      actualizarEstadisticas(datos);
      crearGraficos(datos);
    } catch (error) {
      console.error("Error al cargar los datos del dashboard:", error);
      alert(
        "No se pudieron cargar los datos. ¿Está el 'api_server.py' corriendo?"
      );
    }
  }

  // Función para actualizar las tarjetas de estadísticas
  function actualizarEstadisticas(datos) {
    // Datos de Cloud
    document.getElementById(
      "cloud-latencia"
    ).textContent = `${datos.Cloud.latencia_promedio_ms.toFixed(2)} ms`;
    document.getElementById(
      "cloud-energia"
    ).textContent = `${datos.Cloud.energia_total_wh.toFixed(4)} Wh`;
    document.getElementById(
      "cloud-datos"
    ).textContent = `${datos.Cloud.datos_totales_enviados_kb.toFixed(2)} KB`;
    document.getElementById("cloud-paquetes").textContent =
      datos.Cloud.paquetes_enviados_nube;

    // Datos de Edge
    document.getElementById(
      "edge-latencia"
    ).textContent = `${datos.Edge.latencia_promedio_ms.toFixed(2)} ms`;
    document.getElementById(
      "edge-energia"
    ).textContent = `${datos.Edge.energia_total_wh.toFixed(4)} Wh`;
    document.getElementById(
      "edge-datos"
    ).textContent = `${datos.Edge.datos_totales_enviados_kb.toFixed(2)} KB`;
    document.getElementById("edge-filtrados").textContent =
      datos.Edge.paquetes_filtrados;
  }

  // Función para crear los gráficos con Chart.js
  function crearGraficos(datos) {
    // Gráfico 1: Energía
    const ctxEnergia = document.getElementById("energiaChart").getContext("2d");
    new Chart(ctxEnergia, {
      type: "bar", // Gráfico de barras
      data: {
        labels: ["Cloud", "Edge"],
        datasets: [
          {
            label: "Consumo Total de Energía (Wh)",
            data: [datos.Cloud.energia_total_wh, datos.Edge.energia_total_wh],
            backgroundColor: [
              "rgba(231, 76, 60, 0.6)", // Rojo
              "rgba(46, 204, 113, 0.6)", // Verde
            ],
            borderColor: ["rgba(231, 76, 60, 1)", "rgba(46, 204, 113, 1)"],
            borderWidth: 1,
          },
        ],
      },
      options: {
        scales: { y: { beginAtZero: true } },
      },
    });

    // Gráfico 2: Latencia
    const ctxLatencia = document
      .getElementById("latenciaChart")
      .getContext("2d");
    new Chart(ctxLatencia, {
      type: "bar", // Gráfico de barras
      data: {
        labels: ["Cloud", "Edge"],
        datasets: [
          {
            label: "Latencia Promedio (ms)",
            data: [
              datos.Cloud.latencia_promedio_ms,
              datos.Edge.latencia_promedio_ms,
            ],
            backgroundColor: [
              "rgba(52, 152, 219, 0.6)", // Azul
              "rgba(241, 196, 15, 0.6)", // Amarillo
            ],
            borderColor: ["rgba(52, 152, 219, 1)", "rgba(241, 196, 15, 1)"],
            borderWidth: 1,
          },
        ],
      },
      options: {
        scales: { y: { beginAtZero: true } },
      },
    });
  }

  // --- Iniciar la carga de datos ---
  cargarDatosDelDashboard();
});
