from PySide6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False


class ChartTheme:
    DARK = {
        "bg": "#1E293B",
        "text": "#F1F5F9",
        "grid": "#334155",
        "colors": ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#EC4899"],
    }
    LIGHT = {
        "bg": "#FFFFFF",
        "text": "#1E293B",
        "grid": "#E2E8F0",
        "colors": ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#EC4899"],
    }


class BaseChart(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_dark = False
        self.figure = Figure(figsize=(6, 4), dpi=100)
        self.figure.patch.set_facecolor("none")
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)

        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        if HAS_SEABORN:
            sns.set_style("darkgrid" if self.is_dark else "whitegrid")
            sns.set_palette("husl")

        self.figure.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.12)

    def get_theme(self):
        return ChartTheme.DARK if self.is_dark else ChartTheme.LIGHT

    def apply_theme_to_axes(self, ax):
        theme = self.get_theme()
        ax.set_facecolor(theme["bg"])
        ax.tick_params(colors=theme["text"], labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(theme["grid"])
        ax.spines["bottom"].set_color(theme["grid"])
        ax.grid(True, color=theme["grid"], alpha=0.5, linewidth=0.5)
        if ax.title:
            ax.title.set_color(theme["text"])
            ax.title.set_fontsize(12)
            ax.title.set_fontweight("bold")
        if ax.get_legend():
            for text in ax.get_legend().get_texts():
                text.set_color(theme["text"])
        return theme

    def animate_update(self):
        self.canvas.draw_idle()

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        if HAS_SEABORN:
            sns.set_style("darkgrid" if is_dark else "whitegrid")


class SalesChart(BaseChart):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ax = self.figure.add_subplot(111)
        self.line = None
        self.period = "daily"

    def update_chart(self, data, period="daily"):
        self.period = period
        self.ax.clear()

        if not data:
            self.ax.text(0.5, 0.5, "No data available", ha="center", va="center",
                        transform=self.ax.transAxes, fontsize=12, color="#94A3B8")
            self.animate_update()
            return

        labels = [d.get("label", str(i)) for i, d in enumerate(data)]
        values = [d.get("value", 0) for d in data]

        theme = self.apply_theme_to_axes(self.ax)

        self.line = self.ax.plot(labels, values, color="#3B82F6", linewidth=2.5,
                                marker="o", markersize=6, markerfacecolor="#3B82F6",
                                markeredgecolor="white", markeredgewidth=1)

        self.ax.fill_between(range(len(values)), values, alpha=0.1, color="#3B82F6")

        period_labels = {"daily": "Days", "weekly": "Weeks", "monthly": "Months", "yearly": "Years"}
        self.ax.set_ylabel(period_labels.get(period, ""), color=theme["text"], fontsize=10)

        self.ax.set_xlim(-0.5, len(labels) - 0.5)

        min_val = min(values) if values else 0
        max_val = max(values) if values else 1
        padding = (max_val - min_val) * 0.1 if max_val > min_val else 1
        self.ax.set_ylim(min_val - padding, max_val + padding)

        self.figure.tight_layout()
        self.animate_update()


class PieChart(BaseChart):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ax = self.figure.add_subplot(111)

    def update_chart(self, labels, values, title=""):
        self.ax.clear()

        if not labels or not values:
            self.ax.text(0.5, 0.5, "No data available", ha="center", va="center",
                        transform=self.ax.transAxes, fontsize=12, color="#94A3B8")
            self.animate_update()
            return

        theme = self.get_theme()
        self.ax.set_facecolor("none")

        colors = theme["colors"][:len(labels)]
        wedges, texts, autotexts = self.ax.pie(
            values, labels=None, autopct="%1.1f%%", startangle=90,
            colors=colors, wedgeprops=dict(width=0.4, edgecolor="white", linewidth=2),
            pctdistance=0.75, textprops=dict(color=theme["text"], fontsize=9)
        )

        for i, (label, value) in enumerate(zip(labels, values)):
            angle = (wedges[i].theta2 - wedges[i].theta1) / 2 + wedges[i].theta1
            x = 1.3 * wedges[i].r * np.cos(np.radians(angle))
            y = 1.3 * wedges[i].r * np.sin(np.radians(angle))
            self.ax.text(x, y, label, ha="center", va="center", fontsize=9, color=theme["text"])

        if title:
            self.ax.set_title(title, color=theme["text"], fontsize=12, fontweight="bold", pad=20)

        centre_circle = plt.Circle((0, 0), 0.55, fc=theme["bg"], edgecolor="none")
        self.ax.add_artist(centre_circle)

        total = sum(values)
        self.ax.text(0, 0, f"{total}", ha="center", va="center",
                    fontsize=18, fontweight="bold", color=theme["text"])
        self.ax.text(0, -0.12, "Total", ha="center", va="center",
                    fontsize=9, color="#94A3B8")

        self.ax.axis("equal")
        self.figure.tight_layout()
        self.animate_update()

    def update_theme(self, is_dark):
        super().update_theme(is_dark)
        if hasattr(self, "ax"):
            self.ax.set_facecolor("none")


class BarChart(BaseChart):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.ax = self.figure.add_subplot(111)

    def update_chart(self, categories, values, title="", color="#2563EB"):
        self.ax.clear()

        if not categories or not values:
            self.ax.text(0.5, 0.5, "No data available", ha="center", va="center",
                        transform=self.ax.transAxes, fontsize=12, color="#94A3B8")
            self.animate_update()
            return

        theme = self.apply_theme_to_axes(self.ax)

        x_pos = range(len(categories))
        bars = self.ax.bar(x_pos, values, color=color, width=0.6, edgecolor="white", linewidth=0.5)

        for bar in bars:
            height = bar.get_height()
            self.ax.text(bar.get_x() + bar.get_width() / 2., height + max(values) * 0.01,
                        f"{height:.0f}", ha="center", va="bottom", fontsize=8,
                        color=theme["text"], fontweight="bold")

        self.ax.set_xticks(x_pos)
        self.ax.set_xticklabels(categories, rotation=30, ha="right", fontsize=9)

        if title:
            self.ax.set_title(title, color=theme["text"], fontsize=12, fontweight="bold")

        min_val = min(values) if values else 0
        max_val = max(values) if values else 1
        padding = max_val * 0.1 if max_val > 0 else 1
        self.ax.set_ylim(0, max_val + padding)

        self.figure.tight_layout()
        self.animate_update()


import numpy as np
