import requests
from bs4 import BeautifulSoup
import time
import json

class JobIndexScraper:
    def __init__(self):
        self.base_url = "https://www.jobindex.dk"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
    def scrape_jobs(self, search_query="", location="", max_pages=1):
        """
        Scrape job postings from JobIndex.dk
        
        Args:
            search_query: Job title or keyword to search for
            location: Location to filter jobs
            max_pages: Number of pages to scrape
            
        Returns:
            List of job dictionaries
        """
        jobs = []
        
        for page in range(1, max_pages + 1):
            print(f"Scraping page {page}...")
            
            # Build search URL
            url = f"{self.base_url}/jobsoegning"
            params = {}
            if search_query:
                params['q'] = search_query
            if location:
                params['locid'] = location
            if page > 1:
                params['page'] = page
            
            try:
                response = requests.get(url, headers=self.headers, params=params, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find job listings (adjust selectors based on actual site structure)
                job_cards = soup.find_all('div', class_='PaidJob-inner') or \
                           soup.find_all('article', class_='jobsearch-result') or \
                           soup.find_all('div', class_='jix_robotjob')
                
                if not job_cards:
                    print(f"No job cards found on page {page}. The site structure may have changed.")
                    break
                
                for card in job_cards:
                    job = self.parse_job_card(card)
                    if job:
                        jobs.append(job)
                
                print(f"Found {len(job_cards)} jobs on page {page}")
                
                # Be respectful - add delay between requests
                if page < max_pages:
                    time.sleep(2)
                    
            except requests.RequestException as e:
                print(f"Error fetching page {page}: {e}")
                break
        
        return jobs
    
    def parse_job_card(self, card):
        """Extract job information from a job card element"""
        try:
            job = {}
            
            # Job title
            title_elem = card.find('h4') or card.find('a', class_='jix_robotjob--link')
            job['title'] = title_elem.get_text(strip=True) if title_elem else "N/A"
            
            # Company name
            company_elem = card.find('div', class_='jix_robotjob--company') or \
                          card.find('a', class_='PaidJob-company')
            job['company'] = company_elem.get_text(strip=True) if company_elem else "N/A"
            
            # Location
            location_elem = card.find('div', class_='jix_robotjob--location') or \
                           card.find('span', class_='PaidJob-location')
            job['location'] = location_elem.get_text(strip=True) if location_elem else "N/A"
            
            # Job link
            link_elem = card.find('a', href=True)
            if link_elem:
                href = link_elem['href']
                job['url'] = href if href.startswith('http') else self.base_url + href
            else:
                job['url'] = "N/A"
            
            # Job description snippet
            desc_elem = card.find('div', class_='jix_robotjob--description') or \
                       card.find('p', class_='PaidJob-description')
            job['description'] = desc_elem.get_text(strip=True) if desc_elem else "N/A"
            
            # Posted date
            date_elem = card.find('span', class_='jix_robotjob--date') or \
                       card.find('time')
            job['posted_date'] = date_elem.get_text(strip=True) if date_elem else "N/A"
            
            return job
            
        except Exception as e:
            print(f"Error parsing job card: {e}")
            return None
    
    def save_to_json(self, jobs, filename="jobs.json"):
        """Save scraped jobs to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        print(f"Saved {len(jobs)} jobs to {filename}")


# Example usage
if __name__ == "__main__":
    scraper = JobIndexScraper()
    
    # Scrape jobs - adjust parameters as needed
    jobs = scraper.scrape_jobs(
        search_query="python developer",  # Search for specific job titles
        location="",                       # Leave empty for all locations
        max_pages=2                        # Number of pages to scrape
    )
    
    # Display results
    print(f"\nTotal jobs scraped: {len(jobs)}")
    print("\nFirst 3 jobs:")
    for i, job in enumerate(jobs[:3], 1):
        print(f"\n{i}. {job['title']}")
        print(f"   Company: {job['company']}")
        print(f"   Location: {job['location']}")
        print(f"   URL: {job['url']}")
    
    # Save to JSON file
    if jobs:
        scraper.save_to_json(jobs, "jobindex_jobs.json")