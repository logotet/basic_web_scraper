import urllib.parse as parser
from bs4 import BeautifulSoup

def normalize_url(url: str) -> str:
    parsed_url = parser.urlparse(url)
    netloc = parsed_url.netloc
    path = parsed_url.path.rstrip('/')

    if path == "":
        return netloc

    s = f"{netloc}{path}"
    return s

def get_h1_from_html(html) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    result = soup.h1

    if result is None:
        return ""

    return result.string


def get_first_paragraph_from_html(html) -> str:
    soup = BeautifulSoup(html, 'html.parser')

    p1 = soup.find('p')

    if p1 is None:
        return ""

    return p1.string

def get_urls_from_html(html, base_url) -> list[str]:
    soup = BeautifulSoup(html, 'html.parser')
    base_domain = parser.urlparse(base_url).netloc

    links_tags = soup.find_all('a')

    if not links_tags:
        return []
    
    links = []

    for tag in links_tags:
        link = parser.urljoin(base_url, tag['href'])
        parsed = parser.urlparse(link)

        if parsed.netloc == base_domain:
            links.append(link)

    return links

def get_images_from_html(html, base_url) -> list[str]:
    soup = BeautifulSoup(html, 'html.parser')

    image_links_tags = soup.find_all('img')
    
    if not image_links_tags:
        return []
    
    links = []

    for tag in image_links_tags:
        try:
            relative_link = tag['src']            
            link = parser.urljoin(base_url, relative_link)
            links.append(link)
        except:
            continue

    return links

def extract_page_data(html, page_url) -> dict[str, str]:
    page_data = {}
    page_data['page_url'] = page_url
    page_data['h1'] = get_h1_from_html(html)
    page_data['first_paragraph'] = get_first_paragraph_from_html(html)
    page_data['outgoing_link_urls'] = get_urls_from_html(html, page_url)
    page_data['image_urls'] = get_images_from_html(html, page_url)
    
    return page_data