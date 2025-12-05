import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
import sympy as sp

# =======================================
#   CLASE ORIGINAL DEL ANALIZADOR
# =======================================
class SurfaceAnalyzer:
    def __init__(self, func_str, x_range, y_range, points=100):
        self.func_str = func_str
        self.x_range = x_range
        self.y_range = y_range
        self.points = points
        self.x_sym, self.y_sym = sp.symbols('x y')
        self.func_lambda = None
        self.X = None
        self.Y = None
        self.Z = None

    def parse_function(self):
        expr = sp.sympify(self.func_str)
        if not expr.free_symbols.issubset({self.x_sym, self.y_sym}):
            raise ValueError("Solo puedes usar variables x e y.")

        self.func_lambda = sp.lambdify((self.x_sym, self.y_sym), expr, modules='numpy')

    def generate_mesh(self):
        x = np.linspace(self.x_range[0], self.x_range[1], self.points)
        y = np.linspace(self.y_range[0], self.y_range[1], self.points)
        self.X, self.Y = np.meshgrid(x, y)
        self.Z = self.func_lambda(self.X, self.Y)

        if np.isscalar(self.Z):
            self.Z = np.full_like(self.X, self.Z)
        elif self.Z.shape != self.X.shape:
            self.Z = np.broadcast_to(self.Z, self.X.shape)

    def calculate_volume_trapezoidal(self):
        x_axis = np.linspace(self.x_range[0], self.x_range[1], self.points)
        y_axis = np.linspace(self.y_range[0], self.y_range[1], self.points)
        integral_x = np.trapz(self.Z, x=x_axis, axis=1)
        return np.trapz(integral_x, x=y_axis)

    def plot_surface(self, volume_val):
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(111, projection='3d')

        surf = ax.plot_surface(self.X, self.Y, self.Z, cmap=cm.viridis,
                               linewidth=0, antialiased=False, alpha=0.8)

        fig.colorbar(surf, shrink=0.5, aspect=5, label='f(x, y)')
        ax.set_title(f"Superficie: z = {self.func_str}\nVolumen: {volume_val:.4f}", fontsize=14)
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")

        ax.view_init(30, -60)
        plt.show()

# =======================================
#       FUNCIONES DE LA INTERFAZ
# =======================================

def agregar(texto):
    entry_func.insert(tk.END, texto)

def borrar():
    entry_func.delete(0, tk.END)

def calcular():
    try:
        func = entry_func.get()
        x_min = float(entry_xmin.get())
        x_max = float(entry_xmax.get())
        y_min = float(entry_ymin.get())
        y_max = float(entry_ymax.get())

        if x_min >= x_max or y_min >= y_max:
            messagebox.showerror("Error", "Los límites deben ser válidos.")
            return

        analyzer = SurfaceAnalyzer(func, (x_min, x_max), (y_min, y_max))
        analyzer.parse_function()
        analyzer.generate_mesh()
        vol = analyzer.calculate_volume_trapezoidal()

        label_result.config(text=f"Volumen: {vol:.6f}")
        analyzer.plot_surface(vol)

    except Exception as e:
        messagebox.showerror("Error", str(e))

# =======================================
#           INTERFAZ TKINTER
# =======================================

root = tk.Tk()
root.title("Calculadora de Superficies 3D")
root.geometry("420x620")

# Entrada de función
ttk.Label(root, text="Función f(x, y):", font=("Arial", 12)).pack(pady=5)
entry_func = ttk.Entry(root, width=40, font=("Arial", 12))
entry_func.pack(pady=5)

# =======================
#   BOTONES DE CALCULADORA
# =======================

frame_buttons = ttk.Frame(root)
frame_buttons.pack(pady=10)

botones = [
    ("7","8","9","/"),
    ("4","5","6","*"),
    ("1","2","3","-"),
    ("0",".","(",")"),
    ("sin(","cos(","tan(","+"),
    ("exp(","log(","sqrt(","")
]

for fila in botones:
    row_frame = ttk.Frame(frame_buttons)
    row_frame.pack()
    for b in fila:
        ttk.Button(row_frame, text=b, width=8, command=lambda t=b: agregar(t)).pack(side="left", padx=2, pady=2)

ttk.Button(root, text="Borrar", command=borrar, width=25).pack(pady=5)

# =======================
#   ENTRADA DE LÍMITES
# =======================

ttk.Label(root, text="Límites de X:", font=("Arial", 11)).pack()
frame_x = ttk.Frame(root)
frame_x.pack()
entry_xmin = ttk.Entry(frame_x, width=10)
entry_xmin.grid(row=0, column=0, padx=5)
entry_xmax = ttk.Entry(frame_x, width=10)
entry_xmax.grid(row=0, column=1, padx=5)

ttk.Label(root, text="Límites de Y:", font=("Arial", 11)).pack()
frame_y = ttk.Frame(root)
frame_y.pack()
entry_ymin = ttk.Entry(frame_y, width=10)
entry_ymin.grid(row=0, column=0, padx=5)
entry_ymax = ttk.Entry(frame_y, width=10)
entry_ymax.grid(row=0, column=1, padx=5)

# =======================
#   CALCULAR
# =======================

ttk.Button(root, text="Calcular y Graficar", command=calcular, width=25).pack(pady=15)

label_result = ttk.Label(root, text="Volumen:", font=("Arial", 12))
label_result.pack(pady=10)

root.mainloop()