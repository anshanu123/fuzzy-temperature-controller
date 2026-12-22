# Methodology — Fuzzy Temperature Controller with Real Temperature Data

## 1. Problem definition

This experiment applies a Mamdani Fuzzy Inference System (FIS) to a published
historical temperature dataset. Each record contains a target setpoint and a
temperature input; the controller recommends a heater command from 0% to 100%.

```text
error_c = setpoint_c - measured_temperature_c
```

Positive error means the input temperature is below the target. Negative error
means it is above the target.

## 2. Dataset and preprocessing

The primary input is the public-domain Pune Daily Temperature Data 1951–2024
resource on OpenCity, attributed to the India Meteorological Department (IMD).

- Dataset: https://data.opencity.in/dataset/daily-temperature-70-years-data-for-major-indian-cities
- Pune resource: https://data.opencity.in/dataset/daily-temperature-70-years-data-for-major-indian-cities/resource/7a654494-2597-4405-8eb4-f0db760f1c1b
- Source metadata lists Date, Rain, Temp Max and Temp Min.
- The Pune resource description states location 18.5°N, 73.5°E through 2020
  and Pune IMD station data from 2021 onward (sourced via Ogimet).
- The resource metadata lists its license as Public Domain.

Run `python scripts/download_imd_pune_dataset.py` to retrieve and normalize
the source data. The adapter computes:

```text
daily_mean_c = (temp_max_c + temp_min_c) / 2
```

The daily mean is used as an outdoor-air temperature test input. The controller
setpoint is not supplied by the weather dataset; the script adds an assumed
24°C setpoint by default (`--setpoint-c` changes it). Original daily minimum,
maximum and rainfall values are retained in the normalized and results files.

The original ten-row `data/temperature_dataset.csv` remains a synthetic
example only.

## 3. Fuzzy sets

The input error is clipped to the universe [-10, +10] °C and fuzzified into:

| Fuzzy set | Membership function | Interpretation |
|---|---|---|
| Negative | Trapezoidal (-10, -10, -4, 0) | Above setpoint |
| Zero | Triangular (-3, 0, 3) | Near setpoint |
| Positive Small | Triangular (0, 3, 7) | Slightly below setpoint |
| Positive Large | Trapezoidal (4, 7, 10, 10) | Significantly below setpoint |

The output universe is heater power from 0% to 100%, with Off, Low, Medium and
High fuzzy sets.

## 4. Rule base

| Rule | IF condition | THEN recommendation |
|---|---|---|
| 1 | Error is Negative | Heater Off |
| 2 | Error is Zero | Heater Low |
| 3 | Error is Positive Small | Heater Medium |
| 4 | Error is Positive Large | Heater High |

These are simple educational rules. A real thermal plant may require more
rules and an additional input for the rate of change of error.

## 5. Inference and defuzzification

Mamdani inference is used. Each rule clips its consequent membership function
using the minimum operator. Rule outputs are combined using maximum
aggregation. The centroid method produces a crisp heater command:

```text
u* = sum(u × aggregated_membership(u)) / sum(aggregated_membership(u))
```

The implementation samples integer output values from 0 to 100.

## 6. Evaluation and limitations

The unit tests verify membership functions, output bounds, setpoint-error
calculation, expected cold-versus-hot response and the real-data adapter.

**Interpretation caution:** the historical values represent outdoor daily
weather, not room temperature. Daily midpoint is only a convenient temperature
input for demonstrating the FIS. The 24°C target is an assumption, not a
measurement from IMD. Therefore, generated heater power is a fuzzy
recommendation—not ground-truth heater operation.

The current program does not model room thermal inertia, heat loss, actuator
response, sensor delay or feedback. It cannot be used to claim overshoot,
settling-time or steady-state performance. Those metrics require a separate
closed-loop thermal plant simulation and a suitable baseline controller.
