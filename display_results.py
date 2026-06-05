import json

def main():
    try:
        with open("filtered_jobs.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("filtered_jobs.json not found")
        return
        
    south_india = data.get("south_india", [])
    print(f"=== {len(south_india)} Jobs in South India ===")
    
    for idx, job in enumerate(south_india):
        print(f"\n[{idx + 1}] {job['title']} at {job['company']}")
        print(f"    Location: {job['location']} | Source: {job['source']}")
        print(f"    Link: {job['link']}")
        print(f"    Exp Mentions: {', '.join(job['exp_mentions'])}")
        
        # Let's search for "years" or "experience" in full description to show a brief snippet of requirement
        desc = job['full_description'].lower()
        sentences = desc.split('\n')
        matching_sentences = []
        for s in sentences:
            if 'year' in s or 'experience' in s or 'exp' in s or 'qualification' in s:
                matching_sentences.append(s.strip())
        print("    Req Snippets:")
        for ms in matching_sentences[:3]:
            print(f"      - {ms}")
            
if __name__ == "__main__":
    main()
