# Temperature datasets

## Pune daily temperature (IMD source)

The project can download and normalize the public-domain **Pune Daily Temperature
Data 1951–2024** resource published on OpenCity and attributed to the India
Meteorological Department (IMD).

- Dataset page: https://data.opencity.in/dataset/daily-temperature-70-years-data-for-major-indian-cities
- Pune resource: https://data.opencity.in/dataset/daily-temperature-70-years-data-for-major-indian-cities/resource/7a654494-2597-4405-8eb4-f0db760f1c1b
- Publisher/source: OpenCity resource; source organization is IMD.
- License: Public Domain (as stated in the resource metadata).
- Coverage/location note: the resource describes Pune data at 18.5°N, 73.5°E through 2020 and Pune IMD station data from 2021 onward (sourced via Ogimet). Refer to the source page for provenance details.

### Download and prepare it

From the repository root:

```bash
python scripts/download_imd_pune_dataset.py
```

This creates `data/pune_daily_temperature_imd.csv`. The source provides
`Date`, `Rain`, `Temp Max` and `Temp Min`; the script preserves min/max
and rainfall and computes:

```text
measured_temperature_c = (temp_max_c + temp_min_c) / 2
```

This daily midpoint is used as an **outdoor-air temperature test input**, not
as an indoor room sensor reading. The `setpoint_c` column is an assumed
controller target (24°C by default), because the meteorological dataset does
not contain a heater setpoint. Change it with `--setpoint-c`.

The original small illustrative file remains available as
`temperature_dataset.csv`; it is synthetic and is retained for quick tests.
