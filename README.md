## Adding New Plot

### Results 

A class in *src\radar_results* must have a function called *get_results* with the following signature:

```python
def get_results(self, state: dict) -> <info to plot>
```

state is a dict having any information needed, including these common items that let a user control which interval of the data to use:

```python
iq_segment = state["iq_segment"]
fs = state["fs"]
start_idx = state["start_idx"]
end_ind = state["end_idx"]
```

Here is an example

**`src\radar_results\PhaseTimeResults.py`**
```python
class PhaseTimeResults:

    def get_results(self, state):
        
        phase = np.angle(state["iq_segment"])
        
        if state["unwrap_phase"]:
            phase = np.unwrap(phase)

        time = (
            np.arange(len(phase)) + state["start_idx"]
        ) / state["fs"] * 1000

        return time, np.degrees(phase)
```

### Plot

A class in *src\app* must be a child of the *PlotTab.py* class.

The class has instance variable *results* of the type described previously. It also has an instance variable of type *operator* whose type will be discussed later. See the following example:

**`src\app\PhaseTimePlot.py`**
```python
self.results = PhaseTimeResults()
self.operator = PhaseTimeOperator()
```

It must have a function *plot* with the following signature:

```python
def plot(self, ax: ..., state: dict, operation=None: dict):
```

The function will get results from the Results class as shown in the following example:

**`src\app\PhaseTimePlot.py`**
```python
time, phase_degrees = self.results.get_results(state)
```
The results are passed through the operator as shown in the following example:

**`src\app\PhaseTimePlot.py`**
```python
if operation:
    results = self.operator.apply_operator(
        operator=operation["operator"],
        args={
            "time": time,
            "phase_degrees": phase_degrees,
            **operation.get("args", {})
        }
    )
```

if operation is *None*, the result is set to a default illustrated by the following example

**`src\app\PhaseTimePlot.py`**
```python
else:
    results = {
        "time": time,
        "phase_degrees": phase_degrees,
        "points": [],
        "point_labels": [],
        "intervals": [],
        "interval_labels": []
    }
```
The results dict contains information related to the operation that acted on it, this will be discussed in more detail.

The rest of the function plots the data using information from the results.

The plots are initialised in *src\app\app.py* as shown in the following example:

**`src\app\app.py`**
```python
self.phase_tab = PhaseTimePlot()
self.spectrogram_tab = SpectrogramPlot()
```

### Configuration

A class must be added to *src\app\ConfigurePanel.py* that starts as illustrated by the example:

**`src\app\ConfigurePanel.py`**
```python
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
```

These fields, *start_time* and *end_time*, are what let the user specify how much data to work with. 

More custom fields can be added as shown in the example:

**`src\app\ConfigurePanel.py`**
```python
self.unwrap_checkbox = QCheckBox("Unwrap phase")
self.unwrap_checkbox.setChecked(True)
layout.addWidget(self.unwrap_checkbox)
```
the configuration panels are added to the following list in *src\app\app.py* 

**`src\app\app.py`**
```python
self.configure_panels = [
    PhaseConfigurePanel(),
    SpectrogramConfigurePanel()
]
```

The get_state function in *src\app\app.py* must then, unfortunately also be updated to ensure that the variables get written to the state dictionary, as illustrated in the following example:

**`src\app\app.py`**
```python
if isinstance(panel, PhaseConfigurePanel):
    state["unwrap_phase"] = panel.unwrap_checkbox.isChecked()

elif isinstance(panel, SpectrogramConfigurePanel):
    nperseg = min(panel.nperseg.value(), len(iq_segment))

    state["nperseg"] = nperseg
    state["noverlap"] = int(nperseg * panel.overlap.value() / 100)
```
### Operators

A class must exist in *src\detection* the contains a method *apply_operator*. See the following example:

**`src\detection\PhaseTimeOperator.py`**
```python
class PhaseTimeOperator:

    def apply_operator(self, operator: str, args: dict):
        method = getattr(self, operator)
        return method(**args)  
```

The *apply_operator* method uses a string and args to correctly call another function that works on the radar data. It can modify and/or return useful information deduced or inferred from the data. The way this is done is by following the structure of a dictionary that gets returned. This is illustrated in the following examples:

Extrema Detection:
**`src\detection\PhaseTimeOperator.py`**
```python
def detect_extrema(self, **kwargs):

    time = np.asarray(kwargs["time"])
    phase = np.asarray(kwargs["phase_degrees"])

    # Limit processing to 5,000 samples
    step = max(1, len(time) // 5000)
    t = time[::step]
    p = phase[::step]

    # Detect local maxima and minima
    peaks = np.where((p[1:-1] > p[:-2]) & (p[1:-1] > p[2:]))[0] + 1
    troughs = np.where((p[1:-1] < p[:-2]) & (p[1:-1] < p[2:]))[0] + 1

    indices = np.sort(np.concatenate([peaks, troughs]))

    return {
        "time": time,
        "phase_degrees": phase,
        "points": t[indices],
        "point_labels": [
            "Peak" if i in peaks else "Trough"
            for i in indices
        ],
        "intervals": [],
        "interval_labels": []
    }
```

Low Pass Filter:
**`src\detection\PhaseTimeOperator.py`**
```python
def low_pass_filter(self, **kwargs):

    time = np.asarray(kwargs["time"])
    phase = np.asarray(kwargs["phase_degrees"])

    fs = kwargs["fs"]  # 50 kHz
    cutoff = kwargs.get("cutoff", 100)  # Hz

    sos = butter(
        N=4,
        Wn=cutoff,
        btype="lowpass",
        fs=fs,
        output="sos"
    )

    filtered = sosfiltfilt(sos, phase)

    return {
        "time": time,
        "phase_degrees": filtered,
        "points": [],
        "point_labels": [],
        "intervals": [],
        "interval_labels": []
    }
```

Continuing with the low pass filter example, a button and cutoff frequency fields are added to an operations section in the configuration panel discussed earlier. See the following example:

**`src\app\ConfigurePanel.py`**
```python
lpf_layout = QHBoxLayout()

self.lpf = QPushButton("LPF")
self.cutoff_input = QDoubleSpinBox()
self.cutoff_input.setRange(1, 10000)
self.cutoff_input.setValue(100)
self.cutoff_input.setSuffix(" Hz")

lpf_layout.addWidget(self.lpf)
lpf_layout.addWidget(self.cutoff_input)

filters_layout.addLayout(lpf_layout)
```

The button is then connected in *src\app\app.py* with the correct function name and arguements as shown in the following example:

**`src\app\app.py`**
```python
self.configure_panels[0].lpf.clicked.connect(
    lambda: self.update_plot({
        "operator": "low_pass_filter",
        "args": {"fs":self.fs,"cutoff": self.configure_panels[0].cutoff_input.value()}
    })
)
```

The plot method discussed in the beginning uses information return by operator method to potentially show labels information. The followin example shows how the plotting is generalised:

**`src\app\PhaseTimePlot.py`**
```python
ax.plot(results["time"], results["phase_degrees"], linewidth=0.8)

for point, label in zip(results["points"], results["point_labels"]):
    idx = np.argmin(np.abs(time - point))
    ax.scatter(point, phase_degrees[idx], label=label, color="red", zorder=3)

for (start, end), label in zip(results["intervals"], results["interval_labels"]):
    ax.axvspan(start, end, alpha=0.2, label=label)

ax.set_title("Phase vs Time")
ax.set_xlabel("Time (ms)")
ax.set_ylabel("Phase (degrees)")
ax.grid(True)

if operation:
    ax.legend()
```
