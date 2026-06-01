# Extractor-de-transacciones-en-VUR-Certificado-de-Tradici-n-y-Libertad
Script en Python para la extracción automatizada y estructuración de datos económicos y físicos (áreas) a partir de Certificados de Tradición y Libertad o VUR en formato PDF.
# Extractor Inteligente de Certificados de Tradición y Libertad (Folios de Matrícula Inmobiliaria) 🇨🇴 🏗️

Este repositorio contiene una herramienta automatizada desarrollada en **Python** diseñada para optimizar los procesos de estudios de mercado inmobiliario, avalúos masivos y análisis catastral. El script procesa lotes masivos de Certificados de Tradición y Libertad (Folios de Matrícula) en formato PDF, extrae la información clave del encabezado y de las anotaciones con cuantía, y los consolida rigurosamente en un archivo estructurado de Excel (`.xlsx`).

## 🚀 Características Clave

- **Procesamiento Masivo:** Itera de forma automática sobre todos los archivos PDF presentes en una carpeta seleccionada.
- **Interfaz Gráfica Amigable:** Incorpora una ventana emergente del sistema operativo (`tkinter`) para seleccionar la carpeta de trabajo sin necesidad de modificar el código fuente.
- **Filtrado Inteligente de Datos:** Identifica y extrae **únicamente** aquellas anotaciones que presenten un valor de transacción económica (cuantía/valor acto), omitiendo folios o anotaciones sin movimientos.
- **Extracción de Variables Físicas y Jurídicas:** Utiliza Expresiones Regulares (Regex) avanzadas para segregar de forma independiente:
  - Municipio / Oficina de Registro
  - Folio de Matrícula Inmobiliaria (FMI)
  - Fecha del acto y Número de Anotación
  - Especificación / Concepto del acto (Servidumbres, compraventas, hipotecas, etc.)
  - Valor del acto (limpio y transformado a dato numérico para operaciones matemáticas)
  - Áreas reportadas desglosadas en Hectáreas (HA) y Metros Cuadrados (m²).
- **Tolerancia a Fallos:** Implementa control de excepciones (`try-except`). Si un PDF se encuentra corrupto o ilegible, el script lo registra en el reporte final y continúa con los demás archivos sin detener la ejecución.

## 📊 Estructura del Excel de Salida

El archivo generado (`Resultado_Analisis_Folios.xlsx`) cuenta con la siguiente estructura de columnas, lista para análisis estadísticos o cruces con Sistemas de Información Geográfica (SIG):

| municipio | FMI | PRESENTA VENTAS (SI / NO)? | FECHA | CONCEPTO | CUANTO | HA | m2 | No Anotacion | DOC (ESCRITURA) |
| :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- |

## 🛠️ Requisitos e Instalación

Para ejecutar este script en tu entorno local (ej. Visual Studio Code), asegúrate de tener instalado Python 3.x y las dependencias requeridas. 

Puedes instalar las librerías necesarias ejecutando el siguiente comando en tu terminal:

```bash
pip install pandas openpyxl pdfplumber pypdf
