import customtkinter as ctk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import re
import sys
import threading
import controlador_admin as ctrl
import automatizar_facturas
import actualizador


# ===== VALIDACIÓN DE ENTRADAS =====
def _validar_entero(d, P):
    if d == '0':
        return True
    if P == "" or P == "-":
        return True
    try:
        int(P)
        return True
    except ValueError:
        return False


def _validar_decimal(d, P):
    if d == '0':
        return True
    if P == "" or P == "-" or P == ".":
        return True
    if P.count('.') > 1:
        return False
    try:
        float(P)
        return True
    except ValueError:
        return False


def _validar_texto(d, P):
    if d == '0':
        return True
    if P == "":
        return True
    return all(c not in '<>"\'\\;|' for c in P)


def _registrar_validacion(widget_master, fn):
    return (widget_master.register(fn), '%d', '%P')

COLOR_FONDO = "#F5F6F8"
COLOR_COMPONENTE = "#FFFFFF"
COLOR_AZUL = "#008CEC"
COLOR_ROJO = "#E74C3C"
FUENTE = ("Arial", 12)
FUENTE_BOLD = ("Arial", 12, "bold")
FUENTE_TITULO = ("Arial", 14, "bold")

COLUMNAS = [
    "Codigo", "Producto Comercial", "Principio Activo", "Concentracion",
    "Distribuidora", "Stock", "PVP",
    "Unid. Compra", "Unid. Venta",
    "PVF", "Costo Real Neto", "Precio Venta", "Bonif.", "Lote", "Vencimiento"
]

# 19 columnas SQL: 0=id, 1=codigo, 2=nombre, 3=generico, 4=concentracion,
# 5=casa, 6=stock, 7=pvp, 8=pvf, 9=precio_cm, 10=u_compra, 11=u_venta,
# 12=factor, 13=bonif, 14=costo_real, 15=lote, 16=vencimiento_mostrar,
# 17=porcentaje_iva


class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_success):
        super().__init__(master, fg_color=COLOR_COMPONENTE, corner_radius=12)
        self.on_success = on_success
        self._crear_contenido()

    def _crear_contenido(self):
        cv = _registrar_validacion(self, _validar_texto)

        ctk.CTkLabel(self, text="Sistema Botica", font=("Arial", 20, "bold"),
                     text_color=COLOR_AZUL).pack(pady=(20, 5))
        ctk.CTkLabel(self, text="Iniciar Sesion", font=FUENTE).pack(pady=(0, 20))

        ctk.CTkLabel(self, text="Usuario:", font=FUENTE).pack(anchor="w", padx=30)
        self.entry_usuario = ctk.CTkEntry(self, font=FUENTE, validate="key", validatecommand=cv)
        self.entry_usuario.pack(padx=30, pady=(0, 10), fill="x")
        self.entry_usuario.focus_set()

        ctk.CTkLabel(self, text="Contrasena:", font=FUENTE).pack(anchor="w", padx=30)
        self.entry_password = ctk.CTkEntry(self, font=FUENTE, show="*", validate="key", validatecommand=cv)
        self.entry_password.pack(padx=30, pady=(0, 15), fill="x")
        self.entry_password.bind("<Return>", lambda e: self.ingresar())

        self.label_error = ctk.CTkLabel(self, text="", font=FUENTE, text_color=COLOR_ROJO)
        self.label_error.pack()

        self.btn_ingresar = ctk.CTkButton(self, text="INGRESAR", font=FUENTE_BOLD,
                                          fg_color=COLOR_AZUL, command=self.ingresar)
        self.btn_ingresar.pack(pady=(10, 20), ipadx=30)

    def ingresar(self):
        usuario = self.entry_usuario.get().strip()
        password = self.entry_password.get().strip()
        if not usuario or not password:
            self.label_error.configure(text="Complete todos los campos")
            return
        try:
            valido, nombre = ctrl.verificar_login(usuario, password)
        except Exception as e:
            self.label_error.configure(text=f"Error de base de datos: {e}")
            return
        if valido:
            self.on_success(nombre)
        else:
            self.label_error.configure(text="Usuario o contrasena incorrectos")
            self.entry_password.delete(0, "end")
            self.entry_usuario.focus_set()


class MainFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=COLOR_FONDO)
        self.id_seleccionado = None
        self._after_busqueda = None
        self._crear_frame_superior()
        self._crear_frame_central()
        self._crear_frame_inferior()
        self._cargar_catalogos()
        self._realizar_busqueda()

    def _crear_frame_superior(self):
        cv = _registrar_validacion(self, _validar_texto)

        frame = ctk.CTkFrame(self, fg_color=COLOR_COMPONENTE, corner_radius=10)
        frame.pack(padx=10, pady=(10, 5), fill="x")
        frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(frame, text="Buscar:", font=FUENTE_BOLD).grid(row=0, column=0, padx=(10, 5), pady=10)
        self.entry_buscar = ctk.CTkEntry(frame, placeholder_text="Escriba generico o nombre comercial...",
                                         font=FUENTE, validate="key", validatecommand=cv)
        self.entry_buscar.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        self.entry_buscar.focus_set()
        self.entry_buscar.bind("<KeyRelease>", self._on_key_release)
        self.entry_buscar.bind("<Return>", lambda e: self._realizar_busqueda())

        self.btn_buscar = ctk.CTkButton(frame, text="Buscar", font=FUENTE_BOLD,
                                        fg_color=COLOR_AZUL, command=self._realizar_busqueda)
        self.btn_buscar.grid(row=0, column=2, padx=5, pady=10)

        ctk.CTkLabel(frame, text="Distribuidora:", font=FUENTE).grid(row=1, column=0, padx=(10, 5), pady=(0, 10))
        self.combo_casas = ctk.CTkComboBox(frame, values=["TODAS"], font=FUENTE, width=180,
                                           command=lambda c: self._realizar_busqueda())
        self.combo_casas.grid(row=1, column=1, padx=5, pady=(0, 10), sticky="w")
        self.combo_casas.set("TODAS")

        ctk.CTkLabel(frame, text="Bonificaciones:", font=FUENTE).grid(row=1, column=1, padx=(220, 5), pady=(0, 10))
        self.combo_bonif = ctk.CTkComboBox(frame, values=["TODOS", "SOLO CON BONIFICACION"], font=FUENTE, width=200,
                                           command=lambda c: self._realizar_busqueda())
        self.combo_bonif.grid(row=1, column=1, padx=(370, 5), pady=(0, 10), sticky="w")
        self.combo_bonif.set("TODOS")

        ctk.CTkLabel(frame, text="Ordenar por:", font=FUENTE).grid(row=1, column=2, padx=(5, 5), pady=(0, 10))
        self.combo_ordenar_por = ctk.CTkComboBox(
            frame, values=["Por defecto", "PVF", "Precio CM", "Costo Real Neto", "Stock"],
            font=FUENTE, width=150, command=lambda c: self._on_cambio_orden()
        )
        self.combo_ordenar_por.grid(row=1, column=3, padx=5, pady=(0, 10), sticky="w")
        self.combo_ordenar_por.set("Por defecto")

        self.combo_direccion = ctk.CTkComboBox(
            frame, values=["Ascendente", "Descendente"],
            font=FUENTE, width=120, state="disabled",
            command=lambda c: self._realizar_busqueda()
        )
        self.combo_direccion.grid(row=1, column=4, padx=(0, 5), pady=(0, 10), sticky="w")
        self.combo_direccion.set("Ascendente")

    def _on_key_release(self, event):
        if self._after_busqueda:
            self.after_cancel(self._after_busqueda)
        self._after_busqueda = self.after(300, self._realizar_busqueda)

    def _on_cambio_orden(self):
        if self.combo_ordenar_por.get() == "Por defecto":
            self.combo_direccion.configure(state="disabled")
        else:
            self.combo_direccion.configure(state="normal")
        self._realizar_busqueda()

    def _crear_frame_central(self):
        frame = ctk.CTkFrame(self, fg_color=COLOR_COMPONENTE, corner_radius=10)
        frame.pack(padx=10, pady=5, fill="both", expand=True)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("Treeview", font=("Arial", 11), rowheight=28)
        estilo.configure("Treeview.Heading", font=("Arial", 11, "bold"))

        self.tree = ttk.Treeview(frame, columns=COLUMNAS, show="headings", height=20)
        for col in COLUMNAS:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, minwidth=80)

        self.tree.column("Codigo", width=100)
        self.tree.column("Producto Comercial", width=200)
        self.tree.column("Principio Activo", width=150)
        self.tree.column("Concentracion", width=90)
        self.tree.column("Distribuidora", width=130)
        self.tree.column("Stock", width=60)
        self.tree.column("PVP", width=80)
        self.tree.column("Unid. Compra", width=100)
        self.tree.column("Unid. Venta", width=100)
        self.tree.column("PVF", width=90)
        self.tree.column("Costo Real Neto", width=110)
        self.tree.column("Precio Venta", width=100)
        self.tree.column("Bonif.", width=60)
        self.tree.column("Lote", width=120)
        self.tree.column("Vencimiento", width=100)

        scroll_y = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        scroll_x = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        scroll_y.grid(row=0, column=1, sticky="ns", pady=5)
        scroll_x.grid(row=1, column=0, sticky="ew", padx=5)

        self.tree.bind("<ButtonRelease-1>", self._seleccionar_fila)

    def _crear_frame_inferior(self):
        frame = ctk.CTkFrame(self, fg_color=COLOR_COMPONENTE, corner_radius=10)
        frame.pack(padx=10, pady=(5, 10), fill="x")

        self.btn_sincronizar = ctk.CTkButton(frame, text="Sincronizar Correo", font=FUENTE_BOLD,
                                             fg_color=COLOR_AZUL, command=self._sincronizar_outlook)
        self.btn_sincronizar.pack(side="left", padx=10, pady=10)

        btn_editar = ctk.CTkButton(frame, text="Editar Producto", font=FUENTE_BOLD,
                                    fg_color=COLOR_AZUL, command=self._editar_producto)
        btn_editar.pack(side="left", padx=10, pady=10)

        btn_desactivar = ctk.CTkButton(frame, text="Desactivar Producto", font=FUENTE_BOLD,
                                       fg_color=COLOR_AZUL, command=self._desactivar_producto)
        btn_desactivar.pack(side="left", padx=10, pady=10)

        btn_compra = ctk.CTkButton(frame, text="Compra Manual", font=FUENTE_BOLD,
                                   fg_color=COLOR_AZUL, command=self._compra_manual)
        btn_compra.pack(side="left", padx=10, pady=10)

        self.label_alerta = ctk.CTkLabel(frame, text="", font=FUENTE_BOLD, text_color=COLOR_ROJO)
        self.label_alerta.pack(side="right", padx=20, pady=10)

    def _cargar_catalogos(self):
        casas = ctrl.obtener_cataligo_casas()
        self.casas_dict = {str(c[1]): c[0] for c in casas}
        valores = ["TODAS"] + list(self.casas_dict.keys())
        self.combo_casas.configure(values=valores)
        self.combo_casas.set("TODAS")

    def _realizar_busqueda(self):
        termino = self.entry_buscar.get().strip()
        casa_texto = self.combo_casas.get()
        casa_id = self.casas_dict.get(casa_texto, None) if casa_texto != "TODAS" else None
        solo_bonif = self.combo_bonif.get() == "SOLO CON BONIFICACION"

        orden_campo = self.combo_ordenar_por.get()
        if orden_campo == "Por defecto":
            orden_campo = None
            orden_direccion = None
        else:
            orden_direccion = "ASC" if self.combo_direccion.get() == "Ascendente" else "DESC"

        for item in self.tree.get_children():
            self.tree.delete(item)

        resultados = ctrl.consultar_medicamentos_avanzado(
            termino=termino, casa_id=casa_id,
            solo_bonificados=solo_bonif,
            orden_campo=orden_campo, orden_direccion=orden_direccion
        )

        for row in resultados:
            self.tree.insert("", "end", iid=str(row[0]), values=(
                row[1], row[2], row[3], row[4], row[5], row[6],
                f"${row[7]:.2f}" if row[7] else "$0.00",
                row[10], row[11],
                f"${row[8]:.2f}" if row[8] else "$0.00",
                f"${row[14]:.4f}" if row[14] else "$0.0000",
                f"${row[9]:.2f}" if row[9] else "$0.00",
                row[13], row[15], row[16]
            ))

    def _seleccionar_fila(self, event):
        seleccion = self.tree.selection()
        if seleccion:
            self.id_seleccionado = int(seleccion[0])

    def _sincronizar_outlook(self):
        def tarea():
            self.btn_sincronizar.configure(state="disabled", text="Sincronizando...")
            self.label_alerta.configure(text="Escaneando Outlook...")
            try:
                automatizar_facturas.ejecutar_automatizacion()
                self.after(0, lambda: self.label_alerta.configure(text="Sincronizacion completada"))
            except Exception as e:
                self.after(0, lambda: self.label_alerta.configure(text=f"Error: {e}"))
            self.after(0, lambda: self.btn_sincronizar.configure(state="normal", text="Sincronizar Correo"))
            self.after(0, self._realizar_busqueda)

        hilo = threading.Thread(target=tarea, daemon=True)
        hilo.start()

    def _editar_producto(self):
        if not self.id_seleccionado:
            messagebox.showwarning("Sin seleccion", "Seleccione un producto en la tabla")
            return
        EditarProductoDialog(self.master, self, self.id_seleccionado)

    def _desactivar_producto(self):
        if not self.id_seleccionado:
            messagebox.showwarning("Sin seleccion", "Seleccione un producto en la tabla")
            return
        confirmar = messagebox.askyesno("Confirmar", "Esta seguro de desactivar este producto de la percha activa?")
        if confirmar:
            ctrl.dar_de_baja_logica(self.id_seleccionado)
            self._realizar_busqueda()
            self.label_alerta.configure(text="Producto desactivado correctamente")

    def _compra_manual(self):
        CompraManualForm(self.master, self)

    def actualizar_alerta(self, mensaje, es_error=False):
        self.label_alerta.configure(text=mensaje)
        if es_error:
            self.label_alerta.configure(text_color=COLOR_ROJO)
        else:
            self.label_alerta.configure(text_color=COLOR_AZUL)

    def refrescar_busqueda(self):
        self._realizar_busqueda()


class EditarProductoDialog(ctk.CTkToplevel):
    def __init__(self, ventana_padre, main_frame, producto_id):
        super().__init__(ventana_padre)
        self.main_frame = main_frame
        self.producto_id = producto_id
        self.title("Editar Producto")
        self.geometry("480x520")
        self.transient(ventana_padre)
        self.grab_set()

        self.unidades_dict = {str(u[1]): u[0] for u in ctrl.obtener_cataligo_unidades()}
        self._crear_formulario()

    def _crear_formulario(self):
        v_entero = _registrar_validacion(self, _validar_entero)
        v_decimal = _registrar_validacion(self, _validar_decimal)
        v_texto = _registrar_validacion(self, _validar_texto)

        main = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main.pack(padx=20, pady=20, fill="both", expand=True)

        ctk.CTkLabel(main, text="Stock:", font=FUENTE).grid(row=0, column=0, sticky="w", pady=4)
        self.entry_stock = ctk.CTkEntry(main, font=FUENTE, validate="key", validatecommand=v_entero)
        self.entry_stock.grid(row=0, column=1, padx=10, pady=4, sticky="ew")

        ctk.CTkLabel(main, text="Concentracion (producto):", font=FUENTE).grid(row=1, column=0, sticky="w", pady=4)
        self.entry_concentracion = ctk.CTkEntry(main, font=FUENTE, validate="key", validatecommand=v_texto)
        self.entry_concentracion.grid(row=1, column=1, padx=10, pady=4, sticky="ew")

        ctk.CTkLabel(main, text="PVF (Costo):", font=FUENTE).grid(row=2, column=0, sticky="w", pady=4)
        self.entry_pvf = ctk.CTkEntry(main, font=FUENTE, validate="key", validatecommand=v_decimal)
        self.entry_pvf.grid(row=2, column=1, padx=10, pady=4, sticky="ew")

        ctk.CTkLabel(main, text="Precio Venta:", font=FUENTE).grid(row=3, column=0, sticky="w", pady=4)
        self.entry_precio_cm = ctk.CTkEntry(main, font=FUENTE, validate="key", validatecommand=v_decimal)
        self.entry_precio_cm.grid(row=3, column=1, padx=10, pady=4, sticky="ew")

        ctk.CTkLabel(main, text="Fecha Vencimiento:", font=FUENTE).grid(row=4, column=0, sticky="w", pady=4)
        self.date_vencimiento = DateEntry(main, font=FUENTE, date_pattern="yyyy-mm-dd",
                                          background="white", foreground="black",
                                          borderwidth=1, width=18)
        self.date_vencimiento.grid(row=4, column=1, padx=10, pady=4, sticky="ew")

        ctk.CTkLabel(main, text="% IVA:", font=FUENTE).grid(row=5, column=0, sticky="w", pady=4)
        self.entry_porcentaje_iva = ctk.CTkEntry(main, font=FUENTE, validate="key", validatecommand=v_decimal)
        self.entry_porcentaje_iva.grid(row=5, column=1, padx=10, pady=4, sticky="ew")
        main.grid_columnconfigure(1, weight=1)

        fila = 6

        fila = len(campos)
        ctk.CTkLabel(main, text="Unidad de Compra:", font=FUENTE).grid(row=fila, column=0, sticky="w", pady=4)
        self.combo_u_compra = ctk.CTkComboBox(main, values=list(self.unidades_dict.keys()), font=FUENTE)
        self.combo_u_compra.grid(row=fila, column=1, padx=10, pady=4, sticky="ew")
        fila += 1

        ctk.CTkLabel(main, text="Unidad de Venta:", font=FUENTE).grid(row=fila, column=0, sticky="w", pady=4)
        self.combo_u_venta = ctk.CTkComboBox(main, values=list(self.unidades_dict.keys()), font=FUENTE)
        self.combo_u_venta.grid(row=fila, column=1, padx=10, pady=4, sticky="ew")
        fila += 1

        self.label_alerta = ctk.CTkLabel(main, text="", font=FUENTE_BOLD, text_color=COLOR_ROJO)
        self.label_alerta.grid(row=fila, column=0, columnspan=2, pady=5)
        fila += 1

        btn_frame = ctk.CTkFrame(main, fg_color="transparent")
        btn_frame.grid(row=fila, column=0, columnspan=2, pady=10)
        ctk.CTkButton(btn_frame, text="Guardar Cambios", font=FUENTE_BOLD, fg_color=COLOR_AZUL,
                      command=self._guardar).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Cancelar", font=FUENTE_BOLD,
                      command=self.destroy).pack(side="left", padx=5)

    def _guardar(self):
        try:
            stock = int(self.entry_stock.get().strip()) if self.entry_stock.get().strip() else None
        except ValueError:
            self.label_alerta.configure(text="Stock debe ser un numero entero")
            return

        concentracion = self.entry_concentracion.get().strip() or None

        try:
            pvf = float(self.entry_pvf.get().strip()) if self.entry_pvf.get().strip() else None
        except ValueError:
            self.label_alerta.configure(text="PVF debe ser un numero")
            return

        try:
            precio_cm = float(self.entry_precio_cm.get().strip()) if self.entry_precio_cm.get().strip() else None
        except ValueError:
            self.label_alerta.configure(text="Precio Venta debe ser un numero")
            return

        fecha_vencimiento = self.date_vencimiento.get_date().strftime("%Y-%m-%d") if self.date_vencimiento.get_date() else None

        try:
            porcentaje_iva = float(self.entry_porcentaje_iva.get().strip()) if self.entry_porcentaje_iva.get().strip() else None
        except ValueError:
            self.label_alerta.configure(text="% IVA debe ser un numero")
            return

        u_compra_text = self.combo_u_compra.get()
        u_venta_text = self.combo_u_venta.get()
        u_compra_id = self.unidades_dict.get(u_compra_text, None)
        u_venta_id = self.unidades_dict.get(u_venta_text, None)

        ctrl.actualizar_producto(
            producto_id=self.producto_id,
            stock=stock,
            concentracion=concentracion,
            u_compra_id=u_compra_id,
            u_venta_id=u_venta_id,
            pvf=pvf,
            precio_cm=precio_cm,
            fecha_vencimiento=fecha_vencimiento,
            porcentaje_iva=porcentaje_iva,
        )

        self.main_frame.actualizar_alerta("Producto actualizado correctamente")
        self.main_frame.refrescar_busqueda()
        self.after(500, self.destroy)


class CompraManualForm(ctk.CTkToplevel):
    def __init__(self, ventana_padre, main_frame):
        super().__init__(ventana_padre)
        self.main_frame = main_frame
        self.title("Registrar Compra Manual")
        self.geometry("500x600")
        self.transient(ventana_padre)
        self.grab_set()

        self._cargar_catalogos()
        self._crear_formulario()

    def _cargar_catalogos(self):
        self.casas = {str(c[1]): c[0] for c in ctrl.obtener_cataligo_casas()}
        self.genericos = {str(g[1]): g[0] for g in ctrl.obtener_cataligo_genericos()}
        self.unidades = {str(u[1]): u[0] for u in ctrl.obtener_cataligo_unidades()}

    def _crear_formulario(self):
        v_entero = _registrar_validacion(self, _validar_entero)
        v_decimal = _registrar_validacion(self, _validar_decimal)
        v_texto = _registrar_validacion(self, _validar_texto)

        # Estilo para ttk.Combobox (Principio Activo con scroll)
        estilo = ttk.Style()
        estilo.configure("ScrollCombobox.TCombobox", font=("Arial", 12))

        main = ctk.CTkScrollableFrame(self, fg_color="transparent")
        main.pack(padx=20, pady=20, fill="both", expand=True)

        labels_val = [
            ("Codigo de Barras:", "entry_codigo", v_texto),
            ("Nombre Comercial:", "entry_nombre", v_texto),
            ("Presentacion:", "entry_presentacion", v_texto),
            ("Numero Factura:", "entry_num_factura", v_texto),
            ("Total Pagado Neto:", "entry_total", v_decimal),
            ("Cantidad Facturada:", "entry_cant_fac", v_entero),
            ("Cantidad Bonificada (regalo):", "entry_cant_bon", v_entero),
            ("Factor Conversion:", "entry_factor", v_entero),
        ]

        self.entries = {}
        for i, (label, attr, vcmd) in enumerate(labels_val):
            ctk.CTkLabel(main, text=label, font=FUENTE).grid(row=i, column=0, sticky="w", pady=4)
            entry = ctk.CTkEntry(main, font=FUENTE, validate="key", validatecommand=vcmd)
            entry.grid(row=i, column=1, padx=10, pady=4, sticky="ew")
            self.entries[attr] = entry
        main.grid_columnconfigure(1, weight=1)

        fila = len(labels_val)
        ctk.CTkLabel(main, text="Principio Activo:", font=FUENTE).grid(row=fila, column=0, sticky="w", pady=4)
        self.combo_generico = ttk.Combobox(main, values=list(self.genericos.keys()),
                                           font=("Arial", 12), height=15,
                                           style="ScrollCombobox.TCombobox")
        self.combo_generico.grid(row=fila, column=1, padx=10, pady=4, sticky="ew")
        fila += 1

        ctk.CTkLabel(main, text="Distribuidora:", font=FUENTE).grid(row=fila, column=0, sticky="w", pady=4)
        self.combo_casa = ctk.CTkComboBox(main, values=list(self.casas.keys()), font=FUENTE)
        self.combo_casa.grid(row=fila, column=1, padx=10, pady=4, sticky="ew")
        fila += 1

        ctk.CTkLabel(main, text="Unidad de Compra:", font=FUENTE).grid(row=fila, column=0, sticky="w", pady=4)
        self.combo_u_compra = ctk.CTkComboBox(main, values=list(self.unidades.keys()), font=FUENTE)
        self.combo_u_compra.grid(row=fila, column=1, padx=10, pady=4, sticky="ew")
        fila += 1

        ctk.CTkLabel(main, text="Unidad de Venta:", font=FUENTE).grid(row=fila, column=0, sticky="w", pady=4)
        self.combo_u_venta = ctk.CTkComboBox(main, values=list(self.unidades.keys()), font=FUENTE)
        self.combo_u_venta.grid(row=fila, column=1, padx=10, pady=4, sticky="ew")
        fila += 1

        ctk.CTkLabel(main, text="% IVA (desde factura):", font=FUENTE).grid(row=fila, column=0, sticky="w", pady=4)
        self.entry_porcentaje_iva = ctk.CTkEntry(main, font=FUENTE, validate="key", validatecommand=v_decimal)
        self.entry_porcentaje_iva.grid(row=fila, column=1, padx=10, pady=4, sticky="ew")
        self.entry_porcentaje_iva.insert(0, "0")
        fila += 1

        btn_frame = ctk.CTkFrame(main, fg_color="transparent")
        btn_frame.grid(row=fila, column=0, columnspan=2, pady=10)
        ctk.CTkButton(btn_frame, text="Guardar Compra", font=FUENTE_BOLD, fg_color=COLOR_AZUL,
                      command=self._guardar).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Cancelar", font=FUENTE_BOLD,
                      command=self.destroy).pack(side="left", padx=5)

    def _guardar(self):
        def get_text(attr):
            return self.entries[attr].get().strip()

        try:
            iva_str = get_text("entry_porcentaje_iva") or "0"
            porcentaje_iva = float(iva_str)
        except ValueError:
            messagebox.showerror("Error", "% IVA debe ser un numero")
            return

        try:
            ctrl.registrar_compra_manual(
                codigo_barras=get_text("entry_codigo"),
                nombre=get_text("entry_nombre"),
                presentacion=get_text("entry_presentacion"),
                generico_id=self.genericos.get(self.combo_generico.get(), 1),
                casa_id=self.casas.get(self.combo_casa.get(), 1),
                u_compra_id=self.unidades.get(self.combo_u_compra.get(), 1),
                u_venta_id=self.unidades.get(self.combo_u_venta.get(), 1),
                factor=int(get_text("entry_factor") or 1),
                total_pagado=float(get_text("entry_total") or 0),
                cant_facturada=int(get_text("entry_cant_fac") or 0),
                cant_bonificada=int(get_text("entry_cant_bon") or 0),
                num_factura=get_text("entry_num_factura"),
                aplica_iva=1 if porcentaje_iva > 0 else 0,
                porcentaje_iva=porcentaje_iva,
            )
            self.main_frame.actualizar_alerta("Compra manual registrada exitosamente")
            self.main_frame.refrescar_busqueda()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar compra:\n{str(e)}")


class ProgressDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Actualizando")
        self.geometry("400x150")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.label_info = ctk.CTkLabel(self, text="Descargando actualizacion...",
                                        font=("Arial", 14, "bold"))
        self.label_info.pack(pady=(20, 10))

        self.progress_bar = ctk.CTkProgressBar(self, width=350)
        self.progress_bar.pack(pady=5)
        self.progress_bar.set(0)

        self.label_porcentaje = ctk.CTkLabel(self, text="0%", font=("Arial", 12))
        self.label_porcentaje.pack(pady=(5, 10))

        self.protocol("WM_DELETE_WINDOW", self._no_cerrar)

    def _no_cerrar(self):
        pass

    def actualizar(self, descargados, totales):
        if totales > 0:
            pct = min(descargados / totales, 1.0)
            self.progress_bar.set(pct)
            self.label_porcentaje.configure(text=f"{int(pct * 100)}%")
            mb_desc = descargados / (1024 * 1024)
            mb_tot = totales / (1024 * 1024)
            self.label_info.configure(
                text=f"Descargando... {mb_desc:.1f} MB de {mb_tot:.1f} MB"
            )


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sistema Botica - Inicio de Sesion")
        self.geometry("380x320")
        self.resizable(False, False)

        self.login_frame = LoginFrame(self, self._on_login_success)
        self.login_frame.pack(padx=30, pady=30, fill="both", expand=True)

        if getattr(sys, 'frozen', False):
            self.after(500, self._verificar_actualizacion)

    def _verificar_actualizacion(self):
        try:
            info = actualizador.obtener_info_actualizacion()
            if info is None:
                return

            tag_remoto, url_descarga, nombre_asset = info

            if not messagebox.askyesno(
                "Actualizacion disponible",
                f"Nueva version {tag_remoto} disponible.\n"
                f"¿Desea descargar e instalar la actualizacion?\n\n"
                f"La aplicacion se cerrara y reabrira automaticamente."
            ):
                return

            progress = ProgressDialog(self)

            def cb_progreso(descargados, totales):
                self.after(0, lambda: progress.actualizar(descargados, totales))

            def cb_completado(ruta_temp, nombre_asset):
                self.after(0, lambda: self._aplicar_y_cerrar(progress, ruta_temp, nombre_asset))

            def cb_error(mensaje):
                self.after(0, lambda: self._mostrar_error_descarga(progress, mensaje))

            actualizador.descargar_actualizacion(
                url_descarga, nombre_asset,
                callback_progreso=cb_progreso,
                callback_completado=cb_completado,
                callback_error=cb_error
            )
        except Exception as e:
            messagebox.showerror("Error", f"Error al verificar actualizacion:\n{e}")

    def _aplicar_y_cerrar(self, progress_dialog, ruta_temp, nombre_asset):
        progress_dialog.label_info.configure(text="Aplicando actualizacion...")
        progress_dialog.progress_bar.set(1.0)
        progress_dialog.label_porcentaje.configure(text="100%")
        progress_dialog.update_idletasks()
        actualizador._aplicar_actualizacion(ruta_temp, nombre_asset)

    def _mostrar_error_descarga(self, progress_dialog, mensaje):
        progress_dialog.destroy()
        messagebox.showerror("Error de descarga", mensaje)

    def _on_login_success(self, nombre_usuario):
        self.login_frame.destroy()
        self.title(f"Sistema Botica - Administracion ({nombre_usuario})")
        self.geometry("1400x750")
        self.resizable(True, True)

        self.main_frame = MainFrame(self)
        self.main_frame.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = App()
    app.mainloop()
