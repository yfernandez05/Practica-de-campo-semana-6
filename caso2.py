import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime


class DetectorFraudeApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Detector Probabilista de Fraudes Bancarios")
        self.root.geometry("900x650")
        self.root.minsize(850, 600)

        # Historial en memoria de transacciones analizadas
        self.historial_transacciones = []

        self.crear_interfaz()

    def crear_interfaz(self):
        # --- ESTILOS PRINCIPALES ---
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabel", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10, "bold"), padding=5)
        style.configure("Header.TLabel", font=("Arial", 14, "bold"))

        # CONTENEDOR PRINCIPAL
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Título
        title_label = ttk.Label(
            main_frame,
            text="Analizador de Riesgo de Transacciones - Modelo Probabilista",
            style="Header.TLabel",
            foreground="#2c3e50",
        )
        title_label.pack(pady=(0, 15))

        # PANEL SUPERIOR: FORMULARIO DE INGRESO
        form_frame = ttk.LabelFrame(
            main_frame, text=" Formulario de Ingreso de Transaccion ", padding="15"
        )
        form_frame.pack(fill=tk.X, pady=(0, 15))

        # Monto
        ttk.Label(form_frame, text="Monto de la Operacion (USD):").grid(
            row=0, column=0, sticky=tk.W, padx=5, pady=5
        )
        self.entry_monto = ttk.Entry(form_frame, font=("Arial", 10), width=15)
        self.entry_monto.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)

        # Hora
        ttk.Label(form_frame, text="Hora de la Transaccion (00-23):").grid(
            row=0, column=2, sticky=tk.W, padx=15, pady=5
        )
        self.entry_hora = ttk.Entry(form_frame, font=("Arial", 10), width=10)
        self.entry_hora.grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)

        # Frecuencia
        ttk.Label(
            form_frame, text="Frecuencia (Movimientos en la ultima hora):"
        ).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.entry_frecuencia = ttk.Entry(form_frame, font=("Arial", 10), width=15)
        self.entry_frecuencia.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)

        # Ubicación
        ttk.Label(form_frame, text="Ubicacion del Cliente:").grid(
            row=1, column=2, sticky=tk.W, padx=15, pady=5
        )
        self.combo_ubicacion = ttk.Combobox(
            form_frame,
            values=["Nacional Habitual", "Nacional Inhabitual", "Internacional"],
            state="readonly",
            width=18,
        )
        self.combo_ubicacion.set("Nacional Habitual")
        self.combo_ubicacion.grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)

        # Botón Analizar
        btn_analizar = ttk.Button(
            form_frame, text="Analizar Riesgo", command=self.analizar_riesgo
        )
        btn_analizar.grid(row=0, column=4, rowspan=2, padx=20, pady=5, sticky="ns")

        # PANEL CENTRAL: INDICADOR VISUAL Y RESULTADO
        result_frame = ttk.LabelFrame(
            main_frame, text=" Resultado del Analisis Actual ", padding="10"
        )
        result_frame.pack(fill=tk.X, pady=(0, 15))

        self.lbl_probabilidad = ttk.Label(
            result_frame,
            text="Probabilidad de Fraude: En espera de datos...",
            font=("Arial", 11, "bold"),
        )
        self.lbl_probabilidad.pack(side=tk.LEFT, padx=10)

        self.lbl_nivel_riesgo = tk.Label(
            result_frame,
            text="RIESGO: SIN ANALIZAR",
            font=("Arial", 11, "bold"),
            bg="#bdc3c7",
            fg="#ffffff",
            padx=15,
            pady=5,
        )
        self.lbl_nivel_riesgo.pack(side=tk.RIGHT, padx=10)

        # PANEL INFERIOR: HISTORIAL Y REPORTES Estadísticos
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.BOTH, expand=True)

        # Pestañas para organizar Historial, Gráficos y Reportes Críticos
        self.notebook = ttk.Notebook(bottom_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Pestaña 1: Historial General
        self.tab_historial = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(self.tab_historial, text=" Historial de Operaciones ")

        columnas = ("id", "monto", "hora", "frec", "ubicacion", "prob", "riesgo")
        self.tabla_historial = ttk.Treeview(
            self.tab_historial, columns=columnas, show="headings"
        )
        self.tabla_historial.heading("id", text="ID")
        self.tabla_historial.heading("monto", text="Monto (USD)")
        self.tabla_historial.heading("hora", text="Hora")
        self.tabla_historial.heading("frec", text="Frecuencia")
        self.tabla_historial.heading("ubicacion", text="Ubicacion")
        self.tabla_historial.heading("prob", text="Probabilidad")
        self.tabla_historial.heading("riesgo", text="Nivel Riesgo")

        for col in columnas:
            self.tabla_historial.column(col, anchor=tk.CENTER, width=100)
        self.tabla_historial.column("ubicacion", width=140)

        scroll_h = ttk.Scrollbar(
            self.tab_historial, orient=tk.VERTICAL, command=self.tabla_historial.yview
        )
        self.tabla_historial.configure(yscrollcommand=scroll_h.set)
        self.tabla_historial.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_h.pack(side=tk.RIGHT, fill=tk.Y)

        # Pestaña 2: Reporte de Sospechosas (Riesgo Medio y Alto)
        self.tab_reporte = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(self.tab_reporte, text=" Reporte de Transacciones Sospechosas ")

        self.txt_reporte = tk.Text(
            self.tab_reporte, font=("Consolas", 10), bg="#fafafa", state=tk.DISABLED
        )
        self.txt_reporte.pack(fill=tk.BOTH, expand=True)

        # Pestaña 3: Gráficos Estadísticos (Renderizado mediante Canvas básico)
        self.tab_graficos = ttk.Frame(self.notebook, padding="5")
        self.notebook.add(self.tab_graficos, text=" Graficos Estadisticos ")

        self.canvas_grafico = tk.Canvas(self.tab_graficos, bg="#ffffff")
        self.canvas_grafico.pack(fill=tk.BOTH, expand=True)
        self.canvas_grafico.bind("<Configure>", lambda e: self.dibujar_graficos())

    # --- ALGORITMO PROBABILISTA: NAIVE BAYES SIMPLIFICADO ---

    def calcular_probabilidad_fraude(self, monto, hora, frecuencia, ubicacion):
        """Calcula la probabilidad final basándose en el producto de

        probabilidades condicionales simuladas (Score Bayesiano).
        """
        # 1. Probabilidad Base (Prior) de que una transacción sea fraude de forma general
        p_fraude = 0.02

        # 2. Factores condicionales P(Característica | Fraude)
        # Factor Monto
        if monto > 5000:
            f_monto = 0.85
        elif monto > 1000:
            f_monto = 0.55
        else:
            f_monto = 0.15

        # Factor Hora (Horarios nocturnos de la madrugada poseen mayor peso condicional)
        if 0 <= hora <= 5:
            f_hora = 0.75
        elif 22 <= hora <= 23:
            f_hora = 0.45
        else:
            f_hora = 0.15

        # Factor Frecuencia
        if frecuencia > 7:
            f_frec = 0.80
        elif frecuencia > 3:
            f_frec = 0.40
        else:
            f_frec = 0.10

        # Factor Ubicación
        if ubicacion == "Internacional":
            f_ubic = 0.80
        elif ubicacion == "Nacional Inhabitual":
            f_ubic = 0.50
        else:
            f_ubic = 0.10

        # Combinación multiplicativa de los pesos probabilísticos condicionales
        score_combinado = p_fraude * f_monto * f_hora * f_frec * f_ubic

        # Normalización matemática aproximada para escalarlo a un porcentaje de 0 a 100%
        probabilidad_final = (score_combinado / (score_combinado + 0.0001)) * 100

        # Forzar límites realistas basados en condiciones extremas
        if monto > 10000 and ubicacion == "Internacional" and (0 <= hora <= 5):
            probabilidad_final = max(probabilidad_final, 94.5)

        return round(probabilidad_final, 2)

    # --- ACCIONES Y PROCESAMIENTO ---

    def analizar_riesgo(self):
        # Validaciones de Entrada
        try:
            monto = float(self.entry_monto.get())
            if monto <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror(
                "Error de Entrada", "El monto debe ser un numero numerico mayor a cero."
            )
            return

        try:
            hora = int(self.entry_hora.get())
            if not (0 <= hora <= 23):
                raise ValueError()
        except ValueError:
            messagebox.showerror(
                "Error de Entrada", "La hora debe ser un numero entero entre 0 y 23."
            )
            return

        try:
            frecuencia = int(self.entry_frecuencia.get())
            if frecuencia < 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror(
                "Error de Entrada", "La frecuencia debe ser un numero entero no negativo."
            )
            return

        ubicacion = self.combo_ubicacion.get()

        # Ejecución del algoritmo probabilista
        probabilidad = self.calcular_probabilidad_fraude(
            monto, hora, frecuencia, ubicacion
        )

        # Clasificación del riesgo
        if probabilidad < 25.0:
            riesgo = "Bajo"
            color_fondo = "#2ecc71"  # Verde
        elif probabilidad < 65.0:
            riesgo = "Medio"
            color_fondo = "#f39c12"  # Naranja
        else:
            riesgo = "Alto"
            color_fondo = "#e74c3c"  # Rojo

        # Actualizar Indicador Visual en Interfaz
        self.lbl_probabilidad.config(
            text=f"Probabilidad de Fraude: {probabilidad}%"
        )
        self.lbl_nivel_riesgo.config(
            text=f"RIESGO: {riesgo.upper()}", bg=color_fondo
        )

        # Almacenar en el Historial Interno
        id_transaccion = len(self.historial_transacciones) + 1
        transaccion_data = {
            "id": id_transaccion,
            "monto": monto,
            "hora": hora,
            "frecuencia": frecuencia,
            "ubicacion": ubicacion,
            "probabilidad": probabilidad,
            "riesgo": riesgo,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.historial_transacciones.append(transaccion_data)

        # Insertar en la tabla visual de historial
        self.tabla_historial.insert(
            "",
            tk.END,
            values=(
                id_transaccion,
                f"{monto:.2f}",
                hora,
                frecuencia,
                ubicacion,
                f"{probabilidad}%",
                riesgo,
            ),
        )

        # Actualizar reportes y gráficos
        self.actualizar_reporte_sospechosas()
        self.dibujar_graficos()

    def actualizar_reporte_sospechosas(self):
        """Actualiza la caja de texto con formato de reporte exclusivamente para

        transacciones clasificadas como riesgo Medio o Alto.
        """
        self.txt_reporte.config(state=tk.NORMAL)
        self.txt_reporte.delete("1.0", tk.END)

        self.txt_reporte.insert(tk.END, "=" * 80 + "\n")
        self.txt_reporte.insert(
            tk.END, "       REPORTE ALERTA: TRANSACCIONES CON RIESGO MEDIO / ALTO\n"
        )
        self.txt_reporte.insert(tk.END, "=" * 80 + "\n\n")
        self.txt_reporte.insert(
            tk.END,
            f"Filtro aplicado de forma automatica. Total alertas: "
            f"{len([t for t in self.historial_transacciones if t['riesgo'] in ['Medio', 'Alto']])}\n",
        )
        self.txt_reporte.insert(tk.END, "-" * 80 + "\n")

        for t in self.historial_transacciones:
            if t["riesgo"] in ["Medio", "Alto"]:
                linea = (
                    f"ID: {t['id']} | Fecha: {t['fecha']} | Monto: USD {t['monto']:.2f} | "
                    f"Ubicacion: {t['ubicacion']} | Probabilidad: {t['probabilidad']}% | "
                    f"Riesgo: {t['riesgo'].upper()}\n"
                )
                self.txt_reporte.insert(tk.END, linea)

        self.txt_reporte.config(state=tk.DISABLED)

    def dibujar_graficos(self):
        """Dibuja barras estadísticas dinámicas calculando la distribución de

        los niveles de riesgo en el Canvas nativo de Tkinter.
        """
        self.canvas_grafico.delete("all")

        # Dimensiones del Canvas
        ancho = self.canvas_grafico.winfo_width()
        alto = self.canvas_grafico.winfo_height()

        if ancho < 10 or alto < 10:
            return  # Previene problemas en la primera carga antes del renderizado

        # Conteo de categorías
        conteo = {"Bajo": 0, "Medio": 0, "Alto": 0}
        for t in self.historial_transacciones:
            conteo[t["riesgo"]] += 1

        total = len(self.historial_transacciones)
        if total == 0:
            self.canvas_grafico.create_text(
                ancho / 2,
                alto / 2,
                text="No hay datos suficientes para graficar. Ingrese transacciones.",
                font=("Arial", 11),
                fill="#7f8c8d",
            )
            return

        # Dibujo de las Barras del Gráfico Estadístico
        categorias = ["Bajo", "Medio", "Alto"]
        colores = ["#2ecc71", "#f39c12", "#e74c3c"]

        # Configuración geométrica del gráfico
        margen_izq = 100
        base_y = alto - 80
        altura_max_barra = alto - 150
        ancho_barra = (ancho - margen_izq - 50) / 3

        self.canvas_grafico.create_text(
            ancho / 2,
            30,
            text="Distribucion del Nivel de Riesgo en el Historial",
            font=("Arial", 12, "bold"),
            fill="#2c3e50",
        )

        for i, cat in enumerate(categorias):
            # Calcular altura porcentual
            porcentaje = conteo[cat] / total
            altura_barra = porcentaje * altura_max_barra

            # Coordenadas de los rectángulos
            x0 = margen_izq + (i * ancho_barra) + 20
            y0 = base_y - altura_barra
            x1 = x0 + ancho_barra - 40
            y1 = base_y

            # Dibujar rectángulo de la barra correspondiente
            self.canvas_grafico.create_rectangle(
                x0, y0, x1, y1, fill=colores[i], outline="#7f8c8d"
            )

            # Texto superior de la barra (conteo numérico y porcentaje)
            self.canvas_grafico.create_text(
                (x0 + x1) / 2,
                y0 - 15,
                text=f"{conteo[cat]} ({porcentaje*100:.1f}%)",
                font=("Arial", 10, "bold"),
                fill="#2c3e50",
            )

            # Etiqueta inferior de categoría
            self.canvas_grafico.create_text(
                (x0 + x1) / 2,
                base_y + 20,
                text=f"Riesgo {cat}",
                font=("Arial", 10, "bold"),
                fill="#2c3e50",
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = DetectorFraudeApp(root)
    root.mainloop()