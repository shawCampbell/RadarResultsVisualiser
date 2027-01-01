
import json
import sys
import numpy as np
from scipy.signal import spectrogram

from pathlib import Path
import json

from Plot_Tab import PlotTab

PROJECT_ROOT = Path(__file__).resolve().parents[2]

with open(PROJECT_ROOT /"config.json", "r", encoding="utf-8") as file:
    config = json.load(file)

from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTabWidget,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QLabel,
    QComboBox,
    QCheckBox,
    QDoubleSpinBox,
)

from matplotlib.backends.backend_qtagg import (
    FigureCanvasQTAgg as FigureCanvas,
    NavigationToolbar2QT as NavigationToolbar,
)
from matplotlib.figure import Figure


class RadarViewer(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Radar IQ Viewer")
        self.resize(1100, 750)

        # Data
        self.iq = None
        self.fs = None
        self.fc = None
        self.duration = 0

        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        # File controls
        file_layout = QHBoxLayout()

        self.load_button = QPushButton("Load JSON")
        self.load_button.clicked.connect(self.load_file)

        self.file_label = QLabel("No file loaded")

        file_layout.addWidget(self.load_button)
        file_layout.addWidget(self.file_label)
        file_layout.addStretch()

        layout.addLayout(file_layout)

        # Plot controls
        self.controls = QHBoxLayout()

        self.add_plot_type_box()

        self.unwrap_checkbox = QCheckBox("Unwrap phase")
        self.unwrap_checkbox.stateChanged.connect(self.update_plot)

        self.controls.addWidget(self.unwrap_checkbox)

        self.controls.addStretch()

        layout.addLayout(self.controls)

        # Time range controls
        time_layout = QHBoxLayout()

        time_layout.addWidget(QLabel("Start (ms):"))

        self.start_time = QDoubleSpinBox()
        self.start_time.setDecimals(3)
        self.start_time.setRange(0, 0)
        self.start_time.valueChanged.connect(self.update_plot)

        time_layout.addWidget(self.start_time)

        time_layout.addWidget(QLabel("End (ms):"))

        self.end_time = QDoubleSpinBox()
        self.end_time.setDecimals(3)
        self.end_time.setRange(0, 0)
        self.end_time.valueChanged.connect(self.update_plot)

        time_layout.addWidget(self.end_time)

        layout.addLayout(time_layout)

        # Matplotlib figure
        # self.figure = Figure()
        # self.canvas = FigureCanvas(self.figure)

        # self.toolbar = NavigationToolbar(self.canvas, self)

        # layout.addWidget(self.toolbar)
        # layout.addWidget(self.canvas)
        self.tabs = QTabWidget()

        self.phase_tab = PlotTab()
        self.spectrogram_tab = PlotTab()

        self.tabs.addTab(self.phase_tab, "Phase")
        self.tabs.addTab(self.spectrogram_tab, "Spectrogram")

        layout.addWidget(self.tabs)

        self.tabs.currentChanged.connect(self.update_plot)

    def add_plot_type_box(self):
        self.controls.addWidget(QLabel("Plot type:"))
        self.plot_type = QComboBox()  

        titles = [
            value["title"]
            for key, value in config["plot_types"].items()
        ]

        self.plot_type.addItems(titles)
        
        self.plot_type.currentTextChanged.connect(self.update_plot)
        self.controls.addWidget(self.plot_type)

    def load_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open radar JSON file",
            "",
            "JSON files (*.json)",
        )

        if not path:
            return

        try:
            with open(path, "r") as file:
                data = json.load(file)

            # Extract IQ data
            raw_iq = np.asarray(
                data["data"]["/iq"],
                dtype=float,
            ).reshape(-1, 2)

            self.iq = raw_iq[:, 0] + 1j * raw_iq[:, 1]

            # Extract metadata
            metadata = data["metadata"]["/"]["attrs"]

            self.fs = metadata["sample_rate_hz"]
            self.fc = metadata["fc_hz"]

            self.duration = len(self.iq) / self.fs

            # Update time controls without triggering intermediate plots
            self.start_time.blockSignals(True)
            self.end_time.blockSignals(True)

            self.start_time.setRange(0, self.duration * 1000)
            self.end_time.setRange(0, self.duration * 1000)

            self.start_time.setValue(0)
            self.end_time.setValue(self.duration * 1000)

            self.start_time.blockSignals(False)
            self.end_time.blockSignals(False)

            self.file_label.setText(path.split("/")[-1].split("\\")[-1])

            self.update_plot()

        except Exception as e:
            self.file_label.setText(f"Error loading file: {e}")
            print(f"Error loading file: {e}")

    def update_plot(self):
        if self.iq is None:
            return

        # tab = self.tabs.currentWidget()
        # ax = tab.ax
        # ax.clear()
        tab = self.tabs.currentWidget()
        tab.figure.clear()
        ax = tab.figure.add_subplot(111)

        start_idx, iq_segment = self.get_params()
        if len(iq_segment) == 0:
            return

        if tab == self.phase_tab:
            self.plot_phase(ax, iq_segment, start_idx)
        if tab == self.spectrogram_tab:
            self.plot_spectrogram(ax, iq_segment, start_idx, tab.figure)

        # tab.canvas.draw_idle()
        tab.ax = ax
        tab.canvas.draw_idle()

    def get_params(self):
        start_ms = self.start_time.value()
        end_ms = self.end_time.value()

        if end_ms <= start_ms:
            return

        # Convert milliseconds to sample indices
        start_idx = int(start_ms / 1000 * self.fs)
        end_idx = int(end_ms / 1000 * self.fs)

        iq_segment = self.iq[start_idx:end_idx]

        return start_idx, iq_segment


    def plot_phase(self, ax, iq_segment, start_idx):
        phase = np.angle(iq_segment)

        # if self.unwrap_checkbox.isChecked():
        phase = np.unwrap(phase)

        time = (
            np.arange(len(phase)) + start_idx
        ) / config["fs"] * 1000

        ax.plot(time, np.degrees(phase), linewidth=0.8)

        ax.set_title("Phase vs Time")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Phase (degrees)")
        ax.grid(True)

    def plot_spectrogram(self, ax, iq_segment, start_idx, figure):
        # figure.clear()
        # if hasattr(ax, "_colorbar") and ax._colorbar:
        #     ax._colorbar.remove()
        # Adapt window size for shorter selections
        nperseg = min(4096, len(iq_segment))

        if nperseg < 2:
            return

        noverlap = int(nperseg * 0.9)

        frequencies, times, power = spectrogram(
            iq_segment,
            fs=self.fs,
            nperseg=nperseg,
            noverlap=noverlap,
            return_onesided=False,
            mode="psd",
        )

        # Centre zero frequency
        frequencies = np.fft.fftshift(frequencies)
        power = np.fft.fftshift(power, axes=0)

        # Convert time to absolute milliseconds
        times_ms = (times + start_idx / self.fs) * 1000

        # Convert power to dB
        power_db = 10 * np.log10(power + 1e-12)

        mesh = ax.pcolormesh(
            times_ms,
            frequencies / 1000,
            power_db,
            shading="auto",
        )

        ax.set_title("IQ Spectrogram")
        ax.set_xlabel("Time (ms)")
        ax.set_ylabel("Frequency (kHz)")

        
        ax._colorbar = ax.figure.colorbar(
            mesh,
            ax=ax,
            label="Power (dB)",
        )

        # ax.set_ylim(2, 5)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = RadarViewer()
    window.show()

    sys.exit(app.exec())
