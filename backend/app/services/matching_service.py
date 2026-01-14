"""Matching and scoring service for resume-job matching."""

import re
from typing import List, Tuple, Dict
import uuid

from app.models.job import Job
from app.models.resume import Resume
from app.models.match import MatchResult, RecommendationType
from app.vectorstore.embeddings import embedding_service
from app.services.llm_service import llm_service
from app.services.prompts.match_explanation import SYSTEM_PROMPT, create_match_explanation_prompt
from app.core.logging import logger


class MatchingService:
    """Service for matching resumes against job requirements."""
    
    @staticmethod
    def extract_skills_from_text(text: str, skill_list: List[str]) -> List[str]:
        """
        Extract skills from text by matching against a skill list.
        
        Args:
            text: Text to search in
            skill_list: List of skills to look for
            
        Returns:
            List of found skills
        """
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_list:
            # Case-insensitive word boundary matching
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.append(skill)
        
        return found_skills
    
    @staticmethod
    def extract_years_of_experience(text: str) -> int:
        """
        Extract years of experience from resume text.
        
        Args:
            text: Resume text
            
        Returns:
            Estimated years of experience
        """
        # Common patterns for experience
        patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'experience[:\s]+(\d+)\+?\s*years?',
            r'(\d+)\+?\s*yrs?\s+(?:of\s+)?experience',
        ]
        
        max_years = 0
        for pattern in patterns:
            matches = re.findall(pattern, text.lower())
            for match in matches:
                try:
                    years = int(match)
                    max_years = max(max_years, years)
                except ValueError:
                    continue
        
        return max_years
    
    @staticmethod
    def calculate_skill_match_score(
        job: Job,
        resume_text: str
    ) -> Tuple[float, List[str]]:
        """
        Calculate skills match score.
        
        Args:
            job: Job object
            resume_text: Resume text
            
        Returns:
            Tuple of (score 0-100, missing_skills)
        """
        all_required_skills = job.required_skills
        
        if not all_required_skills:
            return 100.0, []
        
        # Extract skills from resume
        found_skills = MatchingService.extract_skills_from_text(resume_text, all_required_skills)
        missing_skills = [skill for skill in all_required_skills if skill not in found_skills]
        
        # Keyword-based score (60% weight)
        keyword_score = (len(found_skills) / len(all_required_skills)) * 100
        
        # Embedding-based similarity (40% weight)
        # Compare skill sets using embeddings
        if found_skills:
            job_skills_text = ", ".join(all_required_skills)
            resume_skills_text = ", ".join(found_skills)
            
            job_embedding = embedding_service.encode(job_skills_text)
            resume_embedding = embedding_service.encode(resume_skills_text)
            
            embedding_similarity = embedding_service.similarity(job_embedding, resume_embedding)
            embedding_score = embedding_similarity * 100
        else:
            embedding_score = 0.0
        
        # Combined score
        final_score = (keyword_score * 0.6) + (embedding_score * 0.4)
        
        logger.info(f"Skill match - Keyword: {keyword_score:.1f}, Embedding: {embedding_score:.1f}, Final: {final_score:.1f}")
        
        return final_score, missing_skills
    
    @staticmethod
    def calculate_experience_match_score(
        job: Job,
        resume_text: str
    ) -> float:
        """
        Calculate experience match score.
        
        Args:
            job: Job object
            resume_text: Resume text
            
        Returns:
            Score 0-100
        """
        required_years = job.min_experience_years
        candidate_years = MatchingService.extract_years_of_experience(resume_text)
        
        if required_years == 0:
            return 100.0
        
        if candidate_years >= required_years:
            # Exact match or over-qualified
            if candidate_years <= required_years * 1.5:
                return 100.0
            else:
                # Significantly over-qualified (might be flight risk)
                return 90.0
        else:
            # Under-qualified - penalty based on gap
            gap_ratio = candidate_years / required_years
            score = gap_ratio * 80  # Max 80 if under-qualified
            return max(0.0, score)
    
    @staticmethod
    def calculate_education_match_score(
        job: Job,
        resume_text: str
    ) -> float:
        """
        Calculate education match score.
        
        Args:
            job: Job object
            resume_text: Resume text
            
        Returns:
            Score 0-100
        """
        if not job.required_education:
            return 100.0
        
        # Education hierarchy
        education_levels = {
            "phd": 5,
            "doctorate": 5,
            "master": 4,
            "mba": 4,
            "bachelor": 3,
            "associate": 2,
            "diploma": 1,
            "high school": 0
        }
        
        # Find required level
        required_level = 0
        for edu, level in education_levels.items():
            if edu in job.required_education.lower():
                required_level = max(required_level, level)
        
        # Find candidate level
        candidate_level = 0
        resume_lower = resume_text.lower()
        for edu, level in education_levels.items():
            if edu in resume_lower:
                candidate_level = max(candidate_level, level)
        
        # Score based on level comparison
        if candidate_level >= required_level:
            base_score = 100.0
        elif candidate_level == required_level - 1:
            base_score = 70.0
        else:
            base_score = 40.0
        
        # Field relevance using embeddings
        if job.required_education and candidate_level > 0:
            job_edu_embedding = embedding_service.encode(job.required_education)
            resume_edu_embedding = embedding_service.encode(resume_text[:1000])  # First part usually has education
            
            field_similarity = embedding_service.similarity(job_edu_embedding, resume_edu_embedding)
            field_score = field_similarity * 100
            
            # Combine: 70% level match, 30% field relevance
            final_score = (base_score * 0.7) + (field_score * 0.3)
        else:
            final_score = base_score
        
        return min(100.0, final_score)
    
    @staticmethod
    def calculate_role_similarity_score(
        job: Job,
        resume_text: str
    ) -> float:
        """
        Calculate overall role similarity score.
        
        Args:
            job: Job object
            resume_text: Resume text
            
        Returns:
            Score 0-100
        """
        # Full job description vs full resume embedding similarity
        job_embedding = embedding_service.encode(job.description)
        resume_embedding = embedding_service.encode(resume_text[:3000])  # Limit to avoid token issues
        
        similarity = embedding_service.similarity(job_embedding, resume_embedding)
        score = similarity * 100
        
        return score
    
    @staticmethod
    def calculate_overall_score(
        skill_score: float,
        experience_score: float,
        education_score: float,
        role_similarity_score: float,
        weightage: Dict[str, float]
    ) -> float:
        """
        Calculate weighted overall score.
        
        Args:
            skill_score: Skills match score
            experience_score: Experience match score
            education_score: Education match score
            role_similarity_score: Role similarity score
            weightage: Weightage configuration
            
        Returns:
            Overall score 0-100
        """
        overall = (
            skill_score * weightage["skills"] +
            experience_score * weightage["experience"] +
            education_score * weightage["education"] +
            role_similarity_score * weightage["role_similarity"]
        )
        
        return round(overall, 2)
    
    @staticmethod
    def determine_recommendation(overall_score: float) -> RecommendationType:
        """
        Determine hiring recommendation based on score.
        
        Args:
            overall_score: Overall match score
            
        Returns:
            Recommendation type
        """
        if overall_score >= 75:
            return RecommendationType.STRONG_FIT
        elif overall_score >= 55:
            return RecommendationType.GOOD_FIT
        else:
            return RecommendationType.WEAK_FIT
    
    @staticmethod
    def parse_llm_response(llm_response: str) -> Tuple[str, List[str], str]:
        """
        Parse LLM response to extract strengths, missing skills, and recommendation.
        
        Args:
            llm_response: Raw LLM response
            
        Returns:
            Tuple of (strengths, missing_skills, recommendation)
        """
        # Default values
        strengths = "Strong technical background with relevant experience."
        missing_skills = []
        recommendation = "Good Fit"
        
        try:
            # Extract strengths
            strengths_match = re.search(r'STRENGTHS:\s*(.+?)(?=MISSING SKILLS:|$)', llm_response, re.DOTALL | re.IGNORECASE)
            if strengths_match:
                strengths = strengths_match.group(1).strip()
            
            # Extract missing skills
            missing_match = re.search(r'MISSING SKILLS:\s*(.+?)(?=RECOMMENDATION:|$)', llm_response, re.DOTALL | re.IGNORECASE)
            if missing_match:
                missing_text = missing_match.group(1).strip()
                if missing_text.lower() != "none":
                    missing_skills = [skill.strip() for skill in missing_text.split(',')]
            
            # Extract recommendation
            rec_match = re.search(r'RECOMMENDATION:\s*(.+?)$', llm_response, re.DOTALL | re.IGNORECASE)
            if rec_match:
                recommendation = rec_match.group(1).strip()
        
        except Exception as e:
            logger.error(f"Failed to parse LLM response: {str(e)}")
        
        return strengths, missing_skills, recommendation
    
    @staticmethod
    def match_resume_to_job(job: Job, resume: Resume) -> MatchResult:
        """
        Perform complete resume-job matching.
        
        Args:
            job: Job object
            resume: Resume object
            
        Returns:
            MatchResult object
        """
        logger.info(f"Matching resume {resume.id} to job {job.id}")
        
        # Calculate individual scores
        skill_score, keyword_missing_skills = MatchingService.calculate_skill_match_score(job, resume.extracted_text)
        experience_score = MatchingService.calculate_experience_match_score(job, resume.extracted_text)
        education_score = MatchingService.calculate_education_match_score(job, resume.extracted_text)
        role_similarity_score = MatchingService.calculate_role_similarity_score(job, resume.extracted_text)
        
        # Calculate overall score
        weightage = {
            "skills": job.weightage.skills,
            "experience": job.weightage.experience,
            "education": job.weightage.education,
            "role_similarity": job.weightage.role_similarity
        }
        
        overall_score = MatchingService.calculate_overall_score(
            skill_score,
            experience_score,
            education_score,
            role_similarity_score,
            weightage
        )
        
        # Generate LLM explanation
        try:
            user_prompt = create_match_explanation_prompt(
                job_title=job.title,
                job_description=job.description,
                required_skills=job.required_skills,
                preferred_skills=job.preferred_skills,
                min_experience=job.min_experience_years,
                required_education=job.required_education,
                resume_text=resume.extracted_text,
                skill_score=skill_score,
                experience_score=experience_score,
                education_score=education_score,
                role_similarity_score=role_similarity_score,
                overall_score=overall_score
            )
            
            llm_response = llm_service.generate(SYSTEM_PROMPT, user_prompt)
            strengths, llm_missing_skills, llm_recommendation = MatchingService.parse_llm_response(llm_response)
            
            # Combine keyword-based and LLM-based missing skills
            all_missing_skills = list(set(keyword_missing_skills + llm_missing_skills))
            
        except Exception as e:
            logger.error(f"LLM explanation generation failed: {str(e)}")
            strengths = "Strong technical background with relevant experience."
            all_missing_skills = keyword_missing_skills
            llm_recommendation = MatchingService.determine_recommendation(overall_score).value
        
        # Map LLM recommendation to enum (fallback to score-based)
        try:
            recommendation = RecommendationType(llm_recommendation)
        except ValueError:
            recommendation = MatchingService.determine_recommendation(overall_score)
        
        # Create match result
        match_result = MatchResult(
            id=f"match_{uuid.uuid4().hex[:12]}",
            resume_id=resume.id,
            job_id=job.id,
            overall_score=overall_score,
            skill_match_score=skill_score,
            experience_match_score=experience_score,
            education_match_score=education_score,
            role_similarity_score=role_similarity_score,
            missing_skills=all_missing_skills,
            strengths=strengths,
            recommendation=recommendation
        )
        
        logger.info(f"Match completed - Overall score: {overall_score:.1f}, Recommendation: {recommendation.value}")
        
        return match_result


# Global matching service instance
matching_service = MatchingService()
