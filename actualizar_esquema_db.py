import sqlite3

def conectar_db():
    return sqlite3.connect('botica.db')

def migrar_base_datos():
    print("Iniciando actualizacion estructural de la base de datos...")
    conexion = conectar_db()
    cursor = conexion.cursor()
    
    # Habilitar llaves foraneas
    cursor.execute("PRAGMA foreign_keys = OFF;")

    # 1. Crear catalogo de Unidades de Medida (RF1.1)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Unidades_Medida (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_unidad TEXT NOT NULL UNIQUE
    );
    ''')
    
    # Insertar unidades por defecto para alimentar los menus desplegables
    unidades_defecto = [("CAJA",), ("UNIDAD",), ("FRASCO",), ("BLÍSTER",), ("AMPOLLA",), ("DOCENA",)]
    cursor.executemany("INSERT OR IGNORE INTO Unidades_Medida (nombre_unidad) VALUES (?)", unidades_defecto)
    print("-> Catalogo de Unidades de Medida inicializado.")

    # 2. Obtener IDs por defecto para la migracion automatica (Caja y Unidad)
    cursor.execute("SELECT id FROM Unidades_Medida WHERE nombre_unidad = 'CAJA'")
    id_caja = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM Unidades_Medida WHERE nombre_unidad = 'UNIDAD'")
    id_unidad = cursor.fetchone()[0]

    # 3. Recrear Tabla de Distribuidoras incluyendo el Correo de Contacto (RF1.2)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Distribuidoras_Nueva (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre_casa TEXT NOT NULL UNIQUE,
        ruc TEXT,
        correo_contacto TEXT DEFAULT 'N/A'
    );
    ''')
    
    # Migrar datos existentes de distribuidoras
    cursor.execute("INSERT OR IGNORE INTO Distribuidoras_Nueva (id, nombre_casa, ruc) SELECT id, nombre_casa, ruc FROM Distribuidoras;")

    # 4. Recrear Tabla de Productos Comerciales incluyendo Factores de Conversion (RF1.4.2)
    cursor.execute(f'''
    CREATE TABLE IF NOT EXISTS Productos_Comerciales_Nueva (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_barras TEXT UNIQUE,
        nombre_comercial TEXT NOT NULL,
        presentacion TEXT,
        principio_activo_id INTEGER,
        distribuidora_id INTEGER,
        aplica_iva BOOLEAN DEFAULT 0,
        unidad_compra_id INTEGER DEFAULT {id_caja},
        unidad_venta_id INTEGER DEFAULT {id_unidad},
        factor_conversion INTEGER DEFAULT 1,
        FOREIGN KEY (principio_activo_id) REFERENCES Principios_Activos(id),
        FOREIGN KEY (distribuidora_id) REFERENCES Distribuidoras_Nueva(id),
        FOREIGN KEY (unidad_compra_id) REFERENCES Unidades_Medida(id),
        FOREIGN KEY (unidad_venta_id) REFERENCES Unidades_Medida(id)
    );
    ''')
    
    # Migrar el inventario comercial de 625 registros intacto
    cursor.execute('''
    INSERT OR IGNORE INTO Productos_Comerciales_Nueva 
    (id, codigo_barras, nombre_comercial, presentacion, principio_act_id, distribuidora_id, aplica_iva)
    SELECT id, codigo_barras, nombre_comercial, presentacion, principio_activo_id, distribuidora_id, aplica_iva 
    FROM Productos_Comerciales;
    '''.replace('principio_act_id', 'principio_activo_id'))

    # 5. Intercambio seguro de tablas estructurales obsoletas por las nuevas
    cursor.execute("DROP TABLE Productos_Comerciales;")
    cursor.execute("DROP TABLE Distribuidoras;")
    
    cursor.execute("ALTER TABLE Productos_Comerciales_Nueva RENAME TO Productos_Comerciales;")
    cursor.execute("ALTER TABLE Distribuidoras_Nueva RENAME TO Distribuidoras;")
    
    # Volver a activar la integridad referencial de SQLite
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    conexion.commit()
    conexion.close()
    print("¡Exito! La base de datos ha sido migrada al esquema avanzado de empaques y factores de conversion.")

if __name__ == '__main__':
    migrar_base_datos()