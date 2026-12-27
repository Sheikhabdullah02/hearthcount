# Hearthcount: census data analysis in Python

Reads a town's census and turns it into facts a council could plan with.

![Unemployment by age, counted two ways](unemployment.png)

## What it found

- **People:** 9,904 residents at 3,668 addresses, 2.7 to a home. The typical age is 35.
- **Homes:** 28% of addresses have one person and 14% have five or more. The town needs both small and large homes.
- **Youth unemployment is hidden.** Among all 18 to 24 year olds it looks like 2.2%. Leave out students, who are not looking for work, and it is 7.3%.
- **Births:** 11.8 per 1,000 people a year. Counting babies aged 0 and 1 as one year would nearly double that.

![The town by age](age-pyramid.png)

## Run it

```bash
pip install -r requirements.txt
```

```bash
python hearthcount.py census.csv
```

## Test it

```bash
python -m unittest
```

The test uses made-up people, so it does not need the census file.

## Limits

- The town and its people are made up. The file is not included, so you need your own with the columns named in `hearthcount.py`.
- 176 ages were missing or unusable and are left out of the age figures.
