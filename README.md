# Wave Check

**Which country's students can an English test company count on next?**

**Short answer:** grow in Turkey first, and do not build on a boom. All five of 2025's fastest-growing countries shrank in 2026. Turkey grew again, to 5,766 UK study visa applications.

**[Ride the waves](https://harshpaswanpro.github.io/wave-check/)** · [Memo](memo.md) · [Every number](https://harshpaswanpro.github.io/wave-check/evidence.html) · [Excel model](outputs/market_model.xlsx)

![A surfboard rides Pakistan's wave until it breaks in 2026, then Turkey's](assets/tour.webp)

Pick a board and ride. The height of the wave is the number of students who applied for a UK study visa each year.

## Results

![Four big waves broke in 2026. Turkey and Vietnam kept rising](assets/findings.png)

| Country | UK applications, 2025 | 2026 | Change | Steady in 2025? | Visas in 2025? | Canada permits, change |
| --- | --- | --- | --- | --- | --- | --- |
| India | 101,542 | 75,606 | **−26%** | Fail | Pass | −27% |
| Pakistan | 40,282 | 16,720 | **−58%** | Pass | Fail | +14% |
| Nepal | 21,943 | 17,210 | **−22%** | Pass | Fail | −33% |
| Nigeria | 32,391 | 28,295 | **−13%** | Fail | Fail | +1% |
| Turkey | 5,548 | 5,766 | **+4%** | Pass | Pass | +20% |
| Vietnam | 2,509 | 2,599 | **+4%** | Pass | Pass | +12% |

Years end in September. "Steady" means no yearly fall of more than 5% in the last two years. "Visas" means grants were at least 95% of applications.

**Do the two checks work?** I tested them on 77 past cases, using only what was known at the time.

- After a pass, 5 of 33 fell more than 10% the next year.
- After a fail, 19 of 44 did.
- I tried 18 versions of the settings. A pass was safer than a fail in every one.
- They miss some. India and Nigeria passed in 2023 and fell hard in 2024.

## How it works

1. Read the Home Office visa tables and Canada's study permit table.
2. Add up quarters and months into years that end in September.
3. Keep countries with 2,000 or more applications that need an English test.
4. Run the two checks as of 2023, 2024 and 2025, then look at the year that followed.
5. Turn the past results into a low and a high case for each country.

## Run it

```
pip install -e ".[dev]"
wavecheck list                        # countries that pass both checks now
wavecheck market Pakistan --year 2025 # what you could have known then
wavecheck report                      # rebuild results, chart, Excel model and pages
pytest
```

To use newer data, download the two workbooks below and run `wavecheck prepare uk.xlsx canada.xlsx`.

To run it in Docker: `docker build -t wave-check .` then `docker run wave-check list`. I have not tested the Docker image on my own computer.

## What is inside

| Path | What it is |
| --- | --- |
| `src/wavecheck/` | Reading the data, the two checks, the Excel model, the pages |
| `data/` | Two small tables: UK applications and grants, Canada permits |
| `outputs/` | Results as CSV and JSON, and the Excel model with live formulas |
| `docs/` | The game and the evidence page |
| `memo.md` | The recommendation, the risks and the next test |
| `config.yml` | Every setting |
| `tests/` | Tests, run on every push |

## Limits

- A visa application is not a test sale. Students choose between several tests, and some show their English in other ways.
- I set the two checks after looking at this data. Treat them as a warning light, not a forecast.
- 2026 figures are provisional, and some decisions may still be waiting.
- Canada's figures include extensions by students already there.

## Credits

Data: [Home Office immigration statistics](https://www.gov.uk/government/statistical-data-sets/immigration-system-statistics-data-tables), year ending September 2026, Open Government Licence v3.0. [IRCC study permits](https://open.canada.ca/data/en/dataset/90115b00-f9b8-49e8-afa3-b4cff8facaee), Open Government Licence, Canada. Not linked to either government or to any test company. Code: MIT. The 3D scene is written by hand in WebGL2, with no libraries. Built by Harsh Paswan with AI assistance.
