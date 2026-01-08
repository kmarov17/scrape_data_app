from bs4 import BeautifulSoup as bs
import pandas as pd
from requests import get


categories = [
    {
        "id": 1,
        "label": "Cars",
        "url": "https://dakar-auto.com/senegal/voitures-4"
    },
    {
        "id": 2,
        "label": "Motorcycles",
        "url": "https://dakar-auto.com/senegal/motos-and-scooters-3"
    },
    {
        "id": 3,
        "label": "Rental cars",
        "url": " https://dakar-auto.com/senegal/location-de-voitures-19"
    }
]

def scrape_data(category_id: int, nb_pages: int):
    selected_category = next((cat for cat in categories if str(cat["id"]) == str(category_id)), None)
    if not selected_category:
        print("Invalid category selected.")
        return

    items = []
    print(f"Getting {selected_category['label']}, {nb_pages} pages")
    for page in range(1, int(nb_pages) + 1):
        url = f'{selected_category["url"]}?page={page}' # Url de la page
        print(url)
        res = get(url) # Récupération du contenu de la page
        soup = bs(res.content, 'html.parser') # Sparsifier le contenu de la page
        containers = soup.find_all('div', 'listings-cards__list-item mb-md-3 mb-3')
        print(f"Found {len(containers)} items on page {page}")
        for container in containers:
            print("Checkpoint")
            url = 'https://dakar-auto.com' + container.find('h2', 'listing-card__header__title mb-md-2 mb-0').find('a')['href']
            print("Scraping...", url)
            res_container = get(url)
            soup_container = bs(res_container.content, 'html.parser')
            item_title = soup_container.find('h1', 'listing-item__title').find('span').text.split(' ')
            del item_title[-2:]
            brand = item_title.pop(0)
            model = " ".join(item_title)
            address = soup_container.find('span', 'town-suburb d-inline-block').text.strip() + ", " + soup_container.find('span', 'province font-weight-bold d-inline-block').text.strip()
            price = soup_container.find('h4', 'listing-item__price font-weight-bold text-uppercase mb-2').text.strip().replace('\u202f', '').replace(' ', '')[:-4]
            owner = soup_container.find('h4', 'listing-item-sidebar__author-name').text.strip()
            item = {
                "Marque": brand,
                "Modèle": model,
                "Prix (F CFA)": price,
                "Adresse": address,
                "Propriétaire": owner,
            }
            item_attributes = soup_container.find_all('li', 'listing-item__attribute list-inline-item')
            for attribute in item_attributes:
                item_icon_class = attribute.find('i')['class']
                if item_icon_class[1] == 'icon-road-perspective':
                    label = "Kilométrage (KM)"
                    value = attribute.text.strip()[:-3]
                    item[label] = value
                elif item_icon_class[1] == 'icon-year-icon':
                    label = "Année"
                    value = attribute.text.strip()[7:]
                    item[label] = value
                elif item_icon_class[1] == 'icon-gear-icon':
                    label = "Boîte de vitesse"
                    value = attribute.text.strip()
                    item[label] = value
                elif item_icon_class[1] == 'icon-fuel':
                    label = "Essence"
                    value = attribute.text.strip()
                    item[label] = value
            items.append(item)
    df = pd.DataFrame(items)
    return df

def get_data_from_csv(category_id: int, dashboard: bool = False):
    selected_category = next((cat for cat in categories if str(cat["id"]) == str(category_id)), None)
    if not selected_category:
        print("Invalid category selected.")
        return None
    try:
        df = pd.read_csv(f"data/{selected_category['label'].lower()}.csv")
        if dashboard:
            df = clean_data_for_dashboard(df)
        return df
    except FileNotFoundError:
        print(f"No data found for category {selected_category['label']}. Please scrape data first.")
        return None

def clean_data_for_dashboard(df: pd.DataFrame):
    df['brand'] = df['brand'].apply(lambda x: x.split(' ')[0] if isinstance(x, str) else x)
    def convert_price(price):
        if isinstance(price, str):
            price = price.strip().replace('\u202f', '').replace(' ', '')[:-4]
            if price == 'NC':
                return None
            try:
                return int(price)
            except ValueError:
                return None
        return price
    df['price'] = df['price'].apply(convert_price)
    df = df.dropna(subset=['price'])
    return df
