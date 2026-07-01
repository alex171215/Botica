import os
import sqlite3
import win32com.client
import pythoncom
import zipfile
import io
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from dotenv import load_dotenv

# Cargar rango de tiempo y credenciales
load_dotenv()
FECHA_INICIO = os.getenv("FECHA_INICIO_BUSQUEDA", "30-Jun-2025")

def conectar_db():
    return sqlite3.connect('botica.db')

def limpiar_namespaces(elemento):
    """Elimina los prefijos de esquemas xmlns de las etiquetas del SRI"""
    for elem in elemento.iter():
        if '}' in elem.tag:
            elem.tag = elem.tag.split('}', 1)[1]
    return elemento

def extraer_numero_robusto(texto_valor):
    """
    Extrae de forma segura un numero entero de una cadena de texto,
    soportando formatos ecuatorianos con comas (12,00) o texto (12 unidades).
    """
    if not texto_valor:
        return 0
    # Buscar el primer patron numerico con puntos o comas
    match = re.search(r'\d+(?:[.,]\d+)?', texto_valor)
    if match:
        num_limpio = match.group(0).replace(',', '.')
        try:
            return int(float(num_limpio))
        except ValueError:
            return 0
    return 0

def procesar_estructura_xml(root, conexion, cursor):
    """Procesa y consolida las lineas de la factura calculando bonificaciones reales"""
    root = limpiar_namespaces(root)
    if root.tag == 'autorizacion':
        comprobante_node = root.find('comprobante')
        if comprobante_node is not None and comprobante_node.text:
            root = ET.fromstring(comprobante_node.text.strip())
            root = limpiar_namespaces(root)

    info_tributaria = root.find('.//infoTributaria')
    info_factura = root.find('.//infoFactura')
    if info_tributaria is None or info_factura is None:
        return

    try:
        ruc_proveedor = info_tributaria.find('ruc').text.strip()
        nombre_proveedor = info_tributaria.find('razonSocial').text.strip().upper()
        num_factura = f"{info_tributaria.find('estab').text}-{info_tributaria.find('ptoEmi').text}-{info_tributaria.find('secuencial').text}"
        fecha_compra = info_factura.find('fechaEmision').text.strip()
    except AttributeError:
        return

    # Registrar distribuidora de forma automatica
    cursor.execute("INSERT OR IGNORE INTO Distribuidoras (nombre_casa, ruc) VALUES (?, ?)", (nombre_proveedor, ruc_proveedor))
    cursor.execute("SELECT id FROM Distribuidoras WHERE ruc = ?", (ruc_proveedor,))
    id_distribuidora = cursor.fetchone()[0]

    productos_factura = {}
    detalles = root.findall('.//detalle')

    for detalle in detalles:
        try:
            cod_node = detalle.find('codigoPrincipal')
            codigo_principal = cod_node.text.strip() if cod_node is not None else "SIN_CODIGO"
            descripcion = detalle.find('descripcion').text.strip().upper()
            cantidad_facturada = int(float(detalle.find('cantidad').text.strip()))
            precio_unitario_factura = float(detalle.find('precioUnitario').text.strip())
            descuento_valor = float(detalle.find('descuento').text.strip())
            total_neto = float(detalle.find('precioTotalSinImpuesto').text.strip())
        except AttributeError:
            continue

        # Regala independiente (Fila con costo cero de Difare)
        es_regalo_independiente = (precio_unitario_factura == 0 or total_neto == 0)
        cant_fac = 0 if es_regalo_independiente else cantidad_facturada
        cant_bon = cantidad_facturada if es_regalo_independiente else 0

        # Extraer IVA desde impuestos del detalle (SRI)
        porcentaje_iva = 0.0
        impuestos = detalle.findall('.//impuesto')
        for imp in impuestos:
            try:
                cod_imp = imp.find('codigo')
                if cod_imp is not None and cod_imp.text.strip() == '2':
                    tarifa = imp.find('tarifa')
                    if tarifa is not None:
                        porcentaje_iva = float(tarifa.text.strip())
            except (ValueError, AttributeError):
                pass

        # Escaneo de atributos adicionales robusto con expresiones regulares (Leterago)
        lote, fecha_vencimiento = "N/A", "N/A"
        det_adicionales = detalle.findall('.//detAdicional')
        for adic in det_adicionales:
            nombre_attr = adic.get('nombre', '').upper()
            valor_attr = adic.get('valor', '').strip()
            
            if any(x in nombre_attr for x in ['BON', 'REG', 'GRA', 'REGALO']):
                cant_bon += extraer_numero_robusto(valor_attr)
            elif 'LOTE' in nombre_attr:
                lote = valor_attr.upper()
            elif any(x in nombre_attr for x in ['VTO', 'CADUCIDAD', 'VENCIMIENTO']):
                fecha_vencimiento = valor_attr

        # Consolidar agrupando por codigo unico de barras de la factura
        if codigo_principal not in productos_factura:
            productos_factura[codigo_principal] = {
                'descripcion': descripcion,
                'cantidad_facturada': cant_fac,
                'cantidad_bonificada': cant_bon,
                'total_pagado_neto': total_neto,
                'precio_unitario_factura': precio_unitario_factura,
                'lote': lote,
                'fecha_vencimiento': fecha_vencimiento,
                'porcentaje_iva': porcentaje_iva
            }
        else:
            productos_factura[codigo_principal]['cantidad_facturada'] += cant_fac
            productos_factura[codigo_principal]['cantidad_bonificada'] += cant_bon
            productos_factura[codigo_principal]['total_pagado_neto'] += total_neto
            if precio_unitario_factura > productos_factura[codigo_principal]['precio_unitario_factura']:
                productos_factura[codigo_principal]['precio_unitario_factura'] = precio_unitario_factura

    # Inyeccion y cruce relacional en SQLite
    for codigo_principal, datos in productos_factura.items():
        total_unidades_reales = datos['cantidad_facturada'] + datos['cantidad_bonificada']
        costo_unitario_real = datos['total_pagado_neto'] / total_unidades_reales if total_unidades_reales > 0 else 0.0
        
        subtotal_bruto = datos['cantidad_facturada'] * datos['precio_unitario_factura']
        porcentaje_descuento = ((subtotal_bruto - datos['total_pagado_neto']) / subtotal_bruto * 100) if subtotal_bruto > 0 else 0.0

        cursor.execute("SELECT id FROM Productos_Comerciales WHERE codigo_barras = ?", (codigo_principal,))
        resultado_prod = cursor.fetchone()

        if resultado_prod:
            id_producto = resultado_prod[0]
            cursor.execute("UPDATE Productos_Comerciales SET distribuidora_id = ? WHERE id = ?", (id_distribuidora, id_producto))
        else:
            cursor.execute("""
                INSERT INTO Productos_Comerciales (codigo_barras, nombre_comercial, presentacion, distribuidora_id) 
                VALUES (?, ?, ?, ?)
            """, (codigo_principal, datos['descripcion'], "Creado via Automatizacion", id_distribuidora))
            id_producto = cursor.lastrowid
            cursor.execute("INSERT OR IGNORE INTO Inventario_Precios (producto_comercial_id, stock_actual, pvp_caja) VALUES (?, 0, ?)", (id_producto, datos['precio_unitario_factura']))

        # PROTECCIÓN: Actualiza el costo real (pvf_caja), pero NO altera el stock actual de Illarli
        cursor.execute("""
            UPDATE Inventario_Precios 
            SET pvf_caja = ? 
            WHERE producto_comercial_id = ?
        """, (datos['precio_unitario_factura'], id_producto))

        # Actualizar el porcentaje de IVA extraído de la factura
        iva = datos.get('porcentaje_iva', 0.0)
        if iva > 0:
            cursor.execute("""
                UPDATE Productos_Comerciales 
                SET porcentaje_iva = ? 
                WHERE id = ? AND (porcentaje_iva IS NULL OR porcentaje_iva = 0)
            """, (iva, id_producto))

        # RF2.5: Control de duplicados — verificar si la factura ya fue registrada
        cursor.execute("""
            SELECT id FROM Historial_Compras_Facturas 
            WHERE numero_factura = ? AND producto_comercial_id = ?
        """, (num_factura, id_producto))
        if cursor.fetchone():
            print(f"  -> Factura {num_factura} ya existe para producto ID {id_producto}. Omitiendo duplicado.")
            continue

        # Registrar historial financiero completo para la auditoria comparativa de perchas
        cursor.execute("""
            INSERT INTO Historial_Compras_Facturas (producto_comercial_id, numero_factura, fecha_compra, lote, fecha_vencimiento, cantidad_facturada, cantidad_bonificada, porcentaje_descuento, total_pagado_neto, costo_unitario_real)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (id_producto, num_factura, fecha_compra, datos['lote'], datos['fecha_vencimiento'], datos['cantidad_facturada'], datos['cantidad_bonificada'], porcentaje_descuento, datos['total_pagado_neto'], costo_unitario_real))

def ejecutar_automatizacion():
    print("Conectando al cliente local de Outlook Classic...")
    try:
        pythoncom.CoInitialize()
        outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
        inbox = outlook.GetDefaultFolder(6)
    except Exception as e:
        print(f"Error critico de comunicacion COM con Outlook: {e}")
        return

    proveedores = {
        'LETERAGO': 'ecfacturacionelectronica@leterago.com.ec',
        'DIFARE': 'FacturacionElectronica_dist@grupodifare.com',
        'FARMAENLACE': 'notificacionescomercial@farmaenlace.com'
    }

    facturas_cola = []
    fecha_inicio_dt = datetime.strptime(FECHA_INICIO, "%d-%b-%Y")

    print(f"Escaneando bandeja de entrada local desde {FECHA_INICIO}...")
    mensajes = inbox.Items
    mensajes.Sort("[ReceivedTime]", True) 

    for mensaje in mensajes:
        try:
            if getattr(mensaje, 'Class', 0) != 43: 
                continue
            fecha_recibido = getattr(mensaje, 'ReceivedTime', None)
            if not fecha_recibido:
                continue
            fecha_recibido_dt = datetime(fecha_recibido.year, fecha_recibido.month, fecha_recibido.day,
                                         fecha_recibido.hour, fecha_recibido.minute, fecha_recibido.second)
            
            if fecha_recibido_dt < fecha_inicio_dt:
                break
                
            remitente = getattr(mensaje, 'SenderEmailAddress', '').lower()
            prov_nombre = None
            for p_nom, p_email in proveedores.items():
                if p_email.lower() in p_email.lower():
                    if p_email.lower() in remitente:
                        prov_nombre = p_nom
                        break
            
            if not prov_nombre:
                continue
                
            fecha_str = fecha_recibido_dt.strftime("%a, %d %b %Y %H:%M:%S")
            
            if prov_nombre in ['LETERAGO', 'DIFARE']:
                for adjunto in mensaje.Attachments:
                    nombre_archivo = adjunto.FileName.lower()
                    if nombre_archivo.endswith('.xml'):
                        temp_path = os.path.join(os.environ['TEMP'], nombre_archivo)
                        adjunto.SaveAsFile(temp_path)
                        with open(temp_path, 'rb') as f:
                            xml_data = f.read()
                        os.remove(temp_path)
                        facturas_cola.append({'tipo': 'XML', 'data': xml_data, 'fecha': fecha_str})
                    elif nombre_archivo.endswith('.zip'):
                        temp_path = os.path.join(os.environ['TEMP'], nombre_archivo)
                        adjunto.SaveAsFile(temp_path)
                        with zipfile.ZipFile(temp_path, 'r') as z:
                            for name in z.namelist():
                                if name.endswith('.xml'):
                                    xml_data = z.read(name)
                                    facturas_cola.append({'tipo': 'XML', 'data': xml_data, 'fecha': fecha_str})
                        os.remove(temp_path)
        except Exception:
            continue

    facturas_cola.sort(key=lambda x: datetime.strptime(x['fecha'], "%a, %d %b %Y %H:%M:%S"))

    print(f"\nProcesando cola de inyeccion cronologica ({len(facturas_cola)} elementos encontrados)...")
    conexion = conectar_db()
    cursor = conexion.cursor()
    facturas_inyectadas = 0

    for factura in facturas_cola:
        try:
            if factura['tipo'] == 'XML':
                root = ET.fromstring(factura['data'])
                procesar_estructura_xml(root, conexion, cursor)
                facturas_inyectadas += 1
        except Exception:
            continue

    conexion.commit()
    conexion.close()
    print(f"Proceso completado. Se sincronizaron exitosamente {facturas_inyectadas} facturas reales.")

if __name__ == '__main__':
    load_dotenv()
    ejecutar_automatizacion()