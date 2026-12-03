# GDP deflator download (2026-11-29)

| File | Source URL | What |
|---|---|---|
| wb_IND_NY.GDP.DEFL.ZS.json | https://api.worldbank.org/v2/country/IND/indicator/NY.GDP.DEFL.ZS?format=json&date=2009:2025&per_page=100 | GDP deflator, India |
| wb_IND_NY.GDP.MKTP.CN.json | same, indicator NY.GDP.MKTP.CN | GDP, current LCU (used only to validate the deflator) |
| wb_IND_NY.GDP.MKTP.KN.json | same, indicator NY.GDP.MKTP.KN | GDP, constant LCU (validation) |
| wb_IND_country_metadata.json | https://api.worldbank.org/v2/sources/2/country/IND/metadata?format=json | WDI country notes |

- Publisher: World Bank, World Development Indicators (source 2), last updated 2026-11-11. Underlying data: MoSPI national accounts.
- **Fiscal-year basis:** WDI note for India: "fiscal year-based (fiscal year-end: March 31)". WDI year t = Indian FY t to t+1 (e.g. 2020 = FY2020-21).
- Check of that mapping: WDI 2020 real GDP growth = -5.8%, the FY2020-21 (COVID) contraction published by MoSPI.
- Base: national accounts base year 2022/23 (deflator 2022 = 100). Deflator = 100 x current / constant GDP, exact in every year 2009-2025.
- Use in the notebook: constant FY2024-25 rupees = nominal x D(2024) / D(t). Ratios (operating ratio, margins) are not affected.
- Do not edit these files; re-download to refresh.
