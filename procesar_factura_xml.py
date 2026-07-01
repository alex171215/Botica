import sqlite3
import xml.etree.ElementTree as ET
import os

def conectar_db():
    return sqlite3.connect('botica.db')

def limpiar_namespaces(elemento):
    """
    Recorre recursivamente el XML y elimina los prefijos de esquemas
    y namespaces (ej: {http://...}etiqueta -> etiqueta) para evitar
    errores de lectura en el SRI.
    """
    for elem in elemento.iter():
        if '}' in elem.tag:
            elem.tag = elem.tag.split('}', 1)[1]
    return elemento

def procesar_xml_sri(ruta_xml):
    if not os.path.exists(ruta_xml):
        print(f"Archivo no encontrado: {ruta_xml}")
        return

    print(f"Leyendo factura electronica: {ruta_xml}...")
    conexion = conectar_db()
    cursor = conexion.cursor()

    try:
        # Parsear el archivo XML base
        tree = ET.parse(ruta_xml)
        root = tree.getroot()
        
        # Limpiar los namespaces del archivo contenedor inicial
        root = limpiar_namespaces(root)
        
        # Extraer el XML real embebido en el CDATA si viene envuelto por el SRI
        if root.tag == 'autorizacion':
            comprobante_node = root.find('comprobante')
            if comprobante_node is not None and comprobante_node.text:
                # Convertimos el texto plano del CDATA a nodos XML estructurados
                root = ET.fromstring(comprobante_node.text.strip())
                # Limpiamos los namespaces de la factura interna extraida
                root = limpiar_namespaces(root)

        # 1. EXTRAER DATOS DE LA DISTRIBUIDORA (infoTributaria)
        info_tributaria = root.find('.//infoTributaria')
        if info_tributaria is None:
            print("Error: No se pudo localizar la seccion infoTributaria en el XML.")
            return

        ruc_proveedor = info_tributaria.find('ruc').text.strip()
        nombre_proveedor = info_tributaria.find('razonSocial').text.strip().upper()
        num_factura = f"{info_tributaria.find('estab').text}-{info_tributaria.find('ptoEmi').text}-{info_tributaria.find('secuencial').text}"
        
        info_factura = root.find('.//infoFactura')
        fecha_compra = info_factura.find('fechaEmision').text.strip()

        # Insertar o registrar la distribuidora de forma automatica si no existe
        cursor.execute("""
            INSERT OR IGNORE INTO Distribuidoras (nombre_casa, ruc) 
            VALUES (?, ?)
        """, (nombre_proveedor, ruc_proveedor))
        
        cursor.execute("SELECT id FROM Distribuidoras WHERE ruc = ?", (ruc_proveedor,))
        id_distribuidora = cursor.fetchone()[0]

        print(f"Proveedor: {nombre_proveedor} (RUC: {ruc_proveedor}) | Factura No: {num_factura}")

        # 2. PROCESAR LOS PRODUCTOS (detalles)
        detalles = root.findall('.//detalle')
        items_procesados = 0

        for detalle in detalles:
            # Proteccion: si no encuentra codigoPrincipal intenta usar codigoAuxiliar
            cod_node = detalle.find('codigoPrincipal')
            codigo_principal = cod_node.text.strip() if cod_node is not None else ""
            if not codigo_principal:
                cod_aux_node = detalle.find('codigoAuxiliar')
                codigo_principal = cod_aux_node.text.strip() if cod_aux_node is not None else "SIN_CODIGO"

            descripcion = detalle.find('descripcion').text.strip().upper()
            cantidad_facturada = int(float(detalle.find('cantidad').text.strip()))
            precio_unitario_factura = float(detalle.find('precioUnitario').text.strip())
            descuento_valor = float(detalle.find('descuento').text.strip())
            total_pagado_neto = float(detalle.find('precioTotalSinImpuesto').text.strip())

            # Valores logisticos por defecto
            cantidad_bonificada = 0
            lote = "N/A"
            fecha_vencimiento = "N/A"

            # Buscar informacion adicional (Lote, Caducidad, Bonificaciones)
            det_adicionales = detalle.findall('.//detAdicional')
            for adic in det_adicionales:
                nombre_attr = adic.get('nombre', '').upper()
                valor_attr = adic.get('valor', '').strip()

                if 'BONIF' in nombre_attr or 'REGALO' in nombre_attr or 'GRATIS' in nombre_attr:
                    try:
                        cantidad_bonificada = int(float(valor_attr))
                    except ValueError:
                        cantidad_bonificada = 0
                elif 'LOTE' in nombre_attr:
                    lote = valor_attr.upper()
                elif 'VTO' in nombre_attr or 'CADUCIDAD' in nombre_attr or 'VENCIMIENTO' in nombre_attr:
                    fecha_vencimiento = valor_attr

            # Calcular el Costo Unitario Real aplicando la formula matematica de bonificaciones
            total_unidades_recibidas = cantidad_facturada + cantidad_bonificada
            costo_unitario_real = total_pagado_neto / total_unidades_recibidas if total_unidades_recibidas > 0 else 0.0

            # Calcular el porcentaje informativo del descuento aplicado
            subtotal_bruto = cantidad_facturada * precio_unitario_factura
            porcentaje_descuento = (descuento_valor / subtotal_bruto * 100) if subtotal_bruto > 0 else 0.0

            # Verificar si el producto comercial ya existia por codigo de barras
            cursor.execute("SELECT id FROM Productos_Comerciales WHERE codigo_barras = ?", (codigo_principal,))
            resultado_prod = cursor.fetchone()

            if resultado_prod:
                id_producto = resultado_prod[0]
                # Actualizar la distribuidora del producto comercial existente
                cursor.execute("UPDATE Productos_Comerciales SET distribuidora_id = ? WHERE id = ?", (id_distribuidora, id_producto))
            else:
                # Si el producto es de un lote nuevo que no estaba en Illarli, se registra automaticamente
                cursor.execute("""
                    INSERT INTO Productos_Comerciales (codigo_barras, nombre_comercial, presentacion, distribuidora_id)
                    VALUES (?, ?, ?, ?)
                """, (codigo_principal, descripcion, "Creado via Factura XML", id_distribuidora))
                id_producto = cursor.lastrowid

                # Inicializar el inventario base en cero para el nuevo producto comercial
                cursor.execute("""
                    INSERT OR IGNORE INTO Inventario_Precios (producto_comercial_id, stock_actual, pvp_caja)
                    VALUES (?, 0, ?)
                """, (id_producto, precio_unitario_factura))

            # Sumar la cantidad que acaba de entrar en la factura al stock actual de percha
            cursor.execute("""
                UPDATE Inventario_Precios 
                SET stock_actual = stock_actual + ?,
                    pvf_caja = ? 
                WHERE producto_comercial_id = ?
            """, (total_unidades_recibidas, precio_unitario_factura, id_producto))

            # Insertar registro en el Historial de Compras para las auditorias de la Dra.
            cursor.execute("""
                INSERT INTO Historial_Compras_Facturas 
                (producto_comercial_id, numero_factura, fecha_compra, lote, fecha_vencimiento, 
                 cantidad_facturada, cantidad_bonificada, porcentaje_descuento, total_pagado_neto, costo_unitario_real)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (id_producto, num_factura, fecha_compra, lote, fecha_vencimiento,
                  cantidad_facturada, cantidad_bonificada, porcentaje_descuento, total_pagado_neto, costo_unitario_real))

            items_procesados += 1

        conexion.commit()
        print(f"Exito: Factura procesada. Se registraron {items_procesados} items en el historial financiero.\n")

    except Exception as e:
        print(f"Error critico al procesar el archivo XML: {e}")
    finally:
        conexion.close()

if __name__ == '__main__':
    # Asegurate de tener tu archivo XML real en la carpeta con este nombre para la prueba
    procesar_xml_sri('factura_ejemplo.xml')