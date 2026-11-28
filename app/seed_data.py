from __future__ import annotations

from .models import (
    AchievementItem,
    BulletItem,
    EducationItem,
    ExperienceRole,
    HeaderInfo,
    HeaderLink,
    LeadershipItem,
    ProjectItem,
    ResumeData,
    SectionTitles,
    SectionVisibility,
    SkillCategory,
)


def build_initial_master_resume() -> ResumeData:
    """Exact structured representation of PrakherPandey_Resume_V9-6.pdf."""
    return ResumeData(
        header=HeaderInfo(
            name="PRAKHER PANDEY",
            phone="+91 9918263799",
            email="prakherpandey01002@gmail.com",
            links=[
                HeaderLink(
                    id="lnk-linkedin",
                    label="LinkedIn",
                    url="https://www.linkedin.com/in/prakherp/",
                    enabled=True,
                ),
                HeaderLink(
                    id="lnk-github",
                    label="GitHub",
                    url="https://github.com/prakherp/",
                    enabled=True,
                ),
                HeaderLink(
                    id="lnk-leetcode",
                    label="Leetcode",
                    url="https://leetcode.com/prakherp",
                    enabled=True,
                ),
            ],
        ),
        section_titles=SectionTitles(),
        section_visibility=SectionVisibility(),
        summary=(
            "Backend Software Engineer at Nagarro building production AI systems in Python, "
            "FastAPI, LangChain, and LangGraph - from a multi-agent SDLC orchestrator "
            "(Model Context Protocol) to async data pipelines that cut processing latency by 80%. "
            "Strong foundation in REST APIs, microservices, RAG, and cloud-native development "
            "(GCP, Docker)."
        ),
        experience=[
            ExperienceRole(
                id="exp-nagarro-ase",
                company="Nagarro",
                title="Associate Software Engineer",
                date_range="Sep 2025 - Present",
                enabled=True,
                bullets=[
                    BulletItem(
                        id="exp-1-b1",
                        text="Built an **asynchronous backend data-processing pipeline** using **Python and FastAPI**, enabling parallel file processing and reducing end-to-end latency by **80%**.",
                    ),
                    BulletItem(
                        id="exp-1-b2",
                        text="Streamlined **schema validation and attribute-mapping** services using **Pydantic and regex-based validation**, reducing malformed data ingestion and improving data integrity by **30%**.",
                    ),
                    BulletItem(
                        id="exp-1-b3",
                        text="Engineered a **scalable backend service** to process high-volume records, improving data completeness from **70% to 98%** through automated imputation and batch processing.",
                    ),
                    BulletItem(
                        id="exp-1-b4",
                        text="Created secure REST APIs with FastAPI and JWT authentication, containerized services with Docker, and ran automated Pytest suites - raising test coverage and reducing production defects.",
                    ),
                    BulletItem(
                        id="exp-1-b5",
                        text="Built AI-powered agents using **LangChain and LangGraph**, integrated **RAG pipelines with vector databases (ChromaDB, FAISS)**, and delivered context-aware responses from internal knowledge bases - improving response relevance and cutting average query-resolution time by **40%**.",
                    ),
                    BulletItem(
                        id="exp-1-b6",
                        text="Architected multi-agent orchestration and browser-automation systems (**LangGraph Supervisor, Model Context Protocol (MCP), Playwright**) that plan and execute SDLC workflows across **GitHub, Jira, and Confluence** and self-heal reusable QA/configuration test scripts - cutting manual effort by up to **55%** and regression-cycle time by **35%**.",
                    ),
                    BulletItem(
                        id="exp-1-b7",
                        text="Built a Generative-AI analytics agent that transforms payroll and overtime data into natural-language insights and recommendations for supervisors, cutting manual reporting effort by **50%**.",
                    ),
                ],
            ),
            ExperienceRole(
                id="exp-nagarro-trainee",
                company="",
                title="Associate Software Engineer Trainee",
                date_range="Jun 2025 - Sep 2025",
                enabled=True,
                bullets=[
                    BulletItem(
                        id="exp-2-b1",
                        text="Designed a **role-based authentication** and **authorization** system and structured **exception handling**, **validation**, and **logging** - improving platform security and reliability, cutting unauthorized access attempts by **40%** and runtime errors by **35%**.",
                    ),
                    BulletItem(
                        id="exp-2-b2",
                        text="Built owner dashboards for menu management, order processing, and analytics alongside a two-way feedback and rating system — reducing manual processing effort by **50%** and improving customer satisfaction scores by **20%.**",
                    ),
                ],
            ),
        ],
        skills=[
            SkillCategory(id="sk-1", category="Programming Languages", items="C++, Python, JavaScript"),
            SkillCategory(id="sk-2", category="Backend Technologies", items="Node.js, Express.js, Flask, FastAPI, REST APIs, Microservices"),
            SkillCategory(id="sk-3", category="Frontend", items="React.js, HTML, CSS"),
            SkillCategory(id="sk-4", category="Databases", items="SQL, MongoDB, NoSQL, PostgreSQL, Vector Databases (ChromaDB, FAISS)"),
            SkillCategory(id="sk-5", category="Cloud", items="Google Cloud Platform (GCP), Amazon Web Services (AWS)"),
            SkillCategory(id="sk-6", category="Tools", items="Git, GitHub, VS Code, Google Workspace, Docker, Kubernetes, Pytest, Playwright, GitHub Actions (CI/CD), SonarQube"),
            SkillCategory(id="sk-7", category="Concepts", items="Data Structures & Algorithms, Object-Oriented Programming, System Design"),
            SkillCategory(id="sk-8", category="AI & Machine Learning", items="Deep Learning, Machine Learning, Natural Language Processing, RAG (Retrieval-Augmented Generation), LangChain, LangGraph, Multi-Agent Orchestration, Model Context Protocol (MCP), LLM Integration (OpenAI, Google Gemini, Groq)"),
        ],
        projects=[
            ProjectItem(
                id="proj-sangrakshak",
                title="SangRakShak",
                link_label="Github",
                link_url="https://github.com/prakherp/sangRakShak",
                date_range="Jul 2024 - Aug 2024",
                enabled=True,
                bullets=[
                    BulletItem(
                        id="proj-1-b1",
                        text="Architected Sangrakshak, a MERN Stack **chatbot** providing **legal guidance** to Indian women on issues like domestic violence and harassment.",
                    ),
                    BulletItem(
                        id="proj-1-b2",
                        text="Engineered and deployed a **custom RAG (Retrieval-Augmented Generation) API** model using **Flask**, enhancing chatbot accuracy with a knowledge base of **950+ real-world scenarios**.",
                    ),
                    BulletItem(
                        id="proj-1-b3",
                        text="Assembled backend infrastructure and integrated **MongoDB, Google OAuth**, and email verification using **Passport**, ensuring a secure and scalable platform.",
                    ),
                ],
            ),
            ProjectItem(
                id="proj-dwaef",
                title="DWAEF: Deep Weighted Average Ensemble Framework",
                link_label="Paper",
                link_url="https://datasciencehub.net/system/files/ds-paper-755.pdf",
                date_range="Aug 2023",
                enabled=True,
                bullets=[
                    BulletItem(
                        id="proj-2-b1",
                        text="Developed the DWAEF Framework, integrating **Graph Neural Networks, BERT-based** metaphor detection, and **fuzzy logic**, achieving **92.01%** accuracy in online text classification.",
                    ),
                    BulletItem(
                        id="proj-2-b2",
                        text="Refined sarcasm detection models by enhancing interpretation of similes and metaphors, boosting precision to **92.98%**, recall to **89.59%**, and F1-score to **91.62%**.",
                    ),
                ],
            ),
        ],
        education=[
            EducationItem(
                id="edu-mca",
                institution="University School Of Information, Communication and Technology",
                date_range="Aug 2023 - Jun 2025",
                degree="Master of Computer Applications (MCA)",
                gpa="(GPA: 8.77)",
                location="Delhi, India",
                enabled=True,
            ),
            EducationItem(
                id="edu-bsc",
                institution="Keshav Mahavidyalaya, University of Delhi",
                date_range="Oct 2020 - May 2023",
                degree="Bachelor’s of Science (Hons), Computer Science",
                gpa="(GPA: 9.48)",
                location="Delhi, India",
                enabled=True,
            ),
        ],
        achievements=[
            AchievementItem(id="ach-1", text="**Knight on LeetCode (Top 5% globally)**"),
            AchievementItem(id="ach-2", text="**Ranked 964/34,000+ in LeetCode Bi-Weekly Contest 163**"),
            AchievementItem(id="ach-3", text="**Ranked 120/18,500+ in CodeChef Starters 112 contest**"),
            AchievementItem(id="ach-4", text="**Ranked 567 in NIMCET:**National-level entrance examination for MCA programs"),
            AchievementItem(id="ach-5", text="**Foundation Level in Data Science and Programming:**IIT, Madras"),
            AchievementItem(id="ach-6", text="**Advanced Level in Programming and Application Development:**IIT, Madras"),
            AchievementItem(id="ach-7", text="**Advanced Level in Machine Learning and Data Science:**IIT, Madras"),
        ],
        leadership=[
            LeadershipItem(
                id="lead-1",
                organization="USICT",
                role="Placement Coordinator",
                date_range="Nov 2023 - Jun 2025",
                enabled=True,
                bullets=[
                    BulletItem(
                        id="lead-1-b1",
                        text="Served as a core member, **building partnerships** with multiple companies and **coordinating placement activities** for **250+** students.",
                    ),
                ],
            ),
            LeadershipItem(
                id="lead-2",
                organization="Google Developer Students Club (USICT)",
                role="AI/ML Lead",
                date_range="Nov 2023 - Jun 2025",
                enabled=True,
                bullets=[
                    BulletItem(
                        id="lead-2-b1",
                        text="Led technical initiatives related to AI/ML, **organizing and managing projects** focused on **machine learning models**, **NLP**, and AI-based solutions.",
                    ),
                ],
            ),
            LeadershipItem(
                id="lead-3",
                organization="Annual Cultural Fest - Keshav Mahavidyalaya",
                role="Technical Head",
                date_range="Feb 2023 - Apr 2023",
                enabled=True,
                bullets=[
                    BulletItem(
                        id="lead-3-b1",
                        text="**Spearheaded** a team of **8** individuals, overseeing the development and maintenance of a streamlined website.",
                    ),
                ],
            ),
        ],
    )

