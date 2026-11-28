from __future__ import annotations

import re
from collections import Counter
from typing import Dict, List, Tuple

from .models import AtsCheckResponse, KeywordMatch, ResumeData

_STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "else", "for", "of", "to", "in",
    "on", "at", "by", "with", "from", "as", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would", "should", "can",
    "could", "may", "might", "must", "we", "you", "they", "our", "your", "their", "this",
    "that", "these", "those", "it", "its", "into", "about", "over", "under", "across",
    "within", "through", "such", "more", "most", "other", "all", "any", "each", "both",
    "who", "what", "when", "where", "why", "how", "years", "year", "experience", "work",
    "working", "team", "teams", "role", "position", "job", "company", "strong", "good",
    "great", "ability", "skills", "skill", "required", "preferred", "plus", "using",
    "build", "building", "design", "develop", "developing", "development", "engineering",
    "engineer", "software", "solutions", "system", "systems", "applications", "application",
    "looking", "candidate", "ideal", "responsibilities", "requirements", "qualifications",
    "degree", "bachelor", "master", "computer", "science", "related", "field", "knowledge",
    "understanding", "hands", "etc", "including", "collaborate", "well", "high", "new",
}

_KNOWN_PHRASES = [
    "python", "fastapi", "flask", "django", "node.js", "express.js", "react", "react.js",
    "typescript", "javascript", "c++", "java", "go", "golang", "rust", "sql", "nosql",
    "postgresql", "postgres", "mongodb", "redis", "kafka", "rabbitmq", "celery",
    "rest api", "rest apis", "restful", "graphql", "grpc", "microservices", "distributed systems",
    "system design", "data structures", "algorithms", "object-oriented", "oop",
    "docker", "kubernetes", "ci/cd", "github actions", "terraform", "linux",
    "aws", "gcp", "google cloud", "azure", "cloud-native",
    "langchain", "langgraph", "rag", "retrieval-augmented generation", "vector database",
    "vector databases", "chromadb", "faiss", "pinecone", "qdrant", "pgvector",
    "mcp", "model context protocol", "multi-agent", "llm", "llms", "generative ai", "gen ai",
    "openai", "gemini", "pydantic", "pytest", "playwright", "sonarqube", "git", "github",
    "jwt", "oauth", "authentication", "authorization", "rbac", "asyncio", "async",
    "nlp", "natural language processing", "machine learning", "deep learning", "bert",
    "pytorch", "tensorflow", "scikit-learn", "pandas", "numpy", "data pipelines",
    "etl", "agile", "scrum", "jira", "confluence", "sdlc",
]


def _strip_bold(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"\1", text or "")


def _collect_section_texts(resume: ResumeData) -> Dict[str, str]:
    sections: Dict[str, str] = {}
    if resume.section_visibility.summary:
        sections["Summary"] = _strip_bold(resume.summary)
    if resume.section_visibility.experience:
        exp_lines = []
        for role in resume.experience:
            if not role.enabled:
                continue
            exp_lines.append(f"{role.company} {role.title}")
            for b in role.bullets:
                if b.enabled:
                    exp_lines.append(_strip_bold(b.text))
        sections["Experience"] = "\n".join(exp_lines)
    if resume.section_visibility.skills:
        skill_lines = [
            f"{s.category}: {_strip_bold(s.items)}"
            for s in resume.skills
            if s.enabled
        ]
        sections["Skills"] = "\n".join(skill_lines)
    if resume.section_visibility.projects:
        proj_lines = []
        for p in resume.projects:
            if not p.enabled:
                continue
            proj_lines.append(p.title)
            for b in p.bullets:
                if b.enabled:
                    proj_lines.append(_strip_bold(b.text))
        sections["Projects"] = "\n".join(proj_lines)
    if resume.section_visibility.education:
        edu_lines = [
            f"{e.institution} {e.degree} {e.gpa}"
            for e in resume.education
            if e.enabled
        ]
        sections["Education"] = "\n".join(edu_lines)
    if resume.section_visibility.achievements:
        sections["Achievements"] = "\n".join(
            _strip_bold(a.text) for a in resume.achievements if a.enabled
        )
    if resume.section_visibility.leadership:
        lead_lines = []
        for l in resume.leadership:
            if not l.enabled:
                continue
            lead_lines.append(f"{l.organization} {l.role}")
            for b in l.bullets:
                if b.enabled:
                    lead_lines.append(_strip_bold(b.text))
        sections["Leadership"] = "\n".join(lead_lines)
    return sections


def _count_phrase(text: str, phrase: str) -> int:
    escaped = re.escape(phrase)
    # Use relaxed boundaries for terms containing symbols like C++, CI/CD, Node.js
    if re.search(r"[^a-zA-Z0-9\s]", phrase):
        pattern = rf"(?<![a-zA-Z0-9]){escaped}(?![a-zA-Z0-9])"
    else:
        pattern = rf"\b{escaped}\b"
    return len(re.findall(pattern, text, flags=re.IGNORECASE))


def _extract_jd_keywords(jd: str) -> List[Tuple[str, int]]:
    jd_lower = jd.lower()
    found: Dict[str, int] = {}

    # 1. Exact known technical phrases & acronyms
    for phrase in _KNOWN_PHRASES:
        cnt = _count_phrase(jd_lower, phrase)
        if cnt > 0:
            found[phrase] = cnt

    # 2. Capitalized/mixed-case tech tokens & acronyms from original JD (e.g., GraphQL, Kafka, K8s)
    raw_tokens = re.findall(r"\b[A-Za-z][A-Za-z0-9.+#/-]{1,24}\b", jd)
    token_counts: Counter[str] = Counter()
    for tok in raw_tokens:
        clean = tok.strip(".,;:/()[]{}")
        low = clean.lower()
        if len(low) < 2 or low in _STOPWORDS or low.isdigit():
            continue
        # Prioritize terms with digits/symbols, uppercase acronyms, or repeated words
        is_special = bool(re.search(r"[+#./]|[A-Z]{2,}|[a-z][A-Z]", clean))
        if is_special or low not in found:
            token_counts[low] += 1

    for tok, cnt in token_counts.most_common(35):
        if tok in found:
            continue
        if cnt >= 2 or re.search(r"[+#./]", tok):
            found[tok] = cnt

    # Sort by JD frequency descending, then alphabetically
    ordered = sorted(found.items(), key=lambda kv: (-kv[1], kv[0]))
    return ordered[:30]


def run_ats_lint_warnings(resume: ResumeData) -> List[str]:
    warnings: List[str] = []

    def _check_text(label: str, text: str) -> None:
        if text.count("**") % 2 != 0:
            warnings.append(f"{label}: Unclosed **bold** marker detected.")
        if re.search(r":[A-Za-z]", text) and not re.search(r"https?:", text):
            warnings.append(f"{label}: Missing space after colon (e.g. ':Word').")
        if not text.strip():
            warnings.append(f"{label}: Enabled item is empty.")

    if resume.section_visibility.summary:
        _check_text("Summary", resume.summary)

    for role in resume.experience:
        if not role.enabled:
            continue
        for idx, b in enumerate(role.bullets, start=1):
            if b.enabled:
                _check_text(f"{role.title} bullet #{idx}", b.text)

    for idx, ach in enumerate(resume.achievements, start=1):
        if ach.enabled:
            _check_text(f"Achievement #{idx}", ach.text)

    if resume.section_titles.summary != resume.section_titles.summary.upper():
        warnings.append(
            f"Section title '{resume.section_titles.summary}' uses mixed case while other headers are UPPERCASE (optional consistency fix)."
        )

    return warnings


def evaluate_ats(resume: ResumeData, job_description: str, ats_text: str = "") -> AtsCheckResponse:
    sections = _collect_section_texts(resume)
    full_text = ats_text.strip() if ats_text.strip() else "\n".join(sections.values())

    warnings = run_ats_lint_warnings(resume)

    if not job_description.strip():
        return AtsCheckResponse(
            match_score=100.0,
            matched_count=0,
            total_keywords=0,
            keywords=[],
            warnings=warnings,
            ats_text=full_text,
        )

    jd_keywords = _extract_jd_keywords(job_description)
    matches: List[KeywordMatch] = []
    matched_count = 0

    for kw, jd_cnt in jd_keywords:
        total_resume_cnt = _count_phrase(full_text, kw)
        locs = [sec for sec, sec_txt in sections.items() if _count_phrase(sec_txt, kw) > 0]
        is_matched = total_resume_cnt > 0
        if is_matched:
            matched_count += 1
        matches.append(
            KeywordMatch(
                keyword=kw,
                jd_count=jd_cnt,
                resume_count=total_resume_cnt,
                matched=is_matched,
                locations=locs,
            )
        )

    total_kw = len(matches)
    score = round((matched_count / total_kw) * 100.0, 1) if total_kw > 0 else 100.0

    # Sort missing keywords first or matched first? Show missing first so user sees gaps immediately
    matches.sort(key=lambda m: (m.matched, -m.jd_count, m.keyword))

    return AtsCheckResponse(
        match_score=score,
        matched_count=matched_count,
        total_keywords=total_kw,
        keywords=matches,
        warnings=warnings,
        ats_text=full_text,
    )

