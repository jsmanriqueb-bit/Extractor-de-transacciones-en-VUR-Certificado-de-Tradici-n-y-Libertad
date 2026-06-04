# -*- coding: utf-8 -*-
"""
Script: extractor_folios.py
Descripción: Extractor catastral adaptado para formatos tradicionales y VUR.
             Incluye limpieza de conceptos y escaneo profundo (recursivo) de subcarpetas.
"""

import os
import re
import tkinter as tk
from tkinter import filedialog
import pandas as pd

try:
    import pdfplumber
    PDF_READER = "pdfplumber"
except ImportError:
    try:
        import pypdf
        PDF_READER = "pypdf"
    except ImportError:
        PDF_READER = "none"

def seleccionar_carpeta():
    """Abre una ventana para seleccionar la carpeta raíz con los PDFs."""
    root = tk.Tk()
    root.withdraw() 
    root.attributes('-topmost', True) 
    print("Por favor, selecciona la carpeta principal en la ventana emergente...")
    return filedialog.askdirectory(title="Seleccionar carpeta raíz con Certificados PDF")

def extraer_texto_pdf(ruta_pdf):
    """Lee el archivo PDF y extrae todo su contenido de texto."""
    texto_completo = ""
    if PDF_READER == "pdfplumber":
        with pdfplumber.open(ruta_pdf) as pdf:
            for pagina in pdf.pages:
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto_completo += texto_pagina + "\n"
    elif PDF_READER == "pypdf":
        reader = pypdf.PdfReader(ruta_pdf)
        for pagina in reader.pages:
            texto_pagina = pagina.extract_text()
            if texto_pagina:
                texto_completo += texto_pagina + "\n"
    else:
        raise ImportError("Se requiere 'pdfplumber' o 'pypdf'. Instálalas con: pip install pdfplumber pypdf")
    return texto_completo

def parse_colombian_number(num_str):
    """Limpia los números interpretando correctamente puntos de miles y decimales."""
    if not num_str:
        return 0.0
    num_str = re.sub(r'\s+', '', num_str) 
    
    if '.' in num_str and ',' in num_str:
        num_str = num_str.replace('.', '').replace(',', '.')
    elif ',' in num_str:
        num_str = num_str.replace(',', '.')
    elif '.' in num_str:
        parts = num_str.split('.')
        if len(parts) == 2 and len(parts[1]) == 3:
            num_str = num_str.replace('.', '')
    try:
        return float(num_str)
    except ValueError:
        return 0.0

def extraer_area_juridica(texto_encabezado):
    """Busca hectáreas y m2 en el encabezado y los fusiona en Hectáreas totales."""
    match_ha = re.search(r'\(?\s*(\d+[\.,]?\d*)\s*\)?\s*(?:HAS?\.?|HECT[AÁ]REAS?)', texto_encabezado, re.IGNORECASE)
    match_m2 = re.search(r'\(?\s*(\d+[\.,]?\d*)\s*\)?\s*(?:M2\.?|MT2\.?|MTS2\.?|METROS\s+CUADRADOS)', texto_encabezado, re.IGNORECASE)
    
    val_ha = parse_colombian_number(match_ha.group(1)) if match_ha else 0.0
    val_m2 = parse_colombian_number(match_m2.group(1)) if match_m2 else 0.0
    
    if val_ha > 0 or val_m2 > 0:
        if val_ha > 0 and val_m2 > 0:
            total_ha = val_ha + (val_m2 / 10000.0)
            return f"{total_ha} Hectáreas"
        elif val_ha > 0:
            return f"{val_ha} Hectáreas"
        else: 
            return f"{val_m2} m2"
    
    return "NO ESPECIFICADA"

def limpiar_concepto_transaccion(concepto_texto):
    """Limpia el concepto eliminando códigos iniciales, áreas y textos entre paréntesis."""
    if not concepto_texto:
        return ""
    texto = re.sub(r'^\d+\s+', '', concepto_texto)
    texto = re.sub(r'\([^)]*\)', '', texto)
    texto = re.sub(r'[\d\.,]+\s*(?:M2|MT2|MTS2|METROS\s+CUADRADOS|HECT[AÁ]REAS|HECTAREAS|HA)\b', '', texto, flags=re.IGNORECASE)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto

def analizar_folio(texto_pdf, nombre_archivo):
    """Aplica Regex para extraer los datos adaptados a la nueva estructura de áreas y formato VUR."""
    registros = []
    
    match_depto = re.search(r'Departamento:\s*(.*?)(?=\s*Referencia Catastral Anterior|\n|$)', texto_pdf, re.IGNORECASE)
    departamento = match_depto.group(1).strip() if match_depto else "NO REPORTA"

    match_municipio = re.search(r'Municipio:\s*(.*?)(?=\s*C[ée]dula Catastral|\n|$)', texto_pdf, re.IGNORECASE)
    if not match_municipio:
        match_municipio = re.search(r'(?:Círculo de|Oficina de Registro de Instrumentos Públicos de|Oficina de Registro de):\s*([A-Za-zÀ-ÿ\s]+)', texto_pdf, re.IGNORECASE)
    municipio = match_municipio.group(1).strip().split('\n')[0] if match_municipio else "NO ENCONTRADO"

    match_vereda = re.search(r'Vereda:\s*(.*?)(?=\s*Nupre|\n|$)', texto_pdf, re.IGNORECASE)
    vereda = match_vereda.group(1).strip() if match_vereda else "NO REPORTA"

    match_ref = re.search(r'Referencia Catastral:\s*([\d]+)', texto_pdf, re.IGNORECASE)
    ref_catastral = match_ref.group(1).strip() if match_ref else "NO REPORTA"

    match_dir = re.search(r'Direcci[óo]n Actual del Inmueble:\s*([^\n]+)', texto_pdf, re.IGNORECASE)
    nombre_vur = match_dir.group(1).strip() if match_dir else "NO REPORTA"
    
    match_fmi = re.search(r'(?:N[°º]\s*Matrícula Inmobiliar[ií]a:|Matrícula Inmobiliaria No:|Nro\s*Matrícula|Folio de Matrícula):\s*([\d-]+)', texto_pdf, re.IGNORECASE)
    if match_fmi:
        fmi = match_fmi.group(1).strip()
    else:
        match_fmi_fallback = re.search(r'\b\d{3}-\d+\b', texto_pdf)
        fmi = match_fmi_fallback.group(0).strip() if match_fmi_fallback else "NO ENCONTRADO"

    bloques_anotacion = re.split(r'ANOTACION:\s*Nro', texto_pdf, flags=re.IGNORECASE)
    encabezado = bloques_anotacion[0]
    anotaciones = bloques_anotacion[1:]
    
    area_juridica = extraer_area_juridica(encabezado)
    anotaciones_validas = []

    for i, bloque in enumerate(anotaciones, start=1):
        texto_bloque = "ANOTACION: Nro " + bloque
        tiene_valor = re.search(r'VALOR ACTO:\s*\$\s*([\d\.,]+)', texto_bloque, re.IGNORECASE)
        
        if tiene_valor:
            match_num = re.search(r'^\s*(\d+)', bloque)
            num_anotacion = match_num.group(1) if match_num else str(i)
            
            match_fecha = re.search(r'Fecha:\s*([\d-]+)', texto_bloque, re.IGNORECASE)
            fecha = match_fecha.group(1) if match_fecha else ""
            
            match_doc = re.search(r'Doc:\s*(.*)', texto_bloque, re.IGNORECASE)
            doc_escritura = match_doc.group(1).strip() if match_doc else ""
            
            match_concepto = re.search(r'ESPECIFICACION:\s*(.*)', texto_bloque, re.IGNORECASE)
            concepto_completo = match_concepto.group(1).strip() if match_concepto else ""
            concepto_transaccion = limpiar_concepto_transaccion(concepto_completo)
            
            valor_str = tiene_valor.group(1)
            valor_limpio = valor_str.replace('.', '').replace(',', '.')
            try:
                cuanto = float(valor_limpio)
            except ValueError:
                cuanto = valor_str 
            
            match_area_anotacion = re.search(r'([\d\.,]+\s*(?:M2|MT2|MTS2|METROS\s+CUADRADOS|HECTÁREAS|HECTAREAS|HA))\b', texto_bloque, re.IGNORECASE)
            area_anotacion = match_area_anotacion.group(1).strip() if match_area_anotacion else "NO REPORTA"
            
            anotaciones_validas.append({
                "Departamento": departamento,
                "Municipio": municipio,
                "Vereda": vereda,
                "Referencia Catastral": ref_catastral,
                "Nombre VUR": nombre_vur,
                "FMI": fmi,
                "PRESENTA VENTAS (SI / NO)?": "SI",
                "FECHA": fecha,
                "Concepto completo": concepto_completo,
                "Concepto de transacción": concepto_transaccion,
                "CUANTO": cuanto,
                "Área de anotación": area_anotacion,
                "Área jurídica": area_juridica,
                "No Anotacion": num_anotacion,
                "DOC (ESCRITURA)": doc_escritura
            })
            
    if anotaciones_validas:
        registros.extend(anotaciones_validas)
    else:
        registros.append({
            "Departamento": departamento, "Municipio": municipio, "Vereda": vereda, 
            "Referencia Catastral": ref_catastral, "Nombre VUR": nombre_vur,
            "FMI": fmi, "PRESENTA VENTAS (SI / NO)?": "NO",
            "FECHA": "", "Concepto completo": "Sin transacciones con cuantía reportadas",
            "Concepto de transacción": "", "CUANTO": None,
            "Área de anotación": "NO REPORTA", "Área jurídica": area_juridica, "No Anotacion": "", "DOC (ESCRITURA)": ""
        })
        
    return registros

def main():
    print("=== EXTRACTOR INTELIGENTE DE CERTIFICADOS (BÚSQUEDA PROFUNDA) ===")
    ruta_carpeta_raiz = seleccionar_carpeta()
    if not ruta_carpeta_raiz:
        print("No se seleccionó ninguna carpeta. Programa terminado.")
        return
        
    print(f"Buscando PDFs en la carpeta principal y en TODAS sus subcarpetas...\nDirectorio raíz: {ruta_carpeta_raiz}\n")
    
    # NUEVO: Lista para almacenar tuplas con (nombre_del_archivo, ruta_completa_del_archivo)
    archivos_pdf = []
    
    # os.walk recorre la carpeta raíz y entra a todas las subcarpetas de manera recursiva
    for raiz, subcarpetas, archivos in os.walk(ruta_carpeta_raiz):
        for archivo in archivos:
            if archivo.lower().endswith('.pdf'):
                ruta_completa = os.path.join(raiz, archivo)
                archivos_pdf.append((archivo, ruta_completa))
                
    if not archivos_pdf:
        print("No se encontraron archivos .pdf en la carpeta ni en sus subcarpetas.")
        return
        
    print(f"¡Se encontraron {len(archivos_pdf)} archivos PDF en total! Iniciando extracción...\n")
    todo_el_data_pool = []
    
    # Ahora iteramos sobre la lista de tuplas que contiene la ruta exacta de cada PDF
    for index, (archivo, ruta_completa) in enumerate(archivos_pdf, start=1):
        try:
            texto_extraido = extraer_texto_pdf(ruta_completa)
            # Pasamos el nombre del archivo para los logs, pero usamos la ruta completa para leerlo
            datos_archivo = analizar_folio(texto_extraido, archivo)
            todo_el_data_pool.extend(datos_archivo)
            print(f"[{index}/{len(archivos_pdf)}] Procesado con éxito: {archivo}")
        except Exception as e:
            print(f"❌ Error procesando el archivo {archivo}: {str(e)}")
            todo_el_data_pool.append({
                "Departamento": "ERROR", "Municipio": "ERROR LECTURA", "Vereda": "ERROR", 
                "Referencia Catastral": "ERROR", "Nombre VUR": "ERROR",
                "FMI": archivo, "PRESENTA VENTAS (SI / NO)?": "ERROR",
                "FECHA": "", "Concepto completo": "No se pudo procesar el PDF",
                "Concepto de transacción": "ERROR", "CUANTO": None,
                "Área de anotación": "ERROR", "Área jurídica": "ERROR", "No Anotacion": "", "DOC (ESCRITURA)": ""
            })

    columnas_ordenadas = [
        "Departamento", "Municipio", "Vereda", "Referencia Catastral", "Nombre VUR", 
        "FMI", "PRESENTA VENTAS (SI / NO)?", "FECHA", 
        "Concepto completo", "Concepto de transacción", "CUANTO", 
        "Área de anotación", "Área jurídica", "No Anotacion", "DOC (ESCRITURA)"
    ]
    
    df = pd.DataFrame(todo_el_data_pool)
    df = df.reindex(columns=columnas_ordenadas)
    
    # El archivo final se guardará en la carpeta raíz (la primera que seleccionaste)
    nombre_salida = "Resultado_Analisis_Masivo.xlsx"
    ruta_salida = os.path.join(ruta_carpeta_raiz, nombre_salida)
    
    try:
        df.to_excel(ruta_salida, index=False, engine='openpyxl')
        print(f"\n¡Proceso masivo completado! 🎉 \nEl Excel con todos los datos consolidados se guardó en:\n{ruta_salida}")
    except Exception as e:
        print(f"❌ Error al guardar el archivo de Excel: {str(e)}")

if __name__ == "__main__":
    main()