The world lost 16 million barrels a day of oil output in May 2026, three times as much as in any month from 2011 to 2025. This dataset shows how much oil the world produces, uses and loses to outages, every month since 2010, with a forecast for the next year or two.

## What stands out

- **March 2026 brought the largest one-month fall in output since 2010.** Oil shipments through the Strait of Hormuz were held up, and world output fell by 12.3 million barrels a day. In May 2020, when producers cut because of the pandemic, it fell by 11.3 million.
- **The Gulf countries lost most.** From February to May 2026, crude oil output in Saudi Arabia went from 10.5 to 6.5 million barrels a day, in Iraq from 4.4 to 1.3 and in Kuwait from 2.6 to 0.6.
- **Most of it has come back, not all.** Output was 104.5 million barrels a day in November 2026, against 108.9 million in February. Outages were still 8 million, and up from 7 million in October.
- **OPEC has almost no cushion left.** The oil its members could add quickly has been close to zero since March 2026. A year earlier it was 3.7 million barrels a day.
- **The EIA expects more oil than the world uses in 2027**, by about 4 million barrels a day.

## Data

- `data/world.csv`: one row per month from 2010, forecast months included. `kind` says whether a month is past or forecast.
- `data/by-country.csv`: output of 21 countries, past months only.

"Oil" here means all liquid fuels: crude oil, natural gas liquids, biofuels and what refineries gain in volume.

## Caveats

- **These are estimates.** Few countries report oil demand every month, and the US Energy Information Administration (EIA) revises past months, sometimes by as much as 3 million barrels a day.
- **The series joins four editions of the outlook**: 2010 to 2013, 2014 to 2017, 2018 to 2021 and from 2022. Later revisions of the older years are not in it, so don't compare years across a join too closely. About 2 million barrels a day of the rise from 2013 to 2014 comes from the change of edition, and a bit under 1 million from 2021 to 2022.
- **Outages are unplanned losses**, such as war, sanctions, strikes and storms. They are measured against what a country could have pumped. Cuts that producers agree on are not counted. For OPEC countries the EIA counts lost crude oil, for others all oil liquids.
- **OPEC changes.** The `outages_opec` and `spare_capacity_opec` columns follow the EIA's list of members at the time of each edition. The newest list leaves out the United Arab Emirates.
- **For eight OPEC countries the figure is crude oil only**; for the other 13 it covers all oil liquids. See the `what` column. The United Arab Emirates and Qatar start in 2022.

## Source and licence

US Energy Information Administration, [Short-Term Energy Outlook](https://www.eia.gov/outlooks/steo/), table 3, December 2026 edition and three from its [archive](https://www.eia.gov/outlooks/steo/outlook.php), retrieved 26 December 2026. [Public domain](https://www.eia.gov/about/copyrights_reuse.php). We joined the editions and worked out the surplus and the total for outages.

See also [energy price forecasts](https://datahub.io/core/energy-price-forecasts), [oil prices](https://datahub.io/core/oil-prices), [oil production and demand by country](https://datahub.io/core/oil-production-and-demand-by-country) (as countries report it) and [US oil production](https://datahub.io/core/us-oil-production-weekly).

## Upkeep

Updated monthly: the EIA publishes a new outlook between the 6th and the 14th of each month, and a job fetches and checks it. Figures quoted here and in the chart text are as of the December 2026 outlook.
