---
name: job-searcher
description: Search for jobs in a given country for a given job title, experience level, and salary range using Selenium and Geckodriver.
---

# Job Searcher Skill

Use this skill to automate searching for job postings on LinkedIn (using Selenium and Geckodriver) and filtering the results based on job title, country, years of experience, and salary range.

## Input Extraction

When a user requests a job search, extract the following parameters:
- **Job Title**: The targeted role (e.g., "Python Developer", "Data Scientist", "Software Engineer").
- **Country**: The target country or location (e.g., "Canada", "United States", "Germany").
- **Years of Experience**: The candidate's experience level (e.g., "3 years", "entry-level", "senior").
- **Salary Range**: The desired salary expectations (e.g., "$90,000 - $110,000", "120k").

## Execution Steps

### 1. Run the Python Search Script
Run the automated Selenium search script in the virtual environment. Use the `run_command` tool to execute:

```bash
.venv/bin/python job-searcher/scripts/search_jobs.py --title "<title>" --country "<country>" --limit 15 --output jobs_results.json
```

If the user provided experience level or salary expectations, pass them as search keywords to help the initial keyword search:
- `--experience "<experience>"`
- `--salary "<salary>"`

Example command:
```bash
.venv/bin/python job-searcher/scripts/search_jobs.py --title "Python Developer" --country "Canada" --experience "3 years" --salary "90k" --limit 15 --output jobs_results.json
```

### 2. Read Search Results
Once the command completes successfully, read the output file `jobs_results.json` using the `view_file` tool:
- Path: `jobs_results.json`

### 3. Filter and Analyze Matches (LLM Reasoning)
Analyze each job in the JSON file using your LLM intelligence. Match it against the user's requirements:
- **Title Relevance**: Ensure the job title is a good match for the requested title.
- **Experience Match**: Scan the `description` text for mentions of required experience (e.g., "3+ years", "minimum 5 years", "entry level"). Compare this with the user's experience:
  - If the job requires significantly more experience than the user has, flag it as an overmatch or filter it out.
  - If it matches or is slightly below/above, flag it as a good match.
- **Salary Match**: Check the `description` for salary/compensation mentions. Compare with the user's requested salary range. If no salary info is mentioned, list the salary as "Not specified" but keep the job if the other requirements align.

### 4. Format and Present Results
Provide a clear, professional summary report of the matches. The report must include:
1. **Search Summary**: Total jobs analyzed, number of matching jobs found.
2. **Matching Jobs Table**:
   | Title | Company | Location | Date Posted | Rationale | Apply Link |
   | :--- | :--- | :--- | :--- | :--- | :--- |
   | [Title] | [Company] | [Location] | [Date] | [Why it matches / Experience & Salary check] | [Link] |
3. **Top Recommendations Detailed Breakdown**: For the best 3-5 matches, provide a bulleted summary of why it's a great match and a snippet of the requirements.
