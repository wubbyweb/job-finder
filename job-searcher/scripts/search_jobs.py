#!/usr/bin/env python3
import sys
import argparse
import json
import time
import urllib.parse
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By

def get_indeed_domain(country):
    c = country.lower().strip()
    if 'india' in c:
        return 'in.indeed.com'
    elif 'canada' in c:
        return 'ca.indeed.com'
    elif 'united kingdom' in c or 'uk' in c or 'great britain' in c:
        return 'uk.indeed.com'
    elif 'germany' in c or 'deutschland' in c:
        return 'de.indeed.com'
    elif 'france' in c:
        return 'fr.indeed.com'
    elif 'australia' in c:
        return 'au.indeed.com'
    elif 'brazil' in c or 'brasil' in c:
        return 'br.indeed.com'
    elif 'singapore' in c:
        return 'sg.indeed.com'
    else:
        return 'www.indeed.com'

def get_driver():
    options = Options()
    options.binary_location = '/Applications/Firefox.app/Contents/MacOS/firefox'
    options.add_argument('--headless')
    options.set_preference("general.useragent.override", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/119.0")
    service = Service(executable_path='/usr/local/bin/geckodriver')
    return webdriver.Firefox(service=service, options=options)

def fetch_indeed_description(jk, domain):
    driver = get_driver()
    viewjob_url = f"https://{domain}/viewjob?jk={jk}"
    description = "N/A"
    try:
        driver.get(viewjob_url)
        time.sleep(2)
        for selector in ["div#jobDescriptionText", "div.jobsearch-JobComponent-description"]:
            try:
                desc_el = driver.find_element(By.CSS_SELECTOR, selector)
                if desc_el and desc_el.text.strip():
                    description = desc_el.text.strip()
                    break
            except Exception:
                pass
    except Exception as e:
        print(f"Warning: failed to fetch description for Indeed job key {jk}: {e}", file=sys.stderr)
    finally:
        driver.quit()
    return description

def search_linkedin_jobs(title, country, experience=None, salary=None, limit=5):
    print(f"\n--- Searching LinkedIn Jobs for '{title}' in '{country}' ---")
    driver = get_driver()
    keywords = title
    if experience:
        keywords += f" {experience}"
    if salary:
        keywords += f" {salary}"
        
    encoded_keywords = urllib.parse.quote_plus(keywords)
    encoded_location = urllib.parse.quote_plus(country)
    
    url = f"https://www.linkedin.com/jobs/search/?keywords={encoded_keywords}&location={encoded_location}"
    print(f"Navigating to LinkedIn search URL: {url}")
    
    jobs = []
    try:
        driver.get(url)
        time.sleep(4)
        
        # Scroll down to load initial set of cards
        for _ in range(2):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.5)
            
        cards = driver.find_elements(By.CSS_SELECTOR, "div.job-search-card")
        if not cards:
            cards = driver.find_elements(By.CLASS_NAME, "base-card")
            
        total_found = len(cards)
        print(f"Found {total_found} LinkedIn job cards. Processing top {min(limit, total_found)}...")
        
        for idx in range(min(limit, total_found)):
            card = cards[idx]
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", card)
            time.sleep(0.3)
            
            job_title = "N/A"
            try:
                title_el = card.find_element(By.CSS_SELECTOR, "h3.base-search-card__title")
                job_title = title_el.text.strip()
            except Exception:
                try:
                    title_el = card.find_element(By.CSS_SELECTOR, "a.base-card__full-link span.sr-only")
                    job_title = title_el.text.strip()
                except Exception:
                    pass
                    
            company = "N/A"
            try:
                company_el = card.find_element(By.CSS_SELECTOR, "h4.base-search-card__subtitle, a.base-search-card__subtitle-link")
                company = company_el.text.strip()
            except Exception:
                pass
                
            location = "N/A"
            try:
                location_el = card.find_element(By.CSS_SELECTOR, "span.job-search-card__location")
                location = location_el.text.strip()
            except Exception:
                pass
                
            date_posted = "N/A"
            try:
                date_el = card.find_element(By.CSS_SELECTOR, "time.job-search-card__listdate, time.job-search-card__listdate--new")
                date_posted = date_el.text.strip()
            except Exception:
                pass
                
            link = "N/A"
            try:
                link_el = card.find_element(By.CSS_SELECTOR, "a.base-card__full-link")
                link = link_el.get_attribute("href")
            except Exception:
                pass
                
            # Click card to load description
            description = "N/A"
            try:
                driver.execute_script("arguments[0].click();", card)
                time.sleep(1.2)
                
                try:
                    show_more_btn = driver.find_element(By.CSS_SELECTOR, "button.show-more-less-html__button, button.show-more-less-html__button--more")
                    if show_more_btn:
                        driver.execute_script("arguments[0].click();", show_more_btn)
                        time.sleep(0.5)
                except Exception:
                    pass
                
                for selector in ["div.description__text", "div.show-more-less-html__markup", "section.description"]:
                    try:
                        desc_el = driver.find_element(By.CSS_SELECTOR, selector)
                        if desc_el and desc_el.text.strip():
                            description = desc_el.text.strip()
                            if description.endswith("Show less"):
                                description = description[:-9].strip()
                            elif description.endswith("Show more"):
                                description = description[:-9].strip()
                            break
                    except Exception:
                        pass
            except Exception as click_err:
                print(f"Warning: could not load description for LinkedIn job {idx+1}: {click_err}", file=sys.stderr)
                
            jobs.append({
                "source": "LinkedIn",
                "title": job_title,
                "company": company,
                "location": location,
                "date_posted": date_posted,
                "link": link,
                "description": description
            })
            print(f"Processed LinkedIn job {idx+1}/{min(limit, total_found)}: {job_title} at {company}")
    except Exception as e:
        print(f"Error searching LinkedIn: {e}", file=sys.stderr)
    finally:
        driver.quit()
        
    return jobs

def search_indeed_jobs(title, country, experience=None, salary=None, limit=5):
    domain = get_indeed_domain(country)
    print(f"\n--- Searching Indeed Jobs ({domain}) for '{title}' in '{country}' ---")
    
    driver = get_driver()
    keywords = title
    if experience:
        keywords += f" {experience}"
    if salary:
        keywords += f" {salary}"
        
    encoded_keywords = urllib.parse.quote_plus(keywords)
    encoded_location = urllib.parse.quote_plus(country)
    
    url = f"https://{domain}/jobs?q={encoded_keywords}&l={encoded_location}"
    print(f"Navigating to Indeed search URL: {url}")
    
    raw_jobs = []
    try:
        driver.get(url)
        time.sleep(4)
        
        cards = driver.find_elements(By.CSS_SELECTOR, "div.job_seen_beacon")
        total_found = len(cards)
        print(f"Found {total_found} Indeed job cards. Collecting basic info for top {min(limit, total_found)}...")
        
        for idx in range(min(limit, total_found)):
            card = cards[idx]
            
            job_title = "N/A"
            link = "N/A"
            jk = ""
            try:
                title_el = card.find_element(By.CSS_SELECTOR, "h3.jobTitle a")
                job_title = title_el.text.strip()
                link = title_el.get_attribute("href")
                jk = title_el.get_attribute("data-jk") or card.get_attribute("data-jk")
                if not jk and link:
                    parsed = urllib.parse.urlparse(link)
                    params = urllib.parse.parse_qs(parsed.query)
                    if 'jk' in params:
                        jk = params['jk'][0]
                if link and link.startswith("/"):
                    link = f"https://{domain}" + link
            except Exception:
                pass
                
            company = "N/A"
            try:
                company_el = card.find_element(By.CSS_SELECTOR, 'span[data-testid="company-name"]')
                company = company_el.text.strip()
            except Exception:
                pass
                
            location = "N/A"
            try:
                location_el = card.find_element(By.CSS_SELECTOR, 'div[data-testid="text-location"]')
                location = location_el.text.strip()
            except Exception:
                pass
                
            date_posted = "N/A"
            try:
                date_el = card.find_element(By.CSS_SELECTOR, "span.date, span.myJobsState")
                date_posted = date_el.text.strip()
            except Exception:
                pass
                
            raw_jobs.append({
                "source": "Indeed",
                "title": job_title,
                "company": company,
                "location": location,
                "date_posted": date_posted,
                "link": link,
                "jk": jk
            })
    except Exception as e:
        print(f"Error listing Indeed jobs: {e}", file=sys.stderr)
    finally:
        driver.quit()
        
    # Now fetch descriptions in fresh sessions for each collected job
    jobs = []
    for idx, rj in enumerate(raw_jobs):
        description = "N/A"
        if rj["jk"]:
            print(f"Fetching description for Indeed job {idx+1}/{len(raw_jobs)}: {rj['title']} at {rj['company']} (jk: {rj['jk']})...")
            description = fetch_indeed_description(rj["jk"], domain)
            
        jobs.append({
            "source": rj["source"],
            "title": rj["title"],
            "company": rj["company"],
            "location": rj["location"],
            "date_posted": rj["date_posted"],
            "link": rj["link"],
            "description": description
        })
        print(f"Processed Indeed job {idx+1}/{len(raw_jobs)}: {rj['title']} at {rj['company']}")
        
    return jobs

def search_other_boards(title, country, experience=None, salary=None, limit=2):
    print(f"\n--- Searching Other Job Boards via DuckDuckGo Search ---")
    
    # 13 portals requested by user
    sites = [
        ("Naukri.com", "naukri.com"),
        ("foundit", "foundit.in"),
        ("Shine.com", "shine.com"),
        ("TimesJobs", "timesjobs.com"),
        ("Glassdoor India", "glassdoor.co.in"),
        ("iimjobs", "iimjobs.com"),
        ("Hirist", "hirist.tech"),
        ("Cutshort", "cutshort.io"),
        ("Instahyre", "instahyre.com"),
        ("Internshala", "internshala.com"),
        ("Freshersworld", "freshersworld.com"),
        ("Apna", "apna.co"),
        ("Job Hai", "jobhai.com")
    ]
    
    driver = get_driver()
    jobs = []
    
    for board_name, domain in sites:
        print(f"Querying DuckDuckGo for postings on {board_name} ({domain})...")
        
        # Build strict query
        query = f'site:{domain} "{title}" "{country}"'
        if experience:
            query += f' "{experience}"'
        if salary:
            query += f' "{salary}"'
            
        encoded_query = urllib.parse.quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded_query}"
        
        try:
            driver.get(url)
            time.sleep(1.2)
            results = driver.find_elements(By.CSS_SELECTOR, "div.result")
            
            # Fallback to relaxed query if no strict results found
            if not results:
                relaxed_query = f'site:{domain} {title} {country}'
                if experience:
                    relaxed_query += f' {experience}'
                print(f"No strict results for {board_name}. Trying relaxed query: {relaxed_query}...")
                url_relaxed = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote_plus(relaxed_query)}"
                driver.get(url_relaxed)
                time.sleep(1.2)
                results = driver.find_elements(By.CSS_SELECTOR, "div.result")
                
            extracted_count = 0
            for res in results:
                if extracted_count >= limit:
                    break
                    
                title_text = "N/A"
                link = "N/A"
                snippet = "N/A"
                
                try:
                    title_el = res.find_element(By.CSS_SELECTOR, "h2.result__title")
                    title_text = title_el.text.strip()
                    
                    a = res.find_element(By.CSS_SELECTOR, "h2.result__title a")
                    link = a.get_attribute("href")
                except Exception:
                    pass
                    
                try:
                    snippet_el = res.find_element(By.CSS_SELECTOR, "a.result__snippet")
                    snippet = snippet_el.text.strip()
                except Exception:
                    pass
                    
                # Clean up title if it contains domain suffix
                clean_title = title_text
                for suffix in [f" - {board_name}", f" | {board_name}", f" at {board_name}", f" - {domain}", f" | {domain}"]:
                    if clean_title.lower().endswith(suffix.lower()):
                        clean_title = clean_title[:-len(suffix)].strip()
                        
                company = board_name
                
                jobs.append({
                    "source": board_name,
                    "title": clean_title,
                    "company": company,
                    "location": country,
                    "date_posted": "N/A (Indexed on DDG)",
                    "link": link,
                    "description": snippet
                })
                extracted_count += 1
                
            print(f"Collected {extracted_count} jobs from {board_name}")
            
        except Exception as e:
            print(f"Warning: error searching {board_name}: {e}", file=sys.stderr)
            
    driver.quit()
    return jobs

def main():
    parser = argparse.ArgumentParser(description="Search for jobs using Selenium and Geckodriver.")
    parser.add_argument("--title", required=True, help="Job title to search for")
    parser.add_argument("--country", required=True, help="Country to search in")
    parser.add_argument("--experience", help="Years of experience filter")
    parser.add_argument("--salary", help="Salary range filter")
    parser.add_argument("--limit", type=int, default=5, help="Maximum number of jobs to process per platform")
    parser.add_argument("--limit-others", type=int, default=2, help="Max jobs to fetch per other platform via DDG")
    parser.add_argument("--output", default="jobs_results.json", help="Output JSON file name")
    
    args = parser.parse_args()
    
    combined_results = []
    
    # 1. Search LinkedIn
    linkedin_results = search_linkedin_jobs(
        title=args.title,
        country=args.country,
        experience=args.experience,
        salary=args.salary,
        limit=args.limit
    )
    combined_results.extend(linkedin_results)
    
    # 2. Search Indeed
    indeed_results = search_indeed_jobs(
        title=args.title,
        country=args.country,
        experience=args.experience,
        salary=args.salary,
        limit=args.limit
    )
    combined_results.extend(indeed_results)
    
    # 3. Search other 13 boards
    other_results = search_other_boards(
        title=args.title,
        country=args.country,
        experience=args.experience,
        salary=args.salary,
        limit=args.limit_others
    )
    combined_results.extend(other_results)
        
    # Write output to JSON
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(combined_results, f, indent=2, ensure_ascii=False)
        
    print(f"\nSuccessfully wrote {len(combined_results)} jobs to {args.output}")

if __name__ == "__main__":
    main()
