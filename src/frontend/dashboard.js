document.addEventListener("DOMContentLoaded", () => {
  const API_URL = "http://127.0.0.1:5000/api/datos/resumen";

  async function cargarDatos() {
    try {
      const res = await fetch(API_URL);
      const data = await res.json();
      actualizarUI(data);
      crearGraficos(data);
    } catch (e) {
      console.error(e);
    }
  }

  function actualizarUI(data) {
    // Cloud
    document.getElementById("cloud-latencia").textContent =
      data.Cloud.latencia.toFixed(2) + " ms";
    document.getElementById("cloud-energia").textContent =
      data.Cloud.energia.toFixed(4) + " Wh";
    document.getElementById("cloud-datos").textContent =
      data.Cloud.datos.toFixed(2) + " KB";
    document.getElementById("cloud-paquetes").textContent = data.Cloud.enviados;

    // CAMBIO: Asignar directo el texto que viene de Python (sin conversiones)
    document.getElementById("cloud-fecha").textContent = data.Cloud.fecha;

    // Edge
    document.getElementById("edge-latencia").textContent =
      data.Edge.latencia.toFixed(2) + " ms";
    document.getElementById("edge-energia").textContent =
      data.Edge.energia.toFixed(4) + " Wh";
    document.getElementById("edge-datos").textContent =
      data.Edge.datos.toFixed(2) + " KB";
    document.getElementById("edge-filtrados").textContent = data.Edge.filtrados;

    // CAMBIO: Asignar directo el texto que viene de Python
    document.getElementById("edge-fecha").textContent = data.Edge.fecha;
  }

  function crearGraficos(data) {
    new Chart(document.getElementById("energiaChart"), {
      type: "bar",
      data: {
        labels: ["Cloud", "Edge"],
        datasets: [
          {
            label: "Energía (Wh)",
            data: [data.Cloud.energia, data.Edge.energia],
            backgroundColor: ["#e74c3c", "#2ecc71"],
          },
        ],
      },
    });

    new Chart(document.getElementById("latenciaChart"), {
      type: "bar",
      data: {
        labels: ["Cloud", "Edge"],
        datasets: [
          {
            label: "Latencia (ms)",
            data: [data.Cloud.latencia, data.Edge.latencia],
            backgroundColor: ["#3498db", "#f1c40f"],
          },
        ],
      },
    });
  }

  cargarDatos();
});
