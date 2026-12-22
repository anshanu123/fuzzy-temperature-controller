# Fuzzy Temperature Controller

A reproducible **Mamdani Fuzzy Inference System (FIS)** that converts the
difference between a target temperature and a measured/test temperature into
a heater-power recommendation (0–100%).

This project was prepared for the **Soft Computing, Unit II** activity:
implement a soft-computing algorithm using a dataset and present the results.

## Real dataset used

The primary dataset is the public-domain **Pune Daily Temperature Data
1951–2024**, published by OpenCity and attributed to the India Meteorological
Department (IMD).

- [Dataset collection and source information](https://data.opencity.in/dataset/daily-temperature-70-years-data-for-major-indian-cities)
- [Pune CSV resource and data dictionary](https://data.opencity.in/dataset/daily-temperature-70-years-data-for-major-indian-cities/resource/7a654494-2597-4405-8eb4-f0db760f1c1b)
- The source contains daily date, rainfall, maximum temperature and minimum
  temperature. Its metadata describes Pune data at 18.5°N, 73.5°E through 2020
  and Pune IMD station data from 2021 onward (sourced via Ogimet).
- The resource metadata states **Public Domain**.

The project derives a daily midpoint:

`daily_mean_c = (temp_max_c + temp_min_c) / 2`

This daily mean is passed to the fuzzy system as an **outdoor-air temperature
test input**. It is not an indoor room sensor reading. The meteorological data
does not contain a heater setpoint, so the downloader adds an assumed 24°C
setpoint by default. You can change it.

The previous `data/temperature_dataset.csv` is retained as a small synthetic
example for quick checks; it is no longer the default input.

## Project structure

```text
fuzzy-temperature-controller/
├── data/
│   ├── README.md
│   └── temperature_dataset.csv              # original synthetic example
├── docs/
│   └── methodology.md
├── scripts/
│   └── download_imd_pune_dataset.py          # fetch + normalize real data
├── results/
├── src/fuzzy_temperature/
│   ├── controller.py
│   ├── membership.py
│   └── dataset.py
├── tests/
│   ├── test_controller.py
│   └── test_imd_dataset.py
├── visualizations/
├── main.py
└── requirements.txt
```

## Run on Windows / Linux / macOS

Python 3.9+ is required. The dataset download uses only the Python standard
library.

1. Clone the repository and open a terminal in its root directory.
2. Download and normalize the Pune IMD file:

```bash
python scripts/download_imd_pune_dataset.py
```

To choose another assumed setpoint:

```bash
python scripts/download_imd_pune_dataset.py --setpoint-c 22
```

3. Run the fuzzy controller:

```bash
python main.py
```

The output is written to `results/fuzzy_controller_results.csv`. Each result
row retains the timestamp, source daily minimum/maximum and rainfall where
available, as well as the error and fuzzy heater recommendation.

### Optional visualization

```bash
python -m pip install -r requirements.txt
python main.py --plot
```

The plot is saved to `visualizations/controller_output.png`.

### Run the original synthetic example

```bash
python main.py --input data/temperature_dataset.csv
```

### Run tests

```bash
python -m unittest discover -s tests -v
```

## Controller design

The crisp input is:

`error = setpoint - measured_temperature`

A positive error means the input temperature is below the target; a negative
error means it is above the target. The input universe is clipped to -10°C
through +10°C.

Input fuzzy sets: Negative, Zero, Positive Small and Positive Large.
Output fuzzy sets: Off, Low, Medium and High (0–100% heater command).

The inference process uses Mamdani minimum implication, maximum aggregation
and centroid defuzzification. See [docs/methodology.md](docs/methodology.md)
for the rule table and detailed method.

## Important limitations and interpretation

- Pune daily outdoor air temperatures are being used as a real-world
  temperature dataset for an educational fuzzy-inference experiment.
- A daily mean derived from Tmax/Tmin is not a live sensor reading and does
  not represent indoor temperature.
- The controller output is a **recommendation**, not a recorded heater action.
- The program does not simulate thermal inertia, room heat loss, actuator
  dynamics, sensor lag, overshoot or settling time. Closed-loop performance
  requires a separate thermal-plant model and time-step simulation.
- This is software for academic demonstration only. Do not connect it to a
  physical heater without independent safety controls and engineering review.

## Academic details

- Course: Soft Computing
- Course code: RN226MD303
- Class: SY M.Tech, Semester III
- Academic year: 2026–27
- Student: Anshanu Birajdar
- Roll No.: 07
- Institute: D. Y. Patil College of Engineering, Akurdi

## Suggested demonstration

1. Explain the source, location and daily Tmax/Tmin fields.
2. Download the dataset and inspect the normalized CSV.
3. Explain why daily mean is used as the temperature input and why 24°C is an
   assumed setpoint.
4. Demonstrate fuzzification, Mamdani rules and centroid defuzzification.
5. Run `python main.py`, inspect the result CSV and interpret heater commands.
6. Run unit tests and discuss why this is open-loop inference rather than a
   closed-loop room-heating simulation.
