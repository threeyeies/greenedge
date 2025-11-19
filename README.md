# GreenEdge: Optimización Energética en IoT con Edge y Cloud Computing

**Versión:** 1.0-Final  
**Estado:** Completado  
**Desarrollado en:** Fedora Linux 42 / Ubuntu

## 📋 Descripción del Proyecto

**GreenEdge** es un sistema de simulación diseñado para comparar el rendimiento y el consumo energético entre dos arquitecturas de procesamiento de datos IoT: **Cloud Computing** (procesamiento centralizado) y **Edge Computing** (procesamiento en el borde).

El proyecto utiliza scripts de Python para generar tráfico de red basado en métricas reales de Cisco Packet Tracer, almacena los resultados en una base de datos PostgreSQL y visualiza las métricas generadas a través de un Dashboard Web.

### Hipótesis Validada

El procesamiento en el Borde (Edge) reduce significativamente la latencia y el consumo energético total en comparación con el envío masivo de datos a la Nube.

---

## 🚀 Estructura del Repositorio

```text
/greenedge
├── /documentation
│ ├── Entregable_03_Acta_Constitucion.pdf
│ ├── ...
│ └── Entregable_23_Plan_de_Cierre.pdf
├── /simulation_base
│ ├── greenedge_topology.pkt
│ └── packet_tracer_metrics.txt
├── /database
│ ├── create_schema.sql
│ └── final_backup.sql
├── /src
│ ├── /backend
│ │ ├── api_server.py
│ │ └── simulacion_greenedge.py
│ ├── /frontend
│ │ ├── index.html
│ │ └── dashboard.js
│ └── requirements.txt
└── README.md
```
