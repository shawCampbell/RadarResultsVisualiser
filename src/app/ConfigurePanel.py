from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QDoubleSpinBox, QSpinBox, QCheckBox, QPushButton,
    QGroupBox,QHBoxLayout
)


class PhaseConfigurePanel(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Start (ms)"))
        self.start_time = QDoubleSpinBox()
        self.start_time.setRange(0, 1e9)
        self.start_time.setDecimals(3)
        layout.addWidget(self.start_time)

        layout.addWidget(QLabel("End (ms)"))
        self.end_time = QDoubleSpinBox()
        self.end_time.setRange(0, 1e9)
        self.end_time.setDecimals(3)
        layout.addWidget(self.end_time)

        self.unwrap_checkbox = QCheckBox("Unwrap phase")
        self.unwrap_checkbox.setChecked(True)
        layout.addWidget(self.unwrap_checkbox)

        # Operations
        filters = QGroupBox("Operations")
        filters_layout = QVBoxLayout(filters)

        self.detect_extrema = QPushButton("Detect Extrema")
        filters_layout.addWidget(self.detect_extrema)

        lpf_layout = QHBoxLayout()

        self.lpf = QPushButton("LPF")
        self.cutoff_input = QDoubleSpinBox()
        self.cutoff_input.setRange(1, 10000)
        self.cutoff_input.setValue(100)
        self.cutoff_input.setSuffix(" Hz")

        lpf_layout.addWidget(self.lpf)
        lpf_layout.addWidget(self.cutoff_input)

        filters_layout.addLayout(lpf_layout)

        layout.addWidget(filters)

        layout.addStretch()


class SpectrogramConfigurePanel(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Start (ms)"))
        self.start_time = QDoubleSpinBox()
        self.start_time.setRange(0, 1e9)
        self.start_time.setDecimals(3)
        layout.addWidget(self.start_time)

        layout.addWidget(QLabel("End (ms)"))
        self.end_time = QDoubleSpinBox()
        self.end_time.setRange(0, 1e9)
        self.end_time.setDecimals(3)
        layout.addWidget(self.end_time)

        layout.addWidget(QLabel("Nperseg"))
        self.nperseg = QSpinBox()
        self.nperseg.setRange(2, 4096)
        self.nperseg.setValue(4096)
        layout.addWidget(self.nperseg)

        layout.addWidget(QLabel("Overlap (%)"))
        self.overlap = QSpinBox()
        self.overlap.setRange(0, 99)
        self.overlap.setValue(90)
        layout.addWidget(self.overlap)

        # Match filters
        filters = QGroupBox("Match filters")
        filters_layout = QVBoxLayout(filters)

        self.match_filter_button = QPushButton("Run spectrogram match filter")
        filters_layout.addWidget(self.match_filter_button)

        layout.addWidget(filters)

        layout.addStretch()