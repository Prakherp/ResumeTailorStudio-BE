from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class HeaderLink(BaseModel):
    id: str
    label: str
    url: str
    enabled: bool = True


class HeaderInfo(BaseModel):
    name: str
    phone: str
    email: str
    links: List[HeaderLink] = Field(default_factory=list)


class BulletItem(BaseModel):
    id: str
    text: str
    enabled: bool = True


class ExperienceRole(BaseModel):
    id: str
    company: str = ""
    title: str
    date_range: str
    enabled: bool = True
    bullets: List[BulletItem] = Field(default_factory=list)


class SkillCategory(BaseModel):
    id: str
    category: str
    items: str
    enabled: bool = True


class ProjectItem(BaseModel):
    id: str
    title: str
    link_label: str = ""
    link_url: str = ""
    date_range: str
    enabled: bool = True
    bullets: List[BulletItem] = Field(default_factory=list)


class EducationItem(BaseModel):
    id: str
    institution: str
    date_range: str
    degree: str
    gpa: str = ""
    location: str = ""
    enabled: bool = True


class AchievementItem(BaseModel):
    id: str
    text: str
    enabled: bool = True


class LeadershipItem(BaseModel):
    id: str
    organization: str
    role: str
    date_range: str
    enabled: bool = True
    bullets: List[BulletItem] = Field(default_factory=list)


class SectionVisibility(BaseModel):
    summary: bool = True
    experience: bool = True
    skills: bool = True
    projects: bool = True
    education: bool = True
    achievements: bool = True
    leadership: bool = True


class SectionTitles(BaseModel):
    summary: str = "Summary"
    experience: str = "EXPERIENCE"
    skills: str = "TECHNICAL SKILLS"
    projects: str = "PROJECTS & PUBLICATIONS"
    education: str = "EDUCATION"
    achievements: str = "ACHIEVEMENTS & CERTIFICATIONS"
    leadership: str = "LEADERSHIP EXPERIENCE"


class ResumeData(BaseModel):
    header: HeaderInfo
    section_titles: SectionTitles = Field(default_factory=SectionTitles)
    section_visibility: SectionVisibility = Field(default_factory=SectionVisibility)
    summary: str
    experience: List[ExperienceRole] = Field(default_factory=list)
    skills: List[SkillCategory] = Field(default_factory=list)
    projects: List[ProjectItem] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    achievements: List[AchievementItem] = Field(default_factory=list)
    leadership: List[LeadershipItem] = Field(default_factory=list)


class VariantCreateRequest(BaseModel):
    name: str
    company: str = ""
    role: str = ""
    job_description: str = ""
    resume: Optional[ResumeData] = None


class VariantUpdateRequest(BaseModel):
    name: Optional[str] = None
    company: Optional[str] = None
    role: Optional[str] = None
    job_description: Optional[str] = None
    resume: Optional[ResumeData] = None


class VariantDocument(BaseModel):
    id: str
    name: str
    company: str = ""
    role: str = ""
    job_description: str = ""
    updated_at: str
    resume: ResumeData


class VariantSummary(BaseModel):
    id: str
    name: str
    company: str = ""
    role: str = ""
    updated_at: str


class PdfMetrics(BaseModel):
    page_count: int
    fits_one_page: bool
    page_width_pt: float
    page_height_pt: float
    content_bottom_pt: float
    usable_height_pt: float
    fill_percentage: float
    remaining_pt: float
    remaining_lines_approx: float
    overflow_pt: float
    links_found: List[str] = Field(default_factory=list)
    ats_text: str = ""


class RenderPdfResponse(BaseModel):
    metrics: PdfMetrics
    pdf_base64: str


class AtsCheckRequest(BaseModel):
    resume: ResumeData
    job_description: str = ""


class KeywordMatch(BaseModel):
    keyword: str
    jd_count: int
    resume_count: int
    matched: bool
    locations: List[str] = Field(default_factory=list)


class AtsCheckResponse(BaseModel):
    match_score: float
    matched_count: int
    total_keywords: int
    keywords: List[KeywordMatch] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    ats_text: str = ""

