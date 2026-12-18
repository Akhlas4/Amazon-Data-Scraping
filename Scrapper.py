from import_file import *
from main import amazon_product_review_scraper

now = time.time()
today = datetime.datetime.today()
tday = today.strftime("%m-%d-%Y")
review_sheet = pd.DataFrame()
price_sheet = pd.DataFrame()
question_sheet = pd.DataFrame()
df = pd.read_excel('Competitor Report.xlsx')
ASIN_Numbers = df['asin_number']
# ASIN_Numbers = ['B00N18R9W0']
for ASIN_Number in ASIN_Numbers:
    while True:
        try:
            print(ASIN_Number)
            review_scraper = amazon_product_review_scraper(amazon_site="amazon.com", product_asin=ASIN_Number)
            today = datetime.datetime.today()
            tday = today.strftime("%m-%d-%Y")
            price_df = review_scraper.price_scrape()
            # price_df = price_df.transpose()
            price_df['date'] = tday
            price_df['asin_number'] = ASIN_Number
            print(price_df)
            price_sheet = price_sheet.append(price_df, ignore_index=True)
            break
        except requests.exceptions.ConnectionError as e:
            print(e)
            time.sleep(3)
            continue
        except Exception as e:
            print(e)
            break
    time.sleep(5)
price_df = pd.merge(df, price_sheet, on='asin_number', how='outer')
price_df.to_excel(tday + 'prices for MDB Amazon Competitor.xlsx', index=False)

# from utils import *
# email()
