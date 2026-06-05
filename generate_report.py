import json
import os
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

def main():
    try:
        with open("filtered_jobs.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("filtered_jobs.json not found")
        return
        
    south_india = data.get("south_india", [])
    
    # Let's filter and analyze for "Applied AI Architect" profiles that fit senior levels (especially around 20 years or 12-15+ years)
    senior_jobs = []
    other_jobs = []
    
    for job in south_india:
        desc = job['full_description']
        title = job['title']
        company = job['company']
        location = job['location']
        link = job['link']
        source = job['source']
        
        # Check if description mentions high years of experience or senior keywords
        desc_lower = desc.lower()
        title_lower = title.lower()
        
        # Look for experience mentions in full description
        exp_matches = re.findall(r'(\d{1,2}\s*\+?\s*years?)', desc_lower)
        exp_range_matches = re.findall(r'(\d{1,2}\s*-\s*\d{1,2}\s*years?)', desc_lower)
        all_exps = list(set(exp_matches + exp_range_matches))
        
        # Parse years to find maximum or matching years
        years = []
        for exp in all_exps:
            nums = [int(n) for n in re.findall(r'\d+', exp)]
            years.extend(nums)
            
        max_year = max(years) if years else 0
        
        # Determine seniority rating
        is_senior = False
        rating_reasons = []
        if max_year >= 12:
            is_senior = True
            rating_reasons.append(f"Mentions {max_year}+ years of experience in requirements")
        if any(keyword in title_lower for keyword in ["director", "principal", "distinguished", "head", "vice president", "vp", "chief", "senior partner", "sr."]):
            is_senior = True
            rating_reasons.append("Title suggests high seniority (Director/Principal/Distinguished/Sr.)")
        if "lead" in title_lower or "architect" in title_lower:
            if max_year >= 8:
                is_senior = True
                rating_reasons.append("Architect/Lead role with 8+ years mentioned")
                
        # Look for specific sentences containing years of experience
        req_sentences = []
        for line in desc.split('\n'):
            line_lower = line.lower()
            if any(k in line_lower for k in ["year", "exp", "qualification", "degree", "phd", "master"]):
                if len(line.strip()) > 10:
                    req_sentences.append(line.strip())
                    
        job_details = {
            "title": title,
            "company": company,
            "location": location,
            "date_posted": job.get("date_posted", "N/A"),
            "link": link,
            "source": source,
            "max_year": max_year,
            "all_exps": all_exps,
            "reasons": rating_reasons,
            "req_snippets": req_sentences[:4],
            "description": desc
        }
        
        if is_senior:
            senior_jobs.append(job_details)
        else:
            other_jobs.append(job_details)
            
    # Sort senior jobs by experience requirements desc
    senior_jobs.sort(key=lambda x: x['max_year'], reverse=True)
    
    # Create the report
    artifact_dir = "/Users/rj/.gemini/antigravity-cli/brain/31d12139-fcdc-4f4b-8d05-81a061fc7f8a"
    os.makedirs(artifact_dir, exist_ok=True)
    report_path = os.path.join(artifact_dir, "director_of_ai_jobs.md")
    
    with open(report_path, "w", encoding="utf-8") as rf:
        rf.write("# Director of AI Job Openings (South India)\n\n")
        rf.write(f"Analyzed {len(south_india)} job postings in South India for **Director of AI** (and related senior AI leadership/architect roles) matching high experience levels (15 to 20 years).\n\n")
        
        rf.write("## 🌟 Top Match Candidates (Senior / Leadership / High Experience)\n")
        rf.write("These jobs match the profile of an experienced (15-20+ years) Director of AI or senior AI leader in South India (e.g. Bangalore, Hyderabad, Chennai).\n\n")
        
        for idx, job in enumerate(senior_jobs):
            rf.write(f"### {idx + 1}. {job['title']} — {job['company']}\n")
            rf.write(f"- **Location**: {job['location']}\n")
            rf.write(f"- **Source**: {job['source']} | **Posted**: {job['date_posted']}\n")
            rf.write(f"- **Apply Link**: [{job['company']} Listing]({job['link']})\n")
            if job['reasons']:
                rf.write(f"- **Seniority Check**: {', '.join(job['reasons'])}\n")
            rf.write("- **Experience mentions in description**: " + (", ".join(job['all_exps']) if job['all_exps'] else "None explicitly listed") + "\n")
            rf.write("- **Key Requirements & Snippets**:\n")
            for snip in job['req_snippets']:
                rf.write(f"  - *{snip}*\n")
            rf.write("\n---\n\n")
            
        rf.write("## 💼 Other AI Architect / Solution Engineer Openings\n")
        rf.write("These roles are targeted at mid-to-senior levels (typically 6-10 years) in South India.\n\n")
        
        rf.write("| Title | Company | Location | Date Posted | Experience Mentions | Link |\n")
        rf.write("| :--- | :--- | :--- | :--- | :--- | :--- |\n")
        for job in other_jobs:
            exps = ", ".join(job['all_exps']) if job['all_exps'] else "Not specified"
            rf.write(f"| {job['title']} | {job['company']} | {job['location']} | {job['date_posted']} | {exps} | [Link]({job['link']}) |\n")
            
    print(f"Report generated successfully at {report_path}")
    print(f"Total senior jobs: {len(senior_jobs)}")
    print(f"Total other jobs: {len(other_jobs)}")

if __name__ == "__main__":
    main()
