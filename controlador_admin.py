import os
import shutil
import sqlite3
import sys
from datetime import datetime

def _db_ruta_destino():
    if getattr(sys, 'frozen', False):
        return os.path.join(os.path.dirname(sys.executable), 'botica.db')
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'botica.db')

def conectar_db():
    ruta = _db_ruta_destino()
    if not os.path.exists(ruta) and getattr(sys, 'frozen', False):
        origen = os.path.join(sys._MEIPASS, 'botica.db')
        if os.path.exists(origen):
            shutil.copy2(origen, ruta)
    return sqlite3.connect(ruta)

# ==========================================
# MÓDULO 4: AUTENTICACIÓN (LOGIN)
# ==========================================

def verificar_login(usuario, password):
    """
    RF4.x Autenticación de usuarios contra tabla Usuarios.
    Retorna (True, nombre_mostrar) si las credenciales son válidas,
    (False, None) en caso contrario.
    """
    try:
        conexion = conectar_db()
        cursor = conexion.cursor()
        cursor.execute("SELECT nombre_mostrar, activo FROM Usuarios WHERE usuario = ? AND password_hash = ?",
                       (usuario, password))
        resultado = cursor.fetchone()
        conexion.close()
        if resultado and resultado[1] == 1:
            return True, resultado[0]
    except sqlite3.OperationalError:
        pass
    return False, None

# ==========================================
# MÓDULO 3: INTELIGENCIA DE NEGOCIOS (CONSULTAS)
# ==========================================

def consultar_medicamentos_avanzado(termino="", casa_id=None, solo_bonificados=False,
                                    orden_campo=None, orden_direccion=None):
    """
    RF3.1 Búsqueda Dual Inteligente, RF3.2 Comparativa y RF3.5 Filtros Dinámicos.
    Busca por nombre comercial o genérico y retorna una matriz estructurada con costos reales.
    """
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Consulta base con cruces relacionales (JOINs) complejos
    query = """
        SELECT 
            p.id,
            p.codigo_barras,
            p.nombre_comercial,
            gen.nombre_generico,
            COALESCE(inv.concentracion_producto, gen.concentracion) AS concentracion,
            d.nombre_casa,
            inv.stock_actual,
            inv.pvp_caja,
            inv.pvf_caja,
            inv.precio_centro_medico,
            u_compra.nombre_unidad AS unidad_compra,
            u_venta.nombre_unidad AS unidad_venta,
            p.factor_conversion,
            -- Subconsulta para verificar si su ultima compra registrada tuvo bonificacion (RF3.3)
            (SELECT CASE WHEN h.cantidad_bonificada > 0 THEN 'SÍ' ELSE 'NO' END 
             FROM Historial_Compras_Facturas h 
             WHERE h.producto_comercial_id = p.id 
             ORDER BY h.id DESC LIMIT 1) AS ultima_bonificacion,
            -- Subconsulta para extraer el ultimo costo unitario real neto calculado
            (SELECT h.costo_unitario_real 
             FROM Historial_Compras_Facturas h 
             WHERE h.producto_comercial_id = p.id 
             ORDER BY h.id DESC LIMIT 1) AS costo_real_neto,
            -- RF4.3 Trazabilidad: lote activo de la ultima compra
            (SELECT h.lote 
             FROM Historial_Compras_Facturas h 
             WHERE h.producto_comercial_id = p.id 
             ORDER BY h.id DESC LIMIT 1) AS ultimo_lote,
            -- RF4.3 Trazabilidad: vencimiento activo de la ultima compra
            COALESCE(inv.fecha_vencimiento, 
                (SELECT h.fecha_vencimiento 
                 FROM Historial_Compras_Facturas h 
                 WHERE h.producto_comercial_id = p.id 
                 ORDER BY h.id DESC LIMIT 1)) AS vencimiento_mostrar,
            -- IVA: porcentaje extraido de facturas o editable manualmente
            p.porcentaje_iva
        FROM Productos_Comerciales p
        JOIN Inventario_Precios inv ON p.id = inv.producto_comercial_id
        LEFT JOIN Principios_Activos gen ON p.principio_activo_id = gen.id
        LEFT JOIN Distribuidoras d ON p.distribuidora_id = d.id
        LEFT JOIN Unidades_Medida u_compra ON p.unidad_compra_id = u_compra.id
        LEFT JOIN Unidades_Medida u_venta ON p.unidad_venta_id = u_venta.id
        WHERE inv.estado_logico = 1 -- RF4.1 Solo productos activos
    """
    
    parametros = []
    
    # Filtro de búsqueda dual inteligente
    if termino:
        query += " AND (p.nombre_comercial LIKE ? OR gen.nombre_generico LIKE ?)"
        parametros.append(f"%{termino.upper()}%")
        parametros.append(f"%{termino.upper()}%")
        
    # Filtro por Casa Comercial / Distribuidora
    if casa_id:
        query += " AND p.distribuidora_id = ?"
        parametros.append(casa_id)
        
    # Filtro por indicador de Bonificaciones
    if solo_bonificados:
        query += """ AND (SELECT h.cantidad_bonificada 
                          FROM Historial_Compras_Facturas h 
                          WHERE h.producto_comercial_id = p.id 
                          ORDER BY h.id DESC LIMIT 1) > 0"""

    # Ordenamiento dinámico por campo + dirección
    MAPA_CAMPOS = {
        "PVF": "inv.pvf_caja",
        "Precio CM": "inv.precio_centro_medico",
        "Costo Real Neto": "costo_real_neto",
        "Stock": "inv.stock_actual",
    }
    if orden_campo and orden_campo in MAPA_CAMPOS and orden_direccion in ("ASC", "DESC"):
        columna_sql = MAPA_CAMPOS[orden_campo]
        query += f" ORDER BY {columna_sql} {orden_direccion}"
    else:
        query += " ORDER BY p.nombre_comercial ASC"

    cursor.execute(query, parametros)
    resultados = cursor.fetchall()
    conexion.close()
    return resultados


# ==========================================
# GESTIÓN ADMINISTRATIVA: MODIFICACIONES Y SEGURIDAD
# ==========================================

def modificar_precio_centro_medico(producto_id, nuevo_precio):
    """
    RF3.4 Ajuste manual de precio de venta con control de RF3.7 (Alerta de margen negativo).
    """
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # 1. Recuperar el último costo real neto guardado en el historial para auditar
    cursor.execute("""
        SELECT costo_unitario_real FROM Historial_Compras_Facturas 
        WHERE producto_comercial_id = ? 
        ORDER BY id DESC LIMIT 1
    """, (producto_id,))
    res_costo = cursor.fetchone()
    
    costo_limite = res_costo[0] if res_costo and res_costo[0] is not None else 0.0
    
    # Validación crítica: Alerta de pérdida financiera
    alerta_perdida = False
    if nuevo_precio < costo_limite:
        alerta_perdida = True
        print(f"[ALERTA DE SEGURIDAD]: El nuevo precio (${nuevo_precio:.2f}) es MENOR al costo real neto (${costo_limite:.2f}). ¡Margen en negativo!")

    # 2. Ejecutar la actualización en caliente
    cursor.execute("""
        UPDATE Inventario_Precios 
        SET precio_centro_medico = ? 
        WHERE producto_comercial_id = ?
    """, (nuevo_precio, producto_id))
    
    conexion.commit()
    conexion.close()
    return True, alerta_perdida


def dar_de_baja_logica(producto_id):
    """
    RF4.1 Eliminación Lógica. Cambia el estado a 0 (Inactivo) para que desaparezca 
    de la vista de la farmacia sin destruir su historial ni registros contables.
    """
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    cursor.execute("""
        UPDATE Inventario_Precios 
        SET estado_logico = 0 
        WHERE producto_comercial_id = ?
    """, (producto_id,))
    
    conexion.commit()
    conexion.close()
    print(f"Producto ID {producto_id} desactivado de la percha lógica.")
    return True


# ==========================================
# EDICIÓN MULTICAMPO DE PRODUCTO (Modal EditarProductoDialog)
# ==========================================

def actualizar_producto(producto_id, stock=None, concentracion=None, u_compra_id=None,
                        u_venta_id=None, pvf=None, precio_cm=None, fecha_vencimiento=None,
                        porcentaje_iva=None):
    """
    Actualiza múltiples campos de un producto en una sola transacción.
    Solo actualiza los campos que no sean None.
    Retorna True si se realizó al menos un cambio.
    """
    conexion = conectar_db()
    cursor = conexion.cursor()

    updates_inv = []
    params_inv = []
    if stock is not None:
        updates_inv.append("stock_actual = ?")
        params_inv.append(stock)
    if concentracion is not None:
        updates_inv.append("concentracion_producto = ?")
        params_inv.append(concentracion)
    if pvf is not None:
        updates_inv.append("pvf_caja = ?")
        params_inv.append(pvf)
    if fecha_vencimiento is not None:
        updates_inv.append("fecha_vencimiento = ?")
        params_inv.append(fecha_vencimiento)

    if updates_inv:
        params_inv.append(producto_id)
        cursor.execute("UPDATE Inventario_Precios SET %s WHERE producto_comercial_id = ?" % ", ".join(updates_inv), params_inv)

    updates_prod = []
    params_prod = []
    if u_compra_id is not None:
        updates_prod.append("unidad_compra_id = ?")
        params_prod.append(u_compra_id)
    if u_venta_id is not None:
        updates_prod.append("unidad_venta_id = ?")
        params_prod.append(u_venta_id)
    if porcentaje_iva is not None:
        updates_prod.append("porcentaje_iva = ?")
        params_prod.append(porcentaje_iva)

    if updates_prod:
        params_prod.append(producto_id)
        cursor.execute("UPDATE Productos_Comerciales SET %s WHERE id = ?" % ", ".join(updates_prod), params_prod)

    conexion.commit()
    conexion.close()

    # Precio CM con validación de margen (RF3.7)
    if precio_cm is not None:
        modificar_precio_centro_medico(producto_id, precio_cm)

    return True


# ==========================================
# MÓDULO 1 Y 3: INGRESOS MANUALES (FARMANLACE / EXCEPCIONES)
# ==========================================

def registrar_compra_manual(codigo_barras, nombre, presentacion, generico_id, casa_id, 
                            u_compra_id, u_venta_id, factor, total_pagado, cant_facturada, cant_bonificada, num_factura, aplica_iva=0, porcentaje_iva=0):
    """
    RF3.6 Ingreso Manual de Compras. Pensado para Farmaenlace (correos sin XML) o ingresos de emergencia.
    """
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    fecha_hoy = datetime.now().strftime("%d/%m/%Y")
    
    # 1. Insertar o actualizar el Producto Comercial basándose en el código de barras único
    cursor.execute("SELECT id FROM Productos_Comerciales WHERE codigo_barras = ?", (codigo_barras,))
    resultado = cursor.fetchone()
    
    if resultado:
        id_producto = resultado[0]
        cursor.execute("""
            UPDATE Productos_Comerciales 
            SET nombre_comercial = ?, presentacion = ?, principio_activo_id = ?, distribuidora_id = ?, 
                unidad_compra_id = ?, unidad_venta_id = ?, factor_conversion = ?, aplica_iva = ?,
                porcentaje_iva = ?
            WHERE id = ?
        """, 
        (nombre.upper(), presentacion, generico_id, casa_id, u_compra_id, u_venta_id, factor, aplica_iva, porcentaje_iva, id_producto))
    else:
        cursor.execute("""
            INSERT INTO Productos_Comerciales 
            (codigo_barras, nombre_comercial, presentacion, principio_activo_id, distribuidora_id, unidad_compra_id, unidad_venta_id, factor_conversion, aplica_iva, porcentaje_iva)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (codigo_barras, nombre.upper(), presentacion, generico_id, casa_id, u_compra_id, u_venta_id, factor, aplica_iva, porcentaje_iva))
        id_producto = cursor.lastrowid
        
        # Inicializar inventario si es totalmente nuevo
        cursor.execute("INSERT OR IGNORE INTO Inventario_Precios (producto_comercial_id, stock_actual) VALUES (?, 0)", (id_producto,))

    # 2. Calcular matemáticamente el Costo Unitario Real Neto aplicando el factor de empaque
    total_unidades_recibidas = (cant_facturada + cant_bonificada) * factor
    costo_unitario_real_neto = total_pagado / total_unidades_recibidas if total_unidades_recibidas > 0 else 0.0

    # 3. Guardar el precio de costo unitario referencial calculado en el inventario activo
    cursor.execute("""
        UPDATE Inventario_Precios 
        SET pvf_caja = ? 
        WHERE producto_comercial_id = ?
    """, (total_pagado / (cant_facturada if cant_facturada > 0 else 1), id_producto))

    # 4. Inyectar al Historial Financiero (RF4.2)
    cursor.execute("""
        INSERT INTO Historial_Compras_Facturas 
        (producto_comercial_id, numero_factura, fecha_compra, lote, fecha_vencimiento, 
         cantidad_facturada, cantidad_bonificada, porcentaje_descuento, total_pagado_neto, costo_unitario_real)
        VALUES (?, ?, ?, 'MANUAL', 'N/A', ?, ?, 0.0, ?, ?)
    """, (id_producto, num_factura, fecha_hoy, cant_facturada, cant_bonificada, total_pagado, costo_unitario_real_neto))
    
    conexion.commit()
    conexion.close()
    print(f"Exito: Compra manual del producto {nombre.upper()} registrada de forma consistente.")
    return True

# ==========================================
# CATÁLOGOS AUXILIARES (Para llenar ComboBoxes/Listas Desplegables en la interfaz)
# ==========================================

def obtener_cataligo_casas():
    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre_casa FROM Distribuidoras ORDER BY nombre_casa ASC")
    datos = cursor.fetchall()
    conexion.close()
    return datos

def obtener_cataligo_genericos():
    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre_generico || ' (' || concentracion || ')' FROM Principios_Activos ORDER BY nombre_generico ASC")
    datos = cursor.fetchall()
    conexion.close()
    return datos

def obtener_cataligo_unidades():
    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre_unidad FROM Unidades_Medida ORDER BY nombre_unidad ASC")
    datos = cursor.fetchall()
    conexion.close()
    return datos

if __name__ == '__main__':
    from datetime import datetime
    print("Ejecutando simulación de consulta administrativa...")
    
    # Probar buscador dual inteligente (Buscando "Ketorolaco" o marcas similares)
    resultados_busqueda = consultar_medicamentos_avanzado(termino="Ketorolaco")
    print(f"Se encontraron {len(resultados_busqueda)} coincidencias comerciales para la consulta.")
    
    if resultados_busqueda:
        primer_prod = resultados_busqueda[0]
        print(f"Muestra -> Producto: {primer_prod[2]} | Genérico: {primer_prod[3]} | Costo Real Neto: ${primer_prod[14]}")