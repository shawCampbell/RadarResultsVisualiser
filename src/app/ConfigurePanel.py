from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel,
    QDoubleSpinBox, QSpinBox, QCheckBox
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

        layout.addStretch()