import sqlite3

def inicializar_base_datos():
    # Conecta a la base de datos (si el archivo no existe, lo crea automáticamente)
    conexion = sqlite3.connect('botica.db')
    cursor = conexion.cursor()
    
    print("Creando tablas en la base de datos 'botica.db'...")

    # 1. Tabla de Principios Activos (Genéricos)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Principios_Activos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_generico TEXT NOT NULL,
        concentracion TEXT NOT NULL
    );
    ''')

    # 2. Tabla de Distribuidoras (Casas Farmacéuticas)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Distribuidoras (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_casa TEXT NOT NULL UNIQUE,
        ruc TEXT
    );
    ''')

    # 3. Tabla de Productos Comerciales (Crucial para el Lector de Barras)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Productos_Comerciales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_barras TEXT UNIQUE,
        nombre_comercial TEXT NOT NULL,
        presentacion TEXT,
        principio_activo_id INTEGER,
        distribuidora_id INTEGER,
        aplica_iva BOOLEAN DEFAULT 0,
        porcentaje_iva REAL DEFAULT 0,
        FOREIGN KEY (principio_activo_id) REFERENCES Principios_Activos(id),
        FOREIGN KEY (distribuidora_id) REFERENCES Distribuidoras(id)
    );
    ''')

    # 4. Tabla de Inventario y Precios (Sincronizada con el Excel de Illarli)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Inventario_Precios (
        producto_comercial_id INTEGER PRIMARY KEY,
        stock_actual INTEGER DEFAULT 0,
        pvp_caja REAL,
        pvf_caja REAL,
        precio_centro_medico REAL,
        estado_logico INTEGER DEFAULT 1,
        concentracion_producto TEXT,
        fecha_vencimiento TEXT,
        FOREIGN KEY (producto_comercial_id) REFERENCES Productos_Comerciales(id)
    );
    ''')

    # 5. Tabla de Historial de Compras (Auditoría Financiera y de Caducidad)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Historial_Compras_Facturas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producto_comercial_id INTEGER,
        numero_factura TEXT,
        fecha_compra TEXT,
        lote TEXT,
        fecha_vencimiento TEXT,
        cantidad_facturada INTEGER NOT NULL,
        cantidad_bonificada INTEGER DEFAULT 0,
        porcentaje_descuento REAL DEFAULT 0.0,
        total_pagado_neto REAL NOT NULL,
        costo_unitario_real REAL NOT NULL,
        FOREIGN KEY (producto_comercial_id) REFERENCES Productos_Comerciales(id)
    );
    ''')

    # 6. Tabla de Ventas / Egresos (Módulo de facturación futuro)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Ventas_Detalle (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        producto_comercial_id INTEGER,
        numero_venta TEXT,
        fecha_venta TEXT,
        cantidad_vendida INTEGER,
        precio_venta_final REAL,
        FOREIGN KEY (producto_comercial_id) REFERENCES Productos_Comerciales(id)
    );
    ''')

    # 7. Tabla de Usuarios (Autenticación para la GUI)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        nombre_mostrar TEXT NOT NULL,
        activo INTEGER DEFAULT 1
    );
    ''')

    # Insertar usuario admin por defecto si no existe
    cursor.execute("SELECT COUNT(*) FROM Usuarios")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO Usuarios (usuario, password_hash, nombre_mostrar) VALUES (?, ?, ?)",
                       ("admin", "admin", "Administrador"))

    # Guardar los cambios y cerrar la conexión
    conexion.commit()
    conexion.close()
    
    print("¡Éxito! La base de datos 'botica.db' ha sido creada con las 7 tablas optimizadas.")

if __name__ == '__main__':
    inicializar_base_datos()