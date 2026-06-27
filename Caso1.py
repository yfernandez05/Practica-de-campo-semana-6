import tkinter as tk
from tkinter import messagebox, ttk
import random
from datetime import datetime


class SimuladorSorteoApp:

    def __init__(self, root):
        self.root = root
        self.root.title(
            "Simulador de Sorteo Inteligente - Asignación de Becas"
        )
        self.root.geometry("850x650")
        self.root.minsize(800, 600)

        # Estado de la aplicación
        self.estudiantes = []  # Lista de strings (nombres de los estudiantes)
        self.ganadores = []  # Lista de strings con los ganadores del último sorteo

        self.crear_interfaz()

    def crear_interfaz(self):
        # --- ESTILOS ---
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10, "bold"), padding=5)
        style.configure("Header.TLabel", font=("Arial", 14, "bold"))

        # --- CONTENEDOR PRINCIPAL ---
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título de la aplicación
        title_label = ttk.Label(
            main_frame,
            text="Sistema de Sorteo Transparente de Becas",
            style="Header.TLabel",
            foreground="#1a5276",
        )
        title_label.pack(pady=(0, 15))

        # --- SECCIÓN SUPERIOR: REGISTRO Y CONFIGURACIÓN ---
        top_frame = ttk.LabelFrame(main_frame, text=" Registro y Configuración ", padding="10")
        top_frame.pack(fill=tk.X, pady=(0, 10))

        # Registro de estudiante
        ttk.Label(top_frame, text="Nombre del Estudiante:").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=5
        )
        self.entry_nombre = ttk.Entry(top_frame, font=("Arial", 11), width=30)
        self.entry_nombre.grid(row=0, column=1, padx=5, pady=5)
        self.entry_nombre.bind("<Return>", lambda event: self.registrar_estudiante())

        btn_registrar = ttk.Button(
            top_frame, text="Registrar", command=self.registrar_estudiante
        )
        btn_registrar.grid(row=0, column=2, padx=5, pady=5)

        # Separador interno
        ttk.Separator(top_frame, orient=tk.VERTICAL).grid(
            row=0, column=3, rowspan=2, sticky="ns", padx=15
        )

        # Cantidad de becas a sortear
        ttk.Label(top_frame, text="Número de Becas:").grid(
            row=0, column=4, sticky=tk.W, padx=5, pady=5
        )
        self.spin_becas = ttk.Spinbox(top_frame, from_=1, to=100, width=5, font=("Arial", 10))
        self.spin_becas.set(1)
        self.spin_becas.grid(row=0, column=5, padx=5, pady=5)

        # --- SECCIÓN CENTRAL: TABLA DE PARTICIPANTES Y ESTADÍSTICAS ---
        middle_frame = ttk.Frame(main_frame)
        middle_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        # Sub-panel Izquierdo: Tabla
        table_frame = ttk.LabelFrame(middle_frame, text=" Lista de Inscritos ", padding="5")
        table_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Configuración de la Tabla (Treeview)
        columnas = ("id", "nombre")
        self.tabla = ttk.Treeview(table_frame, columns=columnas, show="headings", selectmode="browse")
        self.tabla.heading("id", text="N°")
        self.tabla.heading("nombre", text="Nombre Completo del Estudiante")
        self.tabla.column("id", width=50, stretch=tk.NO, anchor=tk.CENTER)
        self.tabla.column("nombre", minwidth=200, stretch=tk.YES)

        # Scrollbar para la tabla
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)
        self.tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Sub-panel Derecho: Estadísticas
        # 1. Definimos el ancho al crear el widget (opcional, ayuda a darle consistencia)
        self.stats_frame = ttk.LabelFrame(middle_frame, text=" Estadísticas de Participación ", padding="10", width=220)
        self.stats_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))

        # 2. Para evitar que el contenedor se encoja si no tiene suficiente contenido interno:
        self.stats_frame.pack_propagate(False)

        self.lbl_total_inscritos = ttk.Label(self.stats_frame, text="Total Inscritos: 0", font=("Arial", 10, "bold"))
        self.lbl_total_inscritos.pack(anchor=tk.W, pady=5)

        self.lbl_probabilidad = ttk.Label(self.stats_frame, text="Probabilidad por Beca: 0.00%", font=("Arial", 10))
        self.lbl_probabilidad.pack(anchor=tk.W, pady=5)

        # --- SECCIÓN INFERIOR: ACCIONES Y RESULTADOS ---
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.BOTH, expand=False, pady=(10, 0))

        # Botonera de acciones principales
        btn_panel = ttk.Frame(bottom_frame)
        btn_panel.pack(fill=tk.X, pady=(0, 5))

        self.btn_sorteo = ttk.Button(
            btn_panel,
            text="Realizar Sorteo",
            command=self.realizar_sorteo,
            style="TButton",
        )
        self.btn_sorteo.pack(side=tk.LEFT, padx=(0, 10))

        self.btn_reporte = ttk.Button(
            btn_panel,
            text="Generar Reporte",
            command=self.generar_reporte,
            state=tk.DISABLED,
        )
        self.btn_reporte.pack(side=tk.LEFT)

        btn_limpiar = ttk.Button(
            btn_panel, text="Limpiar Todo", command=self.reiniciar_sistema
        )
        btn_limpiar.pack(side=tk.RIGHT)

        # Área de resultados de ganadores
        results_frame = ttk.LabelFrame(bottom_frame, text=" Resultados del Sorteo ", padding="10")
        results_frame.pack(fill=tk.BOTH, expand=False)

        self.txt_resultados = tk.Text(
            results_frame,
            height=6,
            font=("Consolas", 11),
            bg="#f4f6f7",
            fg="#1f618d",
            state=tk.DISABLED,
        )
        self.txt_resultados.pack(fill=tk.BOTH, expand=True)

    # --- LÓGICA DEL SISTEMA ---

    def registrar_estudiante(self):
        nombre = self.entry_nombre.get().strip()

        if not nombre:
            messagebox.showwarning(
                "Campo Vacío", "Por favor, ingrese el nombre del estudiante."
            )
            return

        if nombre in self.estudiantes:
            messagebox.showwarning(
                "Estudiante Duplicado", f"'{nombre}' ya se encuentra registrado."
            )
            return

        # Agregar al estado e interfaz
        self.estudiantes.append(nombre)
        num_orden = len(self.estudiantes)
        self.tabla.insert("", tk.END, values=(num_orden, nombre))

        # Limpiar campo y actualizar métricas
        self.entry_nombre.delete(0, tk.END)
        self.actualizar_estadisticas()

    def actualizar_estadisticas(self):
        total = len(self.estudiantes)
        self.lbl_total_inscritos.config(text=f"Total Inscritos: {total}")

        if total > 0:
            probabilidad = (1 / total) * 100
            self.lbl_probabilidad.config(
                text=f"Probabilidad por Beca: {probabilidad:.2f}%"
            )
        else:
            self.lbl_probabilidad.config(text="Probabilidad por Beca: 0.00%")

    def realizar_sorteo(self):
        if not self.estudiantes:
            messagebox.showerror(
                "Error", "No hay estudiantes registrados para realizar el sorteo."
            )
            return

        try:
            cantidad_becas = int(self.spin_becas.get())
        except ValueError:
            messagebox.showerror(
                "Error", "Ingrese una cantidad válida de becas."
            )
            return

        if cantidad_becas <= 0:
            messagebox.showwarning(
                "Cantidad Inválida", "El número de becas debe ser mayor a 0."
            )
            return

        # Control de restricciones: Validar que no se pidan más becas que alumnos existentes
        if cantidad_becas > len(self.estudiantes):
            messagebox.showwarning(
                "Aviso del Sistema",
                f"Solo hay {len(self.estudiantes)} estudiantes inscritos. "
                f"Se ajustará el sorteo al máximo disponible.",
            )
            cantidad_becas = len(self.estudiantes)
            self.spin_becas.set(cantidad_becas)

        # ALGORITMO PROBABILISTA: Selección aleatoria uniforme sin repetición
        # random.sample garantiza la equiprobabilidad matemática en la muestra seleccionada.
        self.ganadores = random.sample(self.estudiantes, cantidad_becas)

        # Desplegar los resultados en la interfaz gráfica
        self.txt_resultados.config(state=tk.NORMAL)
        self.txt_resultados.delete("1.0", tk.END)

        self.txt_resultados.insert(
            tk.END, f"SORTEO EFECTUADO EL: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        )
        self.txt_resultados.insert(
            tk.END, f"Cantidad de becas asignadas: {cantidad_becas}\n"
        )
        self.txt_resultados.insert(tk.END, "-" * 60 + "\n")

        for i, ganador in enumerate(self.ganadores, 1):
            self.txt_resultados.insert(
                tk.END, f"GANADOR N° {i}: {ganador}\n"
            )

        self.txt_resultados.config(state=tk.DISABLED)
        self.btn_reporte.config(state=tk.NORMAL)  # Habilitar generación de reportes

    def generar_reporte(self):
        if not self.ganadores:
            messagebox.showwarning("Sin datos", "No hay un sorteo vigente para exportar.")
            return

        nombre_archivo = f"reporte_ganadores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        try:
            with open(nombre_archivo, "w", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write("        REPORTE OFICIAL - INSTITUCIÓN EDUCATIVA\n")
                f.write("             ASIGNACIÓN TRANSPARENTE DE BECAS\n")
                f.write("=" * 60 + "\n\n")
                f.write(f"Fecha del Sorteo: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write(f"Total de Alumnos Participantes: {len(self.estudiantes)}\n")
                f.write(f"Total de Becas Distribuidas: {len(self.ganadores)}\n\n")
                f.write("LISTADO OFICIAL DE GANADORES:\n")
                f.write("-" * 40 + "\n")

                for i, ganador in enumerate(self.ganadores, 1):
                    f.write(f" [{i}] {ganador}\n")

                f.write("-" * 40 + "\n\n")
                f.write("Firma de la Comisión Organizadora y Validación del Sistema\n")

            messagebox.showinfo(
                "Reporte Generado",
                f"El reporte se ha guardado exitosamente como:\n'{nombre_archivo}'",
            )
        except Exception as e:
            messagebox.showerror(
                "Error de Guardado",
                f"No se pudo escribir el archivo físico: {str(e)}",
            )

    def reiniciar_sistema(self):
        if messagebox.askyesno(
            "Confirmar Acción", "¿Está seguro de que desea reiniciar todo el simulador?"
        ):
            self.estudiantes.clear()
            self.ganadores.clear()

            # Limpiar elementos visuales
            for item in self.tabla.get_children():
                self.tabla.delete(item)

            self.entry_nombre.delete(0, tk.END)
            self.spin_becas.set(1)

            self.txt_resultados.config(state=tk.NORMAL)
            self.txt_resultados.delete("1.0", tk.END)
            self.txt_resultados.config(state=tk.DISABLED)

            self.btn_reporte.config(state=tk.DISABLED)
            self.actualizar_estadisticas()


if __name__ == "__main__":
    root = tk.Tk()
    app = SimuladorSorteoApp(root)
    root.mainloop()