# Provenance

`steo-oil.csv.gz` (sha256 752a3ae0563c0a073468aec61e7a4fe235aa66fb70a87648904f0ba789268e9b): the rows used here from table 3 (international oil) of four editions of the US Energy Information Administration's Short-Term Energy Outlook, values as published: December 2014, December 2018 and December 2022 (https://www.eia.gov/outlooks/steo/archives/dec14_base.xlsx, dec18, dec22) and December 2026 (https://www.eia.gov/outlooks/steo/xls/STEO_m.xlsx). Each covers six years. Retrieved 26 December 2026 with User-Agent `DataHub (+https://datahub.io)`. It is a snapshot; the scheduled job updates `data/` only.

Licence: https://www.eia.gov/about/copyrights_reuse.php, "U.S. government publications are in the public domain and are not subject to copyright protection."

Changes made: the four editions joined, the newest that covers a month winning (2010 to 2013 from the first, 2014 to 2017 from the second, 2018 to 2021 from the third, 2022 on from the fourth); surplus and total outages worked out; rounded to 0.01 million barrels a day (stocks to 1 million barrels).
