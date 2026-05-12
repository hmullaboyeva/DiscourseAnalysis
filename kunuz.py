import requests
from bs4 import BeautifulSoup
import time


HEADERS = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/50.0.2661.102 Safari/537.36'}

def store_text(i, k, subject, link):
    resp = requests.get(link, headers=HEADERS).text
    soup = BeautifulSoup(resp, 'html.parser')
    text = ""
    container = soup.find('div', class_='news-inner__content-page')
    for p in container.find_all('p'):
        text += " " + p.text
    if len(text) > 0:
        with open(f"text/{i}_{k}.txt", "w", encoding="utf-8") as f:
            f.write(subject+"\n\n")
            f.write(text)
        f.close()


for i in range(1, 10):
  print("i: ", i)
  url = f"https://kun.uz/news/search?q=Eron&page={i}"
  resp = requests.get(url, headers=HEADERS).text
  soup = BeautifulSoup(resp, 'html.parser')
  links = soup.find_all('a', class_='small-cards__default-item')
  k = 1
  for l in links:
    link = l.get('href')
    subject_p = l.find('p', class_='small-cards__default-text')
    subject = subject_p.text
    print(f"{k}: {subject}")
    store_text(i, k, subject, f"https://kun.uz{link}")
    k = k + 1
    time.sleep(2)
print("Done!")

