from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import Response
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Union
import uuid
from datetime import datetime, timezone
from weasyprint import HTML, CSS
from io import BytesIO

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# CV Models
class PersonalInfo(BaseModel):
    full_name: str
    email: str
    phone: str
    address: Optional[str] = ""
    summary: Optional[str] = ""

class WorkExperience(BaseModel):
    company: str
    position: str
    start_date: str
    end_date: str
    description: Optional[str] = ""

class Education(BaseModel):
    school: str
    degree: str
    field: str
    start_date: str
    end_date: str

class Skill(BaseModel):
    category: str
    items: Union[str, List[str]]

class Project(BaseModel):
    name: str
    description: str
    technologies: Optional[str] = ""

class Certificate(BaseModel):
    name: str
    issuer: str
    date: str

class Language(BaseModel):
    language: str
    level: str

class CVData(BaseModel):
    personal_info: PersonalInfo
    work_experience: List[WorkExperience] = []
    education: List[Education] = []
    skills: List[Skill] = []
    projects: List[Project] = []
    certificates: List[Certificate] = []
    languages: List[Language] = []

def generate_cv_html(cv_data: CVData) -> str:
    """Generate ATS-friendly HTML for CV"""
    html = f"""
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>CV - {cv_data.personal_info.full_name}</title>
        <style>
            @page {{
                size: A4;
                margin: 2cm;
            }}
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: 'Arial', sans-serif;
                font-size: 10pt;
                line-height: 1.5;
                color: #1f2937;
            }}
            .container {{
                max-width: 210mm;
                margin: 0 auto;
            }}
            .header {{
                margin-bottom: 20px;
                border-bottom: 2px solid #2563eb;
                padding-bottom: 15px;
            }}
            .header h1 {{
                font-size: 24pt;
                color: #0f172a;
                margin-bottom: 8px;
            }}
            .contact-info {{
                font-size: 9pt;
                color: #475569;
            }}
            .contact-info span {{
                margin-right: 15px;
            }}
            .summary {{
                margin: 15px 0;
                padding: 12px;
                background-color: #f8fafc;
                border-left: 3px solid #2563eb;
                font-size: 9.5pt;
            }}
            .section {{
                margin-top: 20px;
            }}
            .section-title {{
                font-size: 14pt;
                color: #0f172a;
                font-weight: bold;
                margin-bottom: 10px;
                padding-bottom: 5px;
                border-bottom: 1px solid #e2e8f0;
            }}
            .entry {{
                margin-bottom: 12px;
            }}
            .entry-header {{
                display: flex;
                justify-content: space-between;
                margin-bottom: 4px;
            }}
            .entry-title {{
                font-weight: bold;
                font-size: 10.5pt;
                color: #0f172a;
            }}
            .entry-subtitle {{
                font-size: 9.5pt;
                color: #475569;
                margin-bottom: 4px;
            }}
            .entry-date {{
                font-size: 9pt;
                color: #64748b;
                font-style: italic;
            }}
            .entry-description {{
                font-size: 9.5pt;
                color: #334155;
                margin-top: 4px;
            }}
            .skills-grid {{
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 10px;
            }}
            .skill-category {{
                margin-bottom: 8px;
            }}
            .skill-category-title {{
                font-weight: bold;
                color: #0f172a;
                margin-bottom: 3px;
            }}
            .skill-items {{
                font-size: 9.5pt;
                color: #475569;
            }}
            .languages-list {{
                display: flex;
                flex-wrap: wrap;
                gap: 15px;
            }}
            .language-item {{
                font-size: 9.5pt;
            }}
            .language-name {{
                font-weight: bold;
                color: #0f172a;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>{cv_data.personal_info.full_name}</h1>
                <div class="contact-info">
                    <span>✉ {cv_data.personal_info.email}</span>
                    <span>☎ {cv_data.personal_info.phone}</span>
                    {f'<span>📍 {cv_data.personal_info.address}</span>' if cv_data.personal_info.address else ''}
                </div>
            </div>
            
            {f'<div class="summary">{cv_data.personal_info.summary}</div>' if cv_data.personal_info.summary else ''}
    """
    
    # Work Experience
    if cv_data.work_experience:
        html += """
            <div class="section">
                <div class="section-title">İŞ DENEYİMİ</div>
        """
        for exp in cv_data.work_experience:
            html += f"""
                <div class="entry">
                    <div class="entry-header">
                        <div class="entry-title">{exp.position}</div>
                        <div class="entry-date">{exp.start_date} - {exp.end_date}</div>
                    </div>
                    <div class="entry-subtitle">{exp.company}</div>
                    {f'<div class="entry-description">{exp.description}</div>' if exp.description else ''}
                </div>
            """
        html += "</div>"
    
    # Education
    if cv_data.education:
        html += """
            <div class="section">
                <div class="section-title">EĞİTİM</div>
        """
        for edu in cv_data.education:
            html += f"""
                <div class="entry">
                    <div class="entry-header">
                        <div class="entry-title">{edu.school}</div>
                        <div class="entry-date">{edu.start_date} - {edu.end_date}</div>
                    </div>
                    <div class="entry-subtitle">{edu.degree} - {edu.field}</div>
                </div>
            """
        html += "</div>"
    
    # Skills
    if cv_data.skills:
        html += """
            <div class="section">
                <div class="section-title">YETENEKLER</div>
                <div class="skills-grid">
        """
        for skill in cv_data.skills:
            # Handle both string and list formats
            if isinstance(skill.items, str):
                skills_text = skill.items
            else:
                skills_text = ", ".join(skill.items)
            html += f"""
                    <div class="skill-category">
                        <div class="skill-category-title">{skill.category}:</div>
                        <div class="skill-items">{skills_text}</div>
                    </div>
            """
        html += "</div></div>"
    
    # Projects
    if cv_data.projects:
        html += """
            <div class="section">
                <div class="section-title">PROJELER</div>
        """
        for project in cv_data.projects:
            html += f"""
                <div class="entry">
                    <div class="entry-title">{project.name}</div>
                    <div class="entry-description">{project.description}</div>
                    {f'<div class="entry-subtitle">Teknolojiler: {project.technologies}</div>' if project.technologies else ''}
                </div>
            """
        html += "</div>"
    
    # Certificates
    if cv_data.certificates:
        html += """
            <div class="section">
                <div class="section-title">SERTİFİKALAR</div>
        """
        for cert in cv_data.certificates:
            html += f"""
                <div class="entry">
                    <div class="entry-title">{cert.name}</div>
                    <div class="entry-subtitle">{cert.issuer} - {cert.date}</div>
                </div>
            """
        html += "</div>"
    
    # Languages
    if cv_data.languages:
        html += """
            <div class="section">
                <div class="section-title">DİLLER</div>
                <div class="languages-list">
        """
        for lang in cv_data.languages:
            html += f"""
                    <div class="language-item">
                        <span class="language-name">{lang.language}:</span> {lang.level}
                    </div>
            """
        html += "</div></div>"
    
    html += """
        </div>
    </body>
    </html>
    """
    
    return html

@api_router.get("/")
async def root():
    return {"message": "CV Builder API"}

@api_router.post("/generate-pdf")
async def generate_pdf(cv_data: CVData):
    """Generate PDF from CV data"""
    try:
        # Generate HTML
        html_content = generate_cv_html(cv_data)
        
        # Convert to PDF with proper encoding
        pdf_file = BytesIO()
        HTML(string=html_content, encoding='utf-8').write_pdf(pdf_file)
        pdf_file.seek(0)
        
        # Create safe filename for Turkish characters
        safe_filename = cv_data.personal_info.full_name.replace(' ', '_')
        # Remove or replace Turkish characters that might cause issues
        safe_filename = safe_filename.encode('ascii', 'ignore').decode('ascii')
        if not safe_filename:
            safe_filename = "cv"
        
        # Return PDF as response
        return Response(
            content=pdf_file.read(),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={safe_filename}.pdf"
            }
        )
    except Exception as e:
        logger.error(f"Error generating PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PDF oluşturulurken hata: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()