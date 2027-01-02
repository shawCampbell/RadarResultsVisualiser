from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QDoubleSpinBox, QSpinBox, QCheckBox, QPushButton,
    QGroupBox, QFormLayout, QFrame, QComboBox
)
from PyQt6.QtCore import Qt


PANEL_STYLE = """
QWidget {
    font-size: 10pt;
}

QGroupBox {
    font-weight: 600;
    border: 1px solid palette(mid);
    border-radius: 6px;
    margin-top: 12px;
    padding: 12px 8px 8px 8px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}

QPushButton {
    min-height: 30px;
    padding: 3px 10px;
    border: 1px solid palette(mid);
    border-radius: 4px;
}

QPushButton:hover {
    background-color: palette(alternate-base);
}

QDoubleSpinBox, QSpinBox {
    min-height: 26px;
    padding: 2px 5px;
}

QCheckBox {
    spacing: 8px;
    padding: 5px 2px;
}
"""


def configure_panel(panel):
    panel.setStyleSheet(PANEL_STYLE)


def make_time_group(panel):
    group = QGroupBox("Time Range")
    form = QFormLayout(group)
    form.setSpacing(8)
    form.setContentsMargins(10, 14, 10, 10)

    panel.start_time = QDoubleSpinBox()
    panel.start_time.setRange(0, 1e9)
    panel.start_time.setDecimals(3)

    panel.end_time = QDoubleSpinBox()
    panel.end_time.setRange(0, 1e9)
    panel.end_time.setDecimals(3)

    form.addRow("Start (ms)", panel.start_time)
    form.addRow("End (ms)", panel.end_time)

    return group


class PhaseConfigurePanel(QWidget):
    def __init__(self):
        super().__init__()
        configure_panel(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        layout.addWidget(make_time_group(self))

        self.unwrap_checkbox = QCheckBox("Unwrap phase")
        self.unwrap_checkbox.setChecked(True)
        layout.addWidget(self.unwrap_checkbox)

        filters = QGroupBox("Operations")
        filters_layout = QVBoxLayout(filters)
        filters_layout.setSpacing(8)
        filters_layout.setContentsMargins(10, 16, 10, 10)

        self.detect_extrema = QPushButton("Detect Extrema")
        filters_layout.addWidget(self.detect_extrema)

        lpf_group = QGroupBox("Low-pass filter")
        lpf_layout = QHBoxLayout(lpf_group)

        self.lpf = QPushButton("LPF")
        self.cutoff_input = QDoubleSpinBox()
        self.cutoff_input.setRange(1, 10000)
        self.cutoff_input.setValue(100)
        self.cutoff_input.setSuffix(" Hz")

        lpf_layout.addWidget(self.lpf)
        lpf_layout.addWidget(self.cutoff_input)

        filters_layout.addWidget(lpf_group)

        bpf_group = QGroupBox("Band-pass filter")
        bpf_layout = QVBoxLayout(bpf_group)

        self.bpf = QPushButton("Band-pass")
        bpf_layout.addWidget(self.bpf)

        band_inputs = QFormLayout()
        self.low, self.high = QDoubleSpinBox(), QDoubleSpinBox()

        for box, value in [(self.low, 500), (self.high, 10000)]:
            box.setRange(1, 24000)
            box.setValue(value)
            box.setSuffix(" Hz")

        band_inputs.addRow("Low cutoff", self.low)
        band_inputs.addRow("High cutoff", self.high)
        bpf_layout.addLayout(band_inputs)

        filters_layout.addWidget(bpf_group)

        self.inst = QPushButton("Inst. frequency")
        filters_layout.addWidget(self.inst)

        layout.addWidget(filters)
        layout.addStretch()


class SpectrogramConfigurePanel(QWidget):
    def __init__(self):
        super().__init__()
        configure_panel(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        layout.addWidget(make_time_group(self))

        settings = QGroupBox("Spectrogram Settings")
        settings_layout = QFormLayout(settings)
        settings_layout.setSpacing(8)
        settings_layout.setContentsMargins(10, 14, 10, 10)

        self.nperseg = QSpinBox()
        self.nperseg.setRange(2, 4096)
        self.nperseg.setValue(4096)

        self.overlap = QSpinBox()
        self.overlap.setRange(0, 99)
        self.overlap.setValue(90)

        settings_layout.addRow("Nperseg", self.nperseg)
        settings_layout.addRow("Overlap (%)", self.overlap)

        layout.addWidget(settings)

        self.speed = QCheckBox("Show speed (m/s)")
        layout.addWidget(self.speed)

        filters = QGroupBox("Operations")
        filters_layout = QVBoxLayout(filters)
        filters_layout.setContentsMargins(10, 16, 10, 10)

        self.trace = QPushButton("Peak trace")
        filters_layout.addWidget(self.trace)

        layout.addWidget(filters)
        layout.addStretch()


class PowerConfigurePanel(QWidget):
    def __init__(self):
        super().__init__()
        configure_panel(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        layout.addWidget(make_time_group(self))

        settings = QGroupBox("Detection")
        settings_layout = QVBoxLayout(settings)
        settings_layout.setContentsMargins(10, 14, 10, 10)
        settings_layout.setSpacing(8)

        self.threshold = QDoubleSpinBox()
        self.threshold.setRange(1, 60)
        self.threshold.setValue(6)
        self.threshold.setSuffix(" dB")

        settings_layout.addWidget(QLabel("Threshold"))
        settings_layout.addWidget(self.threshold)

        self.detect = QPushButton("Detect event")
        settings_layout.addWidget(self.detect)

        layout.addWidget(settings)
        layout.addStretch()

class SpeedConfigurePanel(QWidget):
    def __init__(self):
        super().__init__()
        configure_panel(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        layout.addWidget(make_time_group(self))

        settings = QGroupBox("Speed vs Time Settings")
        settings_layout = QFormLayout(settings)
        settings_layout.setSpacing(8)
        settings_layout.setContentsMargins(10, 14, 10, 10)

        self.speed_nperseg = QSpinBox()
        self.speed_nperseg.setRange(2, 4096)
        self.speed_nperseg.setValue(4096)

        self.speed_overlap = QSpinBox()
        self.speed_overlap.setRange(0, 99)
        self.speed_overlap.setValue(90)
        layout.addWidget(settings)

        settings_layout.addRow("Nperseg", self.speed_nperseg)
        settings_layout.addRow("Overlap (%)", self.speed_overlap)

        operations = QGroupBox("Operations")
        operations_layout = QVBoxLayout(operations)
        operations_layout.setContentsMargins(10, 16, 10, 10)

        self.fit = QPushButton("Fit curve")
        operations_layout.addWidget(self.fit)

        layout.addWidget(operations)
        layout.addStretch()


class FFTConfigurePanel(QWidget):
    def __init__(self):
        super().__init__()
        configure_panel(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        layout.addWidget(make_time_group(self))

        settings = QGroupBox("FFT Settings")
        settings_layout = QFormLayout(settings)
        settings_layout.setSpacing(8)
        settings_layout.setContentsMargins(10, 14, 10, 10)

        self.fft_time = QDoubleSpinBox()
        self.fft_time.setRange(0, 1e9)
        self.fft_time.setSuffix(" ms")

        self.fft_size = QComboBox()
        self.fft_size.addItems(["512", "1024", "2048", "4096"])
        self.fft_size.setCurrentText("2048")

        settings_layout.addRow("Time", self.fft_time)
        settings_layout.addRow("FFT size", self.fft_size)

        layout.addWidget(settings)
        layout.addStretch()