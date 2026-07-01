import sqlite3
import csv
import re
import inicializar_db

def conectar_db():
    return sqlite3.connect('botica.db')

def cargar_migracion():
    # Asegurar que las tablas existan antes de insertar datos
    inicializar_db.inicializar_base_datos()
    
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # --- 1. PROCESAR EL ARCHIVO CSV DE ILLARLI ---
    print("Iniciando lectura del archivo CSV de Illarli...")
    productos_cargados = 0
    
    try:
        with open('REPORTE_STOCK (6)(reportStockProductos) - REPORTE_STOCK (6)(reportStockProductos).csv', 'r', encoding='utf-8') as f_csv:
            lector = csv.reader(f_csv)
            
            # Saltar la cabecera sucia verificando el primer elemento de la lista
            for fila in lector:
                if fila and fila[0].strip() == 'Nº':
                    break
            
            # Leer fila por fila usando los índices matemáticos corregidos
            for fila in lector:
                if len(fila) < 15:
                    continue
                
                num_str = fila[0].strip()
                if not num_str.isdigit():
                    continue # Ignorar líneas decorativas o subtotales
                
                codigo_barras = fila[1].strip()         # Columna 'Código'
                nombre_producto_ill = fila[2].strip().upper() # Columna 'Producto'
                
                if not codigo_barras:
                    continue
                
                try:
                    stock = int(fila[11].strip())       # Columna 'Stock'
                except ValueError:
                    stock = 0
                    
                try:
                    costo_u = float(fila[12].replace(',', '.').strip()) # Columna 'Costo U.'
                except ValueError:
                    costo_u = 0.0
                    
                try:
                    precio_u = float(fila[14].replace(',', '.').strip()) # Columna 'Precio U.' (PVP)
                except ValueError:
                    precio_u = 0.0
                
                # --- CODIGO EXTRACTOR DE FACTOR DE CONVERSION INTELIGENTE ---
                factor = 1
                # Buscar patrones como "CAJA X 20", "CAJA X20", "X 30", etc.
                match_factor = re.search(r'CAJA\s*X\s*(\d+)|X\s*(\d+)', nombre_producto_ill, re.IGNORECASE)
                if match_factor:
                    # Capturar el grupo correspondiente que contenga el dígito
                    factor_str = match_factor.group(1) or match_factor.group(2)
                    if factor_str:
                        factor = int(factor_str)
                # ------------------------------------------------------------
                
                # Insertar en Productos_Comerciales con código de barras real y factor de conversión
                cursor.execute("""
                    INSERT OR IGNORE INTO Productos_Comerciales (codigo_barras, nombre_comercial, presentacion, factor_conversion) 
                    VALUES (?, ?, ?, ?)
                """, (codigo_barras, nombre_producto_ill, "Sincronizado desde Illarli", factor))
                
                # Obtener el ID asignado a ese producto
                cursor.execute("SELECT id FROM Productos_Comerciales WHERE codigo_barras = ?", (codigo_barras,))
                id_producto = cursor.fetchone()[0]
                
                # Insertar o actualizar el inventario y precios vivos del sistema
                cursor.execute("""
                    INSERT OR REPLACE INTO Inventario_Precios (producto_comercial_id, stock_actual, pvp_caja, pvf_caja, precio_centro_medico) 
                    VALUES (?, ?, ?, ?, ?)
                """, (id_producto, stock, precio_u, costo_u, precio_u))
                
                productos_cargados += 1
                
        print(f"CSV de Illarli procesado con éxito. Se importaron {productos_cargados} productos.")
    except FileNotFoundError:
        print("Error: No se encontró el archivo CSV en la ruta especificada.")

    # --- 2. PROCESAR EL ARCHIVO MARKDOWN (.md) Y REALIZAR EL CRUCE RELACIONAL ---
    print("Iniciando lectura del archivo Markdown para enlazar Principios Activos...")
    enlaces_realizados = 0
    
    try:
        with open('MEDICAMENTOS ACTUALES BOTIQUIN - para combinar1..md', 'r', encoding='utf-8') as f_md:
            contenido = f_md.read()
            
            # Cortar el archivo si se llega a las indicaciones médicas de uso externo
            if "INDICACIONES" in contenido:
                contenido = contenido.split("INDICACIONES")[0]
            
            # Escáner global por expresiones regulares para capturar: NOMBRE (PRINCIPIO ACTIVO)
            matches = re.findall(r'([A-ZÁÉÍÓÚÑa-záéíóúñ0-9\s–\-]+?)\s*\(([^)]+)\)', contenido)
            
            for marca_raw, generico_raw in matches:
                marca = marca_raw.strip().upper()
                generico_completo = generico_raw.strip().upper()
                
                # Limpiar ruidos del documento maestro
                marca = marca.replace('NUEVO', '').replace('PEDIR', '').strip()
                
                # Separar el principio activo de su concentración si aplica
                partes_gen = generico_completo.split()
                if len(partes_gen) > 1 and any(x in partes_gen[-1] for x in ['MG', 'GR', '%', 'UI', 'ML']):
                    concentracion = partes_gen[-1]
                    nombre_generico = " ".join(partes_gen[:-1])
                else:
                    nombre_generico = generico_completo
                    concentracion = "N/A"
                
                # Guardar el Principio Activo de forma única
                cursor.execute("""
                    INSERT OR IGNORE INTO Principios_Activos (nombre_generico, concentracion)
                    VALUES (?, ?)
                """, (nombre_generico, concentracion))
                
                # Recuperar el ID del principio activo
                cursor.execute("SELECT id FROM Principios_Activos WHERE nombre_generico = ? AND concentracion = ?", (nombre_generico, concentracion))
                id_generico = cursor.fetchone()[0]
                
                # Cruzar relacionalmente actualizando los productos importados de Illarli
                cursor.execute("""
                    UPDATE Productos_Comerciales 
                    SET principio_activo_id = ? 
                    WHERE nombre_comercial LIKE ? AND principio_activo_id IS NULL
                """, (id_generico, f"%{marca}%"))
                
                if cursor.rowcount > 0:
                    enlaces_realizados += cursor.rowcount
                    
        print(f"Markdown procesado con éxito. Se vincularon {enlaces_realizados} productos con su componente genérico.")
    except FileNotFoundError:
        print("Error: No se encontró el archivo Markdown en la ruta especificada.")
    
    conexion.commit()
    conexion.close()
    print("¡Fase de Carga Inicial completada con éxito real y relaciones consistentes!")

if __name__ == '__main__':
    cargar_migracion()