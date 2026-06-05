import json
import re

def is_south_india(location):
    if not location:
        return False
    loc = location.lower()
    south_cities = [
        "bengaluru", "bangalore", "karnataka",
        "chennai", "tamil nadu", "coimbatore", "madurai", "trichy",
        "hyderabad", "telangana", "secunderabad",
        "kochi", "cochin", "trivandrum", "thiruvananthapuram", "kerala",
        "visakhapatnam", "vizag", "andhra pradesh", "amaravati",
        "mangaluru", "mangalore", "mysuru", "mysore"
    ]
    return any(city in loc for city in south_cities)

def extract_experience_mentions(description):
    if not description or description == "N/A":
        return []
    # Find patterns like "10+ years", "15 years", "20+ years", "20 years", "12-15 years", etc.
    patterns = [
        r'\b\d{1,2}\s*\+?\s*years?\b',
        r'\b\d{1,2}\s*-\s*\d{1,2}\s*years?\b',
        r'\b\d{1,2}\s*(?:to|\b)\s*\d{1,2}\s*years?\b'
    ]
    matches = []
    for pattern in patterns:
        found = re.findall(pattern, description, re.IGNORECASE)
        matches.extend(found)
    return list(set(matches))

def main():
    try:
        with open("jobs_results.json", "r", encoding="utf-8") as f:
            jobs = json.load(f)
    except FileNotFoundError:
        print("jobs_results.json not found")
        return
    
    print(f"Total jobs loaded: {len(jobs)}")
    
    south_india_jobs = []
    other_jobs = []
    
    for job in jobs:
        title = job.get("title", "")
        company = job.get("company", "")
        location = job.get("location", "")
        description = job.get("description", "")
        
        is_south = is_south_india(location)
        exp_mentions = extract_experience_mentions(description)
        
        # Check if description mentions high years of experience or if title indicates executive/principal level
        is_high_exp = False
        years_req = []
        for exp in exp_mentions:
            numbers = [int(s) for s in re.findall(r'\d+', exp)]
            if numbers:
                years_req.extend(numbers)
                if any(n >= 12 for n in numbers):
                    is_high_exp = True
                    
        title_lower = title.lower()
        if "principal" in title_lower or "director" in title_lower or "lead" in title_lower or "architect" in title_lower or "manager" in title_lower or "head" in title_lower:
            is_high_exp = True
            
        job_info = {
            "source": job.get("source"),
            "title": title,
            "company": company,
            "location": location,
            "date_posted": job.get("date_posted"),
            "link": job.get("link"),
            "exp_mentions": exp_mentions,
            "max_years_mentioned": max(years_req) if years_req else None,
            "description_snippet": description[:300] + "..." if len(description) > 300 else description,
            "full_description": description
        }
        
        if is_south:
            south_india_jobs.append(job_info)
        else:
            other_jobs.append(job_info)
            
    print(f"Jobs in South India: {len(south_india_jobs)}")
    print(f"Other locations: {len(other_jobs)}")
    
    # Save the filtered results
    output = {
        "south_india": south_india_jobs,
        "other": other_jobs
    }
    
    with open("filtered_jobs.json", "w", encoding="utf-8") as out_f:
        json.dump(output, out_f, indent=2, ensure_ascii=False)
        
    print("Saved filtered results to filtered_jobs.json")

if __name__ == "__main__":
    main()
