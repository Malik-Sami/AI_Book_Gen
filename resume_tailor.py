from google import genai
from fpdf import FPDF
import PyPDF2
from dotenv import load_dotenv


load_dotenv()

CV_PATH = 'Resume_tailor/Resume_Sami.pdf'

def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file."""
    with open(CV_PATH, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text

def tailor_resume_to_job(resume_text, job_description):
    """Use Google GenAI to tailor the resume to the job description."""
    prompt = f"""
        Role & Objective: Act as an expert Resume Writer and ATS Optimization Specialist with 10+ years of experience in HR and recruiting. Your goal is to tailor my current resume to the specific Job Description (JD) provided below to ensure it achieves an ATS match rate (score) of above 85%.

        Inputs:

        Job Description: {job_description}

        Current Resume: {resume_text}

        Instructions:

        Step 1: Keyword Extraction & Analysis

        Analyze the Job Description and extract the top 15 "Hard Skills," "Soft Skills," and industry-specific terminology (keywords) that are critical for this role.

        Identify the top 3 core responsibilities or "pain points" the company is trying to solve.

        Step 2: Strategic Tailoring (The Rewrite)

        Skills Section: Rewrite my "Skills" section. Remove irrelevant skills and replace them with the exact matching keywords found in Step 1. Ensure they are categorized logically.

        Experience Section: Rewrite the bullet points for my relevant roles.

        Context: Adjust the phrasing to mirror the language used in the JD (e.g., if JD says "Client Success," change "Customer Service" to "Client Success").

        Integration: Naturally weave the high-priority keywords from Step 1 into these bullet points.

        Impact: Use the "Action Verb + Task + Result" format. Where possible, suggest places where I should add metrics (e.g., "[Insert percent increase here]").

        Additions: If a core responsibility in the JD is missing from my resume but fits my general profile, draft a new bullet point that addresses it.

        Output Format (Strictly Split into Two Parts):

        PART 1: STRATEGY & CHANGE LOG (For my review)

        Top Keywords Found: List the top 10-15 keywords you extracted from the JD.

        Summary of Changes: Briefly explain why you made specific changes (e.g., "Changed 'Customer Service' to 'Client Success Management' to match JD terminology").

        Missing Skills: Note if there are any critical skills in the JD that are completely missing from my resume.

        PART 2: THE FINAL RESUME (Clean Copy)

        Provide the full text of the tailored resume.

        DO NOT include any comments, notes, or explanations in this section.

        Use clean Markdown formatting (Headers as H1/H2, clear bullet points) so I can copy-paste this directly into a Word Doc or LaTeX editor to save as a PDF.
        """
    
    response = genai.generate_text(
        model="gemini-pro",
        prompt=prompt,
        max_output_tokens=1024
    )
    
    return response.text

def save_to_pdf(ai_output):
        """Parses the AI output and saves the resume part to PDF"""
        
        # Split the output based on the user's prompt structure
        if "PART 2: THE FINAL RESUME" in ai_output:
            parts = ai_output.split("PART 2: THE FINAL RESUME")
            analysis_text = parts[0]
            resume_text = parts[1]
        else:
            # Fallback if AI didn't format perfectly
            analysis_text = "Could not split analysis."
            resume_text = ai_output

        # Save Analysis to Text File
        with open("resume_analysis.txt", "w", encoding="utf-8") as f:
            f.write(analysis_text)
        print("\n📄 Strategy & Analysis saved to 'resume_analysis.txt'")

        # Save Resume to PDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Arial", size=11)
        
        # FPDF doesn't handle standard utf-8 characters like bullets easily
        # replacing common markdown characters for cleaner PDF
        clean_text = resume_text.replace("•", "-").encode('latin-1', 'replace').decode('latin-1')
        
        pdf.multi_cell(0, 10, clean_text)
        
        filename = "Tailored_Resume.pdf"
        pdf.output(filename)
        print(f"✅ Final Resume saved to '{filename}'")


if __name__ == "__main__":
    current_resume_text = extract_text_from_pdf(CV_PATH)
    job_description = input("Enter the job description you want to tailor your resume for:\n")
    ai_output = tailor_resume_to_job(current_resume_text, job_description)
    save_to_pdf(ai_output)