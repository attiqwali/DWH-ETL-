import pandas as pd
from sqlalchemy import create_engine

engine = create_engine('postgresql://postgres:atra123@localhost:5432/hm_dwh')
def run_etl():
    print("Starting ETL Process...")

    # --- EXTRACT ---
    articles = pd.read_csv('articles.csv')
    customers = pd.read_csv('customers.csv')
    transactions = pd.read_csv('transactions.csv')
    weather = pd.read_csv('open-meteo-2019.csv')

    # --- TRANSFORM ---

    def map_swedish_region(hex_val):
        try:
            remainder = int(str(hex_val), 16) % 10
            regions = {
                1: "Stockholm", 2: "Södermanland / Östergötland", 3: "Jönköping",
                4: "Skåne", 5: "Kronoberg / Kalmar", 6: "Värmland / Dalarna",
                7: "Gävleborg / Västernorrland", 8: "Västerbotten / Norrbotten",
                9: "Blekinge", 0: "Gotland"
            }
            return regions.get(remainder, "Unknown")
        except:
            return "Unknown"

    customers['region_name'] = customers['postal_code'].apply(map_swedish_region)

    bins = [0, 19, 29, 39, 49, 59, 100]
    labels = ['<20', '20-29', '30-39', '40-49', '50-59', '60+']
    customers['age_range'] = pd.cut(customers['age'], bins=bins, labels=labels)

    transactions['t_dat'] = pd.to_datetime(transactions['t_dat'])
    date_dim = pd.DataFrame({'t_dat': transactions['t_dat'].unique()})
    date_dim['day'] = date_dim['t_dat'].dt.day
    date_dim['weekday'] = date_dim['t_dat'].dt.day_name()
    date_dim['month'] = date_dim['t_dat'].dt.month
    date_dim['year'] = date_dim['t_dat'].dt.year
    date_dim['season'] = date_dim['month'].map({
        12:'Winter', 1:'Winter', 2:'Winter',
        3:'Spring', 4:'Spring', 5:'Spring',
        6:'Summer', 7:'Summer', 8:'Summer',
        9:'Fall', 10:'Fall', 11:'Fall'
    })

    # --- LOAD ---
    print("Loading tables to PostgreSQL...")
    date_dim.to_sql('dim_date', engine, if_exists='replace', index=False)
    articles.to_sql('dim_article', engine, if_exists='replace', index=False)
    customers.to_sql('dim_customer', engine, if_exists='replace', index=False)
    weather.to_sql('dim_weather', engine, if_exists='replace', index=False)
    transactions.to_sql('fact_sales', engine, if_exists='replace', index=False)

    print("ETL successfully completed!")

if __name__ == "__main__":
    run_etl()