from bs4 import BeautifulSoup
from selenium import webdriver
from time import sleep

JOB_WEBSITE_PATH = 'https://pk.linkedin.com/jobs/'


def initialize_driver():
    """Automate browser interaction using Selenium."""
    options = webdriver.ChromeOptions()
    options.add_experimental_option('detach', True)
    # options.add_argument('--headless')
    driver = webdriver.Chrome(options=options)

    return driver

def scrape_jobs_from_website(driver, url):
    """Scrape job listings from a given website URL."""
    driver.get(url)
    page_source = driver.page_source
    soup = BeautifulSoup(page_source, 'html.parser')
    job_cards = soup.find_all('div', class_='base-card relative w-full hover:no-underline focus:no-underline base-card--link base-search-card base-search-card--link job-search-card')
    job_info = []
    page_number = 1
    for job in job_cards:
        title = job.find('h3', class_='base-search-card__title').get_text(strip=True)
        company = job.find('a', class_='hidden-nested-link').get_text(strip=True)
        location = job.find('span', class_='job-search-card__location').get_text(strip=True)
        job_info.append({'page': page_number, 'title': title, 'company': company, 'location': location})
    return job_info


if __name__ == "__main__":
    job_type = input("Enter the job type you are interested in (e.g., 'virtual assistant'): ")
    search_url = f'{JOB_WEBSITE_PATH}{job_type}'
    driver = initialize_driver()
    jobs = scrape_jobs_from_website(driver, search_url)
    