
import json
import sys
import numpy as np
from scipy.signal import spectrogram
from pathlib import Path
import json
import logging

from .PhaseTimePlot import PhaseTimePlot
from .SpectrogramPlot import SpectrogramPlot

from .ConfigurePanel import (
    PhaseConfigurePanel,
    SpectrogramConfigurePanel
)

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
        # self.controls = QHBoxLayout()

        # self.add_plot_type_box()

        # self.unwrap_checkbox = QCheckBox("Unwrap phase")
        # self.unwrap_checkbox.stateChanged.connect(self.update_plot)

        # self.controls.addWidget(self.unwrap_checkbox)

        # self.controls.addStretch()

        # layout.addLayout(self.controls)

        # # Time range controls
        # time_layout = QHBoxLayout()

        # time_layout.addWidget(QLabel("Start (ms):"))

        # self.start_time = QDoubleSpinBox()
        # self.start_time.setDecimals(3)
        # self.start_time.setRange(0, 0)
        # self.start_time.valueChanged.connect(self.update_plot)

        # time_layout.addWidget(self.start_time)

        # time_layout.addWidget(QLabel("End (ms):"))

        # self.end_time = QDoubleSpinBox()
        # self.end_time.setDecimals(3)
        # self.end_time.setRange(0, 0)
        # self.end_time.valueChanged.connect(self.update_plot)

        # time_layout.addWidget(self.end_time)

        # layout.addLayout(time_layout)

        # self.tabs = QTabWidget()

        # self.phase_tab = PhaseTimePlot()
        # self.spectrogram_tab = SpectrogramPlot()

        # self.tabs.addTab(self.phase_tab, "Phase")
        # self.tabs.addTab(self.spectrogram_tab, "Spectrogram")

        # layout.addWidget(self.tabs)

        # self.tabs.currentChanged.connect(self.update_plot)

        plot_layout = QHBoxLayout()

        self.configure_panels = [
            PhaseConfigurePanel(),
            SpectrogramConfigurePanel()
        ]

        self.tabs = QTabWidget()

        self.phase_tab = PhaseTimePlot()
        self.spectrogram_tab = SpectrogramPlot()

        self.tabs.addTab(self.phase_tab, "Phase")
        self.tabs.addTab(self.spectrogram_tab, "Spectrogram")

        # Configuration panel on the left
        self.panel_container = QWidget()
        self.panel_layout = QVBoxLayout(self.panel_container)
        self.panel_layout.addWidget(self.configure_panels[0])

        plot_layout.addWidget(self.panel_container)
        plot_layout.addWidget(self.tabs, stretch=1)

        layout.addLayout(plot_layout)

        self.tabs.currentChanged.connect(self.on_tab_changed)

        for panel in self.configure_panels:
            panel.start_time.valueChanged.connect(self.update_plot)
            panel.end_time.valueChanged.connect(self.update_plot)

        self.configure_panels[0].unwrap_checkbox.stateChanged.connect(
            self.update_plot
        )

        self.configure_panels[1].nperseg.valueChanged.connect(
            self.update_plot
        )

        self.configure_panels[1].overlap.valueChanged.connect(
            self.update_plot
        )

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

            #Update time controls without triggering intermediate plots
            for panel in self.configure_panels:
                panel.start_time.blockSignals(True)
                panel.end_time.blockSignals(True)

                panel.start_time.setRange(0, self.duration * 1000)
                panel.end_time.setRange(0, self.duration * 1000)

                panel.start_time.setValue(0)
                panel.end_time.setValue(self.duration * 1000)

                panel.start_time.blockSignals(False)
                panel.end_time.blockSignals(False)

            self.file_label.setText(path.split("/")[-1].split("\\")[-1])

            self.update_plot()

        except Exception as e:
            self.file_label.setText(f"Error loading file: {e}")
            print(f"Error loading file: {e}")

    def update_plot(self):
        if self.iq is None:
            return

        tab = self.tabs.currentWidget()
        tab.figure.clear()
        ax = tab.figure.add_subplot(111)

        state = self.get_state()
        if len(state["iq_segment"]) == 0:
            return

        self.log_state(state)

        tab.plot(ax, state)

        tab.ax = ax
        tab.canvas.draw_idle()

    def on_tab_changed(self, index):
        old_panel = self.panel_layout.takeAt(0)
        old_panel.widget().setParent(None)

        self.panel_layout.addWidget(self.configure_panels[index])

        self.update_plot()

    def get_state(self):
        panel = self.configure_panels[self.tabs.currentIndex()]

        start_ms = panel.start_time.value()
        end_ms = panel.end_time.value()

        if end_ms <= start_ms:
            return None

        start_idx = int(start_ms / 1000 * self.fs)
        end_idx = int(end_ms / 1000 * self.fs)

        iq_segment = self.iq[start_idx:end_idx]

        state = {
            "fs": self.fs,
            "fc": self.fc,
            "iq_segment": iq_segment,
            "start_idx": start_idx,
            "end_idx": end_idx,
        }

        if isinstance(panel, PhaseConfigurePanel):
            state["unwrap_phase"] = panel.unwrap_checkbox.isChecked()

        elif isinstance(panel, SpectrogramConfigurePanel):
            nperseg = min(panel.nperseg.value(), len(iq_segment))

            state["nperseg"] = nperseg
            state["noverlap"] = int(nperseg * panel.overlap.value() / 100)


        return state

    # def get_state(self):
    #     start_ms = self.start_time.value()
    #     end_ms = self.end_time.value()

    #     if end_ms <= start_ms:
    #         return

    #     # Convert milliseconds to sample indices
    #     start_idx = int(start_ms / 1000 * self.fs)
    #     end_idx = int(end_ms / 1000 * self.fs)

    #     iq_segment = self.iq[start_idx:end_idx]

    #     return {"fs": self.fs,
    #             "fc": self.fc,
    #             "iq_segment": iq_segment,
    #             "start_idx": start_idx,
    #             "end_idx": end_idx}

    def log_state(self, state):
        log_state = state.copy()

        # Avoid dumping the entire IQ array
        log_state["iq_segment"] = f"{len(state['iq_segment'])} samples"

        logging.info(json.dumps(log_state, indent=None))

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = RadarViewer()
    window.show()

    sys.exit(app.exec())
