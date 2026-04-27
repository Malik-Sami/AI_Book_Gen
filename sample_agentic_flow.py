import time
from typing import Optional

# LangChain Imports
from langchain_openai import ChatOpenAI
from langchain.agents import initialize_agent, AgentType
from langchain.tools import tool

# Selenium & Scraping Imports
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

# PDF Import
from fpdf import FPDF

# --- CONFIGURATION ---
OPENAI_API_KEY = "YOUR_KEY_HERE" # <--- INPUT YOUR KEY
MODEL_NAME = "gpt-4-turbo"       # GPT-4 is recommended for complex reasoning

# --- 1. THE SHARED BROWSER (Singleton) ---
# The agent needs a persistent browser so it doesn't open/close 
# a new window for every single step.
class BrowserManager:
    def __init__(self):
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    
    def get_driver(self):
        return self.driver

browser_manager = BrowserManager()

# --- 2. DEFINE THE TOOLS ---
# These are the "skills" we give to the AI Agent.

@tool
def wait_for_login(dummy_input: str) -> str:
    """
    Pauses the execution to allow the user to manually log in to LinkedIn.
    Input is ignored. Returns success message.
    """
    driver = browser_manager.get_driver()
    driver.get("https://www.linkedin.com/login")
    print("\n⚠️  [TOOL ACTION]: Please log in to LinkedIn manually in the browser window.")
    input("Press ENTER in this terminal once you are logged in...")
    return "User has successfully logged in."

@tool
def scrape_linkedin_job(url: str) -> str:
    """
    Useful for extracting the job description text from a LinkedIn job URL.
    Input: The full URL of the job posting.
    Output: The text content of the job description.
    """
    driver = browser_manager.get_driver()
    driver.get(url)
    time.sleep(3) # Wait for page load
    
    # Try to expand the description
    try:
        btn = driver.find_element(By.CLASS_NAME, "jobs-description__footer-button")
        btn.click()
    except:
        pass

    soup = BeautifulSoup(driver.page_source, "html.parser")
    
    # Attempt to find the description container
    # (These selectors change, but this is a common one)
    desc_box = soup.find("div", {"id": "job-details"})
    if not desc_box:
        desc_box = soup.find("div", class_="jobs-description__content")
        
    if desc_box:
        return desc_box.get_text(separator="\n", strip=True)
    else:
        return "Error: Could not find job description content on this page."

@tool
def read_local_resume(filepath: str) -> str:
    """
    Useful for reading the user's current resume from a text file.
    Input: The filename (e.g., 'my_resume.txt').
    Output: The content of the file.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "Error: File not found."

@tool
def save_resume_to_pdf(text_content: str) -> str:
    """
    Useful for saving the final tailored resume to a PDF file.
    Input: The full text of the new resume.
    Output: Success message with filename.
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", size=11)
    
    # Sanitize text for FPDF (Latin-1 encoding issue handling)
    clean_text = text_content.replace("•", "-").encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 10, clean_text)
    
    filename = "Agent_Tailored_Resume.pdf"
    pdf.output(filename)
    return f"Successfully saved PDF to {filename}"

# --- 3. INITIALIZE THE AGENT ---

# The LLM (Brain)
llm = ChatOpenAI(temperature=0, model=MODEL_NAME, openai_api_key=OPENAI_API_KEY)

# List of tools available to the agent
tools = [
    wait_for_login,
    scrape_linkedin_job,
    read_local_resume,
    save_resume_to_pdf
]

# Initialize the Agent
# STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION is powerful because it handles multi-input tools well
agent = initialize_agent(
    tools, 
    llm, 
    agent=AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION, 
    verbose=True # This prints the Agent's "Thought Process" to the console
)

# --- 4. EXECUTION ---

# The System Prompt / Task Description
# We embed the "Perfect Prompt" logic here as the instruction for the agent.

job_url_input = input("Enter the LinkedIn Job URL: ")

task_instruction = f"""
You are an expert AI Job Application Agent.

Here is your mission:
1. First, ensure the user is logged into LinkedIn using the `wait_for_login` tool.
2. Scrape the job description from this URL: {job_url_input}
3. Read the user's current resume from the file "my_resume.txt".
4. THINK: Analyze the Job Description and the Resume. Identify the top keywords and requirements.
5. REWRITE: Rewrite the resume completely to match the job description.
   - Use the "Action Verb + Task + Result" format for bullet points.
   - Integrate keywords found in the job description.
   - Keep the format clean (Header, Skills, Experience).
   - DO NOT include any analysis or chatty text in the final version, just the resume content.
6. Save the rewritten resume text to a PDF using the `save_resume_to_pdf` tool.

Do not stop until the PDF is saved.
"""

# Run the Agent
try:
    agent.run(task_instruction)
    print("\n✅ Mission Accomplished. Agent has finished.")
except Exception as e:
    print(f"\n❌ Agent encountered an error: {e}")

# Close browser after a delay
input("Press Enter to close the browser...")
browser_manager.get_driver().quit()