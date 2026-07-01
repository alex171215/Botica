import sqlite3
con = sqlite3.connect('botica.db')
cur = con.cursor()
for col, tipo, tbl in [
    ("concentracion_producto", "TEXT", "Inventario_Precios"),
    ("fecha_vencimiento", "TEXT", "Inventario_Precios"),
    ("porcentaje_iva", "REAL DEFAULT 0", "Productos_Comerciales"),
]:
    try:
        cur.execute("ALTER TABLE %s ADD COLUMN %s %s" % (tbl, col, tipo))
        print("+ %s en %s" % (col, tbl))
    except Exception as e:
        print("  %s: %s" % (col, e))
con.commit()
con.close()
print("Migracion completada")
