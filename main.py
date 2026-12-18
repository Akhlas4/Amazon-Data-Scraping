# Importing packages
from import_file import *

# to ignore SSL certificate errors
from requests.packages.urllib3.exceptions import InsecureRequestWarning

requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

# random user-agent
from fake_useragent import UserAgent
ua = UserAgent()

# chrome_options = Options()
# chrome_options.headless = True
# chrome_options.add_argument("--window-size=1920,1200")
# driver = webdriver.Chrome(ChromeDriverManager().install())
class amazon_product_review_scraper:
    def __init__(self, amazon_site, product_asin, sleep_time=1, start_page=1, end_page=None):
        self.max_try = 10
        self.ua = ua.random
        self.main_page = "https://www." + amazon_site + "/dp/" + product_asin +'/zipcode=10001'
        self.sleep_time = sleep_time
        self.price_dict = {"origional_price": [], "scrape_price": [], "total_rating": [], "average_rating": [],
                           'free_delivery_date': [], 'stock_status': [], "ship_from": [], "sold_by": [],
                           'amazon_badge': []}
        # ,'Ranking 1':[], 'Category 1':[], 'Ranking 2':[], 'Category 2':[]}
        self.reviews_dict = {"date_info": [], "reviewer_name": [], "review_title": [], "review_content": [],
                             'reviewer_rating': [], 'total review': []}
        self.question_dict = {"question": []}
        data = self.request_wrapper(self.main_page)
        soup = BeautifulSoup(data.text, 'html.parser')

        # Rotal customre gives rating
        total_rating = soup.find('span', id="acrCustomerReviewText")
        if total_rating is None:
            total_rating = None
        else:
            total_rating = total_rating.get_text().strip().split()[0]
            total_rating = int(('').join(total_rating[0:].split(',')))

        # Amazon badge
        amazon_badge = soup.find('span', class_='ac-for-text')
        if amazon_badge is None:
            badge = None
        else:
            badge = amazon_badge.find('span').get_text()

        # Discount Price of the product
        Scrape_price = []
        price_span = soup.find("span", class_="a-price aok-align-center reinventPricePriceToPayMargin priceToPay")

        if price_span is None:
            find = soup.find_all("span", class_="a-price aok-align-center reinventPricePriceToPayMargin priceToPay")
        else:
            price = price_span.find("span", class_="a-price-whole").get_text().split('.')[0]
            price = int(('').join(price[0:].split(',')))
            Scrape_price.append(price)
        if len(Scrape_price) == 0:
            price_li = soup.find('li', {"data-defaultasin": product_asin})
            if price_li is None:
                pass
            else:
                price = price_li.find("span", class_="a-size-mini olpMessageWrapper")
                if price is None:
                    pass
                else:
                    price = price.get_text()
                    if "from" in price:
                        price = price.split('$')[1].split('.')[0]
                        price = int(('').join(price[0:].split(',')))
                        Scrape_price.append(price)
            if len(Scrape_price) == 0:
                Scrape_price.append(None)

        # Origional Price of the product
        full_price = soup.find("div", class_="a-section a-spacing-small aok-align-center")
        Origional_price = []
        if full_price is None:
            Origional_price.append(None)
        else:
            origional_price = full_price.find("span", class_="a-offscreen")
            if origional_price is None:
                Origional_price.append(None)
            else:
                origional_price = origional_price.get_text()
                origional_price = origional_price.split()[0].replace("$", '')
                origional_price = float(('').join(origional_price[0:].split(',')))
                Origional_price.append(origional_price)

        # Average rating of the product
        average_review = soup.find('span', class_="a-icon-alt")
        if average_review is None:
            average_review = None
        else:
            average_review = average_review.get_text().strip().split()[0]
            if 'Previous' in average_review:
                average_review = None
            if average_review is None:
                None
            else:
                average_review = float(('').join(average_review[0:].split(',')))

        # free delivery date
        free_delivery_date = []
        free_delivery = soup.find_all('span', class_='a-text-bold')
        for i in free_delivery[0:5]:
            if ',' in i.text:
                # if len(i.text.split(',')) == 2 or len(i.text.split(',')) == 0:
                free_delivery_date.append(i.text)
                break
            if '-' in i.text:
                text = i.text.split('-')[1]
                if len(text.split(' ')) == 3 or len(text.split(' ')) == 2:
                    free_delivery_date.append(i.text)
                    break
        if len(free_delivery_date) == 0:
            free_delivery_date.append(None)

        # Ship and Slod by
        all_data = soup.find('div', class_="tabular-buybox-container")
        selected_divs = []
        if all_data is not None:
            selected_data = all_data.find_all('span', class_='a-size-small')
            for div in selected_data[3:6]:
                selected_divs.append(div.text)
        else:
            selected_divs.append(all_data)
            selected_divs.append(None)
            selected_divs.append(None)
        ship_from = selected_divs[0]
        sold_by = selected_divs[2]

        # Check availability of product
        required_data = []
        availability_data = soup.find('div', id="availability")
        if availability_data == None:
            required_data.append('out of stock')
        else:
            availabile_data = availability_data.find('span',
                                                     class_="a-size-medium a-color-success") or availability_data.find(
                'span', class_="a-size-medium a-color-price") or availability_data.find(
                'span', class_="a-size-medium a-color-state") or availability_data.find(
                'span', class_="a-size-base a-color-price a-text-bold"
            )
            if availabile_data is None:
                required_data.append("out of stock")
            else:
                # if availabile_data == None
                for check_availability in availabile_data:
                    if check_availability is None:
                        required_data.append("out of stock")
                    else:
                        check_availability = check_availability.get_text()
                        if check_availability == ' ':
                            required_data.append("out of stock")
                        else:
                            required_data.append(check_availability)
        stock_status = required_data

        # Rank
        # try:
        #     description = []
        #     rank = []
        #     driver.get(self.main_page)
        #     driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
        #     soup = BeautifulSoup(driver.page_source, 'html.parser')
        #     table_ = soup.find('table', id="productDetails_detailBullets_sections1")
        #     table_row = table_.find_all('td')
        #     for i in table_row:
        #         if '#' in i.text:
        #             split_rank = i.text.split('(')
        #             rank1 = split_rank[0].split('in')[0]
        #             rank1 = rank1.replace("#", "")
        #             if rank1 is None:
        #                 rank1 = None
        #             rank.append(rank1)
        #             des1 = split_rank[0].split('in')[1]
        #             if des1 is None:
        #                 des1 = None
        #             description.append(des1)
        #             split_rank1 = split_rank[1].split(')')[1]
        #             if split_rank1 is None:
        #                 rank.append(None)
        #                 description.append(None)
        #             else:
        #                 if '#' in split_rank1:
        #                     rank_2nd = split_rank1.split('in')[0]
        #                     rank_2nd = rank_2nd.replace("#", "")
        #                     if rank_2nd is None:
        #                         rank_2nd = None
        #                     rank.append(rank_2nd)
        #                     dic = split_rank1.split('in')[1]
        #                     if '#' in dic:
        #                         dic = dic.split('#')[0]
        #                         if dic is None:
        #                             dic = None
        #                         description.append(dic)
        #                     else:
        #                         description.append(dic)
        #             while len(rank) == 0 and len(description) ==0:
        #                 rank.append(None)
        #                 description.append(None)
        #                 rank.append(None)
        #                 description.append(None)
        #
        # # driver.close()
        # except Exception as e:
        #     print(e)
        # if len(rank) == 0 and len(description) == 0:
        #     rank.append(None)
        #     description.append(None)
        #     rank.append(None)
        #     description.append(None)
        # print(description)
        # print(rank)

        self.price_dict['scrape_price'] = Scrape_price
        self.price_dict['origional_price'] = Origional_price
        self.price_dict['average_rating'] = average_review
        self.price_dict['total_rating'] = total_rating
        self.price_dict['ship_from'] = ship_from
        self.price_dict['sold_by'] = sold_by
        self.price_dict['free_delivery_date'] = free_delivery_date
        self.price_dict['stock_status'] = stock_status
        self.price_dict['amazon_badge'] = badge
        # self.price_dict['Ranking 1'] = rank[0]
        # self.price_dict['Category 1'] = description[0]
        # self.price_dict['Ranking 2'] = rank[1]
        # self.price_dict['Category 2'] = description[1]

        # while True:
        #     count = 0
        #     try:
        #         self.question_page = "https://www." + amazon_site + "/ask/questions/asin/" + product_asin
        #         data = self.request_wrapper(self.question_page)
        #         soup = BeautifulSoup(data.text, 'html.parser')
        #         req_question = []
        #         question_div = soup.find("div", class_="a-section askTeaserQuestions")
        #         if question_div == None:
        #             req_question.append('Have no question')
        #         else:
        #             question = question_div.find_all('span', class_="a-declarative")
        #             question_lst = []
        #             for i in question:
        #                 if str(i.text).strip() != '':
        #                     question_lst.append(str(i.text).strip())
        #
        #             for que in question_lst:
        #                 if 'See all' in que:
        #                     None
        #                 else:
        #                     req_question.append(que)
        #         self.question_dict['question'] = req_question
        #         break
        #     except requests.exceptions.ConnectionError as e:
        #         print(e)
        #         continue
        #         time.sleep(3)
        #     except Exception as e:
        #         print(e)

        self.reviews_page = "https://www." + amazon_site + "/dp/product-reviews/" + product_asin + "/ref=cm_cr_arp_d_viewopt_rvwer?sortBy=recent&pageNumber=1&reviewerType=avp_only_reviews"
        self.sleep_time = sleep_time
        # self.proxies = self.proxy_generator()
        # self.proxy = choice(self.proxies)

        self.start_page = start_page
        if (end_page == None):
            self.end_page = self.total_pages()
        else:
            self.end_page = min(end_page, self.total_pages())

    def total_pages(self):
        response = self.request_wrapper(self.reviews_page.format(1))
        soup = BeautifulSoup(response.text, 'html.parser')
        ## TODO if else
        content = soup.find("div", class_="a-row a-spacing-base a-size-base").get_text()
        total_reviews = content.strip().split()[3]
        total_reviews = int(('').join(total_reviews[0:].split(',')))
        total_reviews = 0
        self.reviews_dict['total_reviews'] = total_reviews
        if total_reviews == 0:
            total_pages = 0
        # print("Total reviews (all pages): {}".format(total_reviews), flush=True)
        # total_pages = math.ceil(total_reviews / 10)
        else:
            total_pages = 1
        return total_pages

    # MAIN FUNCTION
    def scrape(self):

        print("Total pages: {}".format(self.end_page - self.start_page + 1), flush=True)
        print("Start page: {}; End page: {}".format(self.start_page, self.end_page))
        print()
        print("Started!", flush=True)

        for page in tqdm(range(self.start_page, self.end_page + 1)):
            self.page_scraper(page)

        print("Completed!")
        print(self.reviews_dict)

        # returning df
        # return pd.DataFrame.from_dict(self.reviews_dict, orient='index')
        return pd.DataFrame(self.reviews_dict)

    def price_scrape(self):
        return pd.DataFrame(self.price_dict)

    #         print(self.price_dict)

    def question_scrape(self):
        return pd.DataFrame(self.question_dict)

    # page scrapper
    def helper(self, content, tag, parameter_key, parameter_value):
        attribute_lst = []
        attributes = content.find_all(tag, {parameter_key: parameter_value})
        for attribute in attributes:
            attribute_lst.append(attribute.contents[0])
        return attribute_lst

    def page_scraper(self, page):
        try:
            response = self.request_wrapper(self.reviews_page.format(page))
            # parsing content
            soup = BeautifulSoup(response.text, 'html.parser')
            ## reviews section
            reviews = soup.findAll("div", {"class": "a-section review aok-relative"})
            ## parsing reviews section
            reviews = BeautifulSoup('<br/>'.join([str(tag) for tag in reviews]), 'html.parser')

            # 1. name of customer
            name_lst = self.helper(reviews, "span", "class", "a-profile-name")

            # 2. review_title
            titles = reviews.find_all("a", {"data-hook": "review-title"})
            title_lst = []
            for title in titles:
                title_lst.append(title.find_all("span")[0].contents[0])
            while len(title_lst) != len(name_lst):
                title_lst.append(None)

            # 3. rating
            ratings = reviews.find_all("i", {"data-hook": "review-star-rating"})
            rating_lst = []
            for rating in ratings:
                rating_lst.append(rating.find_all("span")[0].contents[0].strip().split()[0])
            while len(rating_lst) != len(name_lst):
                rating_lst.append(None)

            # 4. date
            date_lst = self.helper(reviews, "span", "data-hook", "review-date")
            while len(name_lst) != len(date_lst):
                date_lst.append(None)

            # 5. content
            contents = reviews.find_all("span", {"data-hook": "review-body"})
            content_lst = []
            for content in contents:
                if content == None:
                    content_lst.append(None)
                else:
                    text_ = content.find_all("span")[0].get_text("\n").strip()
                    text_ = ". ".join(text_.splitlines())
                    # text_ = re.sub(' +', ' ', text_)
                    content_lst.append(text_)
            while len(name_lst) != len(content_lst):
                content_lst.append(None)

            # adding to the main list
            self.reviews_dict['date_info'].extend(date_lst)
            self.reviews_dict['reviewer_name'].extend(name_lst)
            self.reviews_dict['review_title'].extend(title_lst)
            self.reviews_dict['review_content'].extend(content_lst)
            self.reviews_dict['reviewer_rating'].extend(rating_lst)

        except Exception as e:
            print("Not able to scrape page {} (CAPTCHA is not bypassed)".format(page), flush=True)

    # wrapper around request package to make it resilient
    def request_wrapper(self, reviews_page):

        while (True):
            # amazon blocks requests that does not come from browser, therefore need to mention user-agent
            # response = requests.get(url, verify=False, headers={'User-Agent': self.ua}, proxies=self.proxy)
            response = requests.get(reviews_page, verify=False, headers={'User-Agent': self.ua})

            # checking the response code
            if (response.status_code != 200):
                raise Exception(response.raise_for_status())

            # checking whether capcha is bypassed or not (status code is 200 in case it displays the capcha image)
            if "api-services-support@amazon.com" in response.text:

                if (self.max_try == 0):
                    continue
                    # raise Exception("CAPTCHA is not bypassed")
                else:
                    time.sleep(self.sleep_time)
                    self.max_try -= 1
                    self.ua = ua.random
                    # self.proxy = choice(self.proxies)
                    continue

            self.max_try = 5
            break

        return response

    # random proxy generator
    # def proxy_generator(self):
    #     proxies = []
    #     response = requests.get("https://sslproxies.org/")
    #     # response = requests.get("https://www.proxy-list.download/HTTPS")
    #     soup = BeautifulSoup(response.content, 'html.parser')
    #     proxies_table = soup.find(id="list")
    #     # proxies_table = soup.find("tbody", attrs={'id':'tabli'})
    #     for row in proxies_table.find_all('tr'):
    #         proxies.append({
    #             'ip': row.find_all('td')[0].string,
    #             'port': row.find_all('td')[1].string
    #         })
    #
    #     proxies_lst = [{'http': 'http://' + proxy['ip'] + ':' + proxy['port']} for proxy in proxies]
    #     return proxies_lst

## Important commands:

# 1. display html
# from IPython.core.display import display, HTML
# display(HTML('<h1>Hello, world!</h1>'))

# 2. check request header
# url = 'http://whatismyheader.com/