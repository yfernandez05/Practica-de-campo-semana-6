import tkinter as tk
from tkinter import messagebox, ttk
import random
import math


class SimuladorMonteCarloPiApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Simulador Monte Carlo - Estimacion de Pi")
        self.root.geometry("850x600")
        self.root.minsize(800, 550)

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

        # Encabezado institucional
        title_label = ttk.Label(
            main_frame,
            text="Simulador Probabilista de Monte Carlo para la Estimacion de Pi",
            style="Header.TLabel",
            foreground="#2e4053",
        )
        title_label.pack(pady=(0, 15))

        # PANEL SUPERIOR: CONFIGURACIÓN DE PARÁMETROS
        config_frame = ttk.LabelFrame(
            main_frame, text=" Parametros de la Simulacion ", padding="10"
        )
        config_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(config_frame, text="Numero de Simulaciones (Puntos a generar):").pack(
            side=tk.LEFT, padx=5
        )

        # Entrada para la cantidad de iteraciones numéricas
        self.entry_simulaciones = ttk.Entry(config_frame, font=("Arial", 10), width=15)
        self.entry_simulaciones.insert(0, "1000")  # Valor por defecto sugerido
        self.entry_simulaciones.pack(side=tk.LEFT, padx=5)

        btn_ejecutar = ttk.Button(
            config_frame, text="Ejecutar Simulacion", command=self.ejecutar_simulacion
        )
        btn_ejecutar.pack(side=tk.LEFT, padx=15)

        # PANEL CENTRAL: DIVISIÓN GRÁFICO / DATOS
        body_frame = ttk.Frame(main_frame)
        body_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        # Área Gráfica (Canvas para el cuadrante geométrico)
        self.canvas_frame = ttk.LabelFrame(
            body_frame, text=" Grafico Bidimensional del Experimento ", padding="5"
        )
        self.canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        self.canvas = tk.Canvas(self.canvas_frame, bg="#ffffff", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self.dibujar_escenario_vacio())

        # Área de Visualización Numérica y Métricas de Error
        self.panel_datos = ttk.LabelFrame(
            body_frame, text=" Resultados y Comparativa ", padding="15", width=260
        )
        self.panel_datos.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        self.panel_datos.pack_propagate(False)

        # Métricas del Sorteo Estadístico
        ttk.Label(self.panel_datos, text="Puntos Totales:", font=("Arial", 10, "bold")).pack(
            anchor=tk.W, pady=(0, 2)
        )
        self.lbl_puntos_totales = ttk.Label(self.panel_datos, text="0", font=("Consolas", 11))
        self.lbl_puntos_totales.pack(anchor=tk.W, pady=(0, 15))

        ttk.Label(self.panel_datos, text="Puntos dentro del Circulo:", font=("Arial", 10, "bold")).pack(
            anchor=tk.W, pady=(0, 2)
        )
        self.lbl_puntos_dentro = ttk.Label(self.panel_datos, text="0", font=("Consolas", 11), foreground="#27ae60")
        self.lbl_puntos_dentro.pack(anchor=tk.W, pady=(0, 15))

        ttk.Label(self.panel_datos, text="Valor Real de Pi:", font=("Arial", 10, "bold")).pack(
            anchor=tk.W, pady=(0, 2)
        )
        self.lbl_pi_real = ttk.Label(self.panel_datos, text=str(math.pi)[:9], font=("Consolas", 11))
        self.lbl_pi_real.pack(anchor=tk.W, pady=(0, 15))

        ttk.Label(self.panel_datos, text="Valor Estimado de Pi:", font=("Arial", 10, "bold")).pack(
            anchor=tk.W, pady=(0, 2)
        )
        self.lbl_pi_estimado = ttk.Label(
            self.panel_datos, text="0.0000", font=("Consolas", 12, "bold"), foreground="#2980b9"
        )
        self.lbl_pi_estimado.pack(anchor=tk.W, pady=(0, 15))

        ttk.Label(self.panel_datos, text="Error Porcentual:", font=("Arial", 10, "bold")).pack(
            anchor=tk.W, pady=(0, 2)
        )
        self.lbl_error = ttk.Label(
            self.panel_datos, text="0.00%", font=("Consolas", 11, "bold"), foreground="#c0392b"
        )
        self.lbl_error.pack(anchor=tk.W)

    # --- LÓGICA GRÁFICA INICIAL ---

    def obtener_dimensiones_canvas(self):
        """Calcula el tamaño del cuadrado máximo que cabe de forma simétrica

        en el Canvas dinámico.
        """
        ancho = self.canvas.winfo_width()
        alto = self.canvas.winfo_height()
        dimension = min(ancho, alto) - 40
        if dimension < 50:
            dimension = 350  # Tamaño base por defecto para el primer dibujo
        
        # Centrado geométrico
        x_offset = (ancho - dimension) / 2
        y_offset = (alto - dimension) / 2
        return dimension, x_offset, y_offset

    def dibujar_escenario_vacio(self):
        """Limpia el Canvas y genera el borde cuadrado contenedor junto a

        la circunferencia de control matemático.
        """
        self.canvas.delete("all")
        dim, x_off, y_off = self.obtener_dimensiones_canvas()

        # Dibujar Cuadrado Contenedor [-1, 1]
        self.canvas.create_rectangle(
            x_off, y_off, x_off + dim, y_off + dim, outline="#7f8c8d", width=2
        )

        # Dibujar Circunferencia de Inscripción (Radio r = dim / 2)
        self.canvas.create_oval(
            x_off, y_off, x_off + dim, y_off + dim, outline="#34495e", width=2
        )

    # --- ALGORITMO PROBABILISTA DE MONTE CARLO ---

    def ejecutar_simulacion(self):
        # Validar entrada numérica de iteraciones
        try:
            n_simulaciones = int(self.entry_simulaciones.get())
            if n_simulaciones <= 0:
                raise ValueError()
        except ValueError:
            messagebox.showerror(
                "Error de Entrada",
                "Por favor, introduzca un numero entero mayor a cero.",
            )
            return

        # Restricción interna de renderizado para evitar congelamientos en el hilo principal
        if n_simulaciones > 50000:
            if not messagebox.askyesno(
                "Aviso de Rendimiento",
                "Generar mas de 50,000 puntos en pantalla puede ralentizar la interfaz.\n"
                "¿Desea continuar con la operacion?",
            ):
                return

        # Reiniciar gráfico base
        self.dibujar_escenario_vacio()
        dim, x_off, y_off = self.obtener_dimensiones_canvas()
        radio = dim / 2
        centro_x = x_off + radio
        centro_y = y_off + radio

        puntos_dentro = 0

        # Muestreo probabilístico mediante coordenadas uniformes
        for _ in range(n_simulaciones):
            # Generar números pseudoaleatorios flotantes uniformes en el rango [-1, 1]
            x = random.uniform(-1, 1)
            y = random.uniform(-1, 1)

            # Criterio geométrico: Ecuación cartesiana de la circunferencia unitaria
            distancia_al_centro_al_cuadrado = x**2 + y**2

            if distancia_al_centro_al_cuadrado <= 1.0:
                puntos_dentro += 1
                color_punto = "#2ecc71"  # Verde si cae dentro del área circular
            else:
                color_punto = "#e74c3c"  # Rojo si cae fuera del área circular

            # Mapeo a las coordenadas físicas en píxeles del Canvas de la GUI
            px = centro_x + (x * radio)
            py = centro_y - (y * radio)  # Invertir el eje Y en las coordenadas de pantalla

            # Dibujar el punto en la cuadrícula visual como un píxel/óvalo diminuto
            self.canvas.create_oval(
                px - 1, py - 1, px + 1, py + 1, fill=color_punto, outline=color_punto
            )

        # --- CÁLCULO ESTADÍSTICO DE RESULTADOS ---
        pi_estimado = 4 * (puntos_dentro / n_simulaciones)
        error_absoluto = abs(pi_estimado - math.pi)
        error_porcentual = (error_absoluto / math.pi) * 100

        # Actualizar etiquetas de datos en la interfaz de usuario
        self.lbl_puntos_totales.config(text=f"{n_simulaciones:,}")
        self.lbl_puntos_dentro.config(text=f"{puntos_dentro:,}")
        self.lbl_pi_estimado.config(text=f"{pi_estimado:.6f}")
        self.lbl_error.config(text=f"{error_porcentual:.4f}%")


if __name__ == "__main__":
    root = tk.Tk()
    app = SimuladorMonteCarloPiApp(root)
    root.pack_propagate(False)
    root.mainloop()