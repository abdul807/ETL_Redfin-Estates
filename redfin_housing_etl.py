import sqlite3

import pandas as pd
import requests
import numpy as np
from bs4 import BeautifulSoup

url ='https://www.redfin.com/city/29470/IL/Chicago'
urls = ['https://www.redfin.com/city/3445/CA/Chino','https://www.redfin.com/city/11203/CA/Los-Angeles', 'https://www.redfin.com/city/29470/IL/Chicago']
table_attributes = ['image_url','price','number of beds', 'number of baths', 'area square', 'address']
csv_path = './apartments.csv'
final_path = './final_data.csv'
db_name = 'apartments.db'
table_name ='Units'
final_table = "final_units"

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException, NoSuchElementException




def extract(url, table_attributes):
    options = Options()
    options.headless = True
    
    # options.add_argument("--headless")  # <-- This is essential

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 10)
    driver.get(url)



    soup = BeautifulSoup(driver.page_source, 'html.parser')
    df = pd.DataFrame(columns=table_attributes)
    cards = soup.find_all("div", attrs={"data-rf-test-name": "mapHomeCard"})
    for card in cards:
        data_dict = {
            'image_url': card.find('a')['href'],
            'price': card.find('span',class_="bp-Homecard__Price--value").contents[0],
            'number of beds': card.find('span', class_="bp-Homecard__Stats--beds").contents[0],
            'number of baths': card.find('span', class_="bp-Homecard__Stats--baths").contents[0],
            'area square': card.find('span', class_="bp-Homecard__Stats--sqft").contents[0].text + card.find('span', class_="bp-Homecard__Stats--sqft").contents[1].text,
            'address': card.find('div', class_="bp-Homecard__Address").contents[0]

        }
        df1 = pd.DataFrame(data_dict, index=[0])
        df = pd.concat([df,df1], ignore_index = True)
        # counts += len(cards)
        try:
            while True:
                next_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.CLASS_NAME, "PageArrow__direction--next"))
                )

                # next_button = wait.until(EC.element_to_be_clickable((By.CLASS_NAME, "PageArrow__direction--next")))
                next_button.click()
                card = soup.find_all("div", attrs={"data-rf-test-name": "mapHomeCard"})
                for cardd in card:
                    data_dict = {
                'image_url': cardd.find('a')['href'],
                'price': cardd.find('span', class_="bp-Homecard__Price--value").contents[0],
                'number of beds': cardd.find('span', class_="bp-Homecard__Stats--beds").contents[0],
                'number of baths': cardd.find('span', class_="bp-Homecard__Stats--baths").contents[0],
                'area square': cardd.find('span', class_="bp-Homecard__Stats--sqft").contents[0].text +
                               cardd.find('span', class_="bp-Homecard__Stats--sqft").contents[1].text,
                'address': cardd.find('div', class_="bp-Homecard__Address").contents[0]

            }
                    df1 = pd.DataFrame(data_dict, index=[0])
                    df = pd.concat([df, df1], ignore_index=True)
        except (TimeoutException, NoSuchElementException):
                print("no pages ")
        finally:
            break







    return df


def transform(df):
    df = df.drop_duplicates(subset=['image_url'])
    return df

def load_to_csv(df,csv_path):
    df.to_csv(csv_path)

def load_to_db(df,table_name,sql_connection):
    df.to_sql(table_name, sql_connection, if_exists="replace", index=False)


def run_query(sql_connection, sql_statement):
    print(sql_statement)
    query_results = pd.read_sql_query(sql_statement, sql_connection)
    print(query_results)

final_df = pd.DataFrame(columns=table_attributes)
for link in urls:
    df = extract(link, table_attributes)
    final_df = pd.concat([df,final_df])
# df = transform(df)
load_to_csv(df,csv_path)
load_to_csv(final_df,final_path)
sql_connection = sqlite3.connect(db_name)
load_to_db(df,table_name, sql_connection)
load_to_db(final_df,final_table, sql_connection)

sql_statement = f"SELECT count(*) FROM {table_name}"
run_query(sql_connection, sql_statement)

sql_statement = f"SELECT count(*) FROM {final_table}"
run_query(sql_connection, sql_statement)