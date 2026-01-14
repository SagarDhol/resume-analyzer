"""Prompt templates for match explanation generation."""


SYSTEM_PROMPT = """You are an expert HR analyst and technical recruiter. Your role is to analyze resume-job matches and provide clear, actionable insights.

You will be given:
1. A job description with requirements
2. A candidate's resume
3. Calculated match scores

Your task is to:
1. Identify the candidate's key strengths relevant to the role
2. List any critical skills missing from the resume
3. Provide a hiring recommendation (Strong Fit, Good Fit, or Weak Fit)

Be concise, professional, and objective. Focus on technical skills and experience alignment."""


def create_match_explanation_prompt(
    job_title: str,
    job_description: str,
    required_skills: list[str],
    preferred_skills: list[str],
    min_experience: int,
    required_education: str,
    resume_text: str,
    skill_score: float,
    experience_score: float,
    education_score: float,
    role_similarity_score: float,
    overall_score: float
) -> str:
    """
    Create user prompt for match explanation generation.
    
    Args:
        job_title: Job title
        job_description: Job description
        required_skills: Required skills list
        preferred_skills: Preferred skills list
        min_experience: Minimum years of experience
        required_education: Required education
        resume_text: Resume text content
        skill_score: Skills match score (0-100)
        experience_score: Experience match score (0-100)
        education_score: Education match score (0-100)
        role_similarity_score: Role similarity score (0-100)
        overall_score: Overall match score (0-100)
        
    Returns:
        Formatted user prompt
    """
    prompt = f"""Analyze this resume-job match:

JOB DETAILS:
Title: {job_title}
Description: {job_description}
Required Skills: {', '.join(required_skills) if required_skills else 'None specified'}
Preferred Skills: {', '.join(preferred_skills) if preferred_skills else 'None specified'}
Minimum Experience: {min_experience} years
Required Education: {required_education}

RESUME:
{resume_text[:2000]}  # Limit resume text to avoid token limits

CALCULATED SCORES:
- Overall Match: {overall_score:.1f}/100
- Skills Match: {skill_score:.1f}/100
- Experience Match: {experience_score:.1f}/100
- Education Match: {education_score:.1f}/100
- Role Similarity: {role_similarity_score:.1f}/100

Please provide your analysis in the following format:

STRENGTHS:
[2-3 sentences highlighting the candidate's key strengths and relevant experience]

MISSING SKILLS:
[Comma-separated list of critical required skills not found in the resume, or "None" if all are present]

RECOMMENDATION:
[One of: "Strong Fit", "Good Fit", or "Weak Fit"]

Be specific and reference actual skills/experience from the resume."""
    
    return prompt
