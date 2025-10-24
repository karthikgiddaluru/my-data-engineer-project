Scrape and Clean Table Data with Pandas
import pandas as pd

# Target URL
url = "https://www.worldometers.info/world-population/population-by-country/"

# Read all tables from the page
tables = pd.read_html(url)

# Select the first table (usually the main one)
df = tables[0]

Inspect and clean the DataFrame

# Preview the data
print(df.head())

# Rename columns for clarity
df.columns = ['Country', 'Population', 'Yearly Change', 'Net Change', 'Density', 'Land Area', 'Migrants', 'Fertility Rate', 'Median Age', 'Urban Pop %', 'World Share']

# Clean numeric columns
df['Population'] = df['Population'].str.replace(',', '').astype(int)
df['Yearly Change'] = df['Yearly Change'].str.rstrip('%').astype(float)

Filter or sort the data
# Top 10 most populous countries
top10 = df.sort_values(by='Population', ascending=False).head(10)
print(top10[['Country', 'Population']])


Save to CSV or SQLite

# Save to CSV
df.to_csv("population_by_country.csv", index=False)

# Or save to SQLite
from sqlalchemy import create_engine
engine = create_engine("sqlite:///world_population.db")
df.to_sql("population", con=engine, if_exists="replace", index=False)
