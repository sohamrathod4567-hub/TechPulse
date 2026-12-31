"""
Pydantic Schemas for TechPulse API.

Provides data transfer objects (DTOs) and response models for API endpoints,
with support for serializing SQLAlchemy ORM instances.
"""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class JobResponse(BaseModel):
    """
    Schema representing a job listing in API responses.

    Configured with `from_attributes=True` for seamless serialization
    from SQLAlchemy Job ORM objects.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    id: int = Field(..., description="Unique surrogate primary key identifier")
    slug: str = Field(..., description="Unique URL-friendly job slug")
    title: str = Field(..., description="Job designation or title")
    company_name: str = Field(..., description="Name of the hiring organization")
    description: str = Field(..., description="Full text description of the job")
    location: Optional[str] = Field(None, description="City or geographic location (None for remote)")
    remote: bool = Field(False, description="Whether the position is fully remote")
    url: str = Field(..., description="Direct URL to original job posting")
    tags: List[str] = Field(default_factory=list, description="Skill and industry tags")
    job_types: List[str] = Field(default_factory=list, description="Employment types (e.g. Full-time, Freelance)")
    created_at: Optional[datetime] = Field(None, description="Original publication timestamp")
    inserted_at: datetime = Field(..., description="Record insertion timestamp")
    updated_at: datetime = Field(..., description="Record last modification timestamp")


class JobListResponse(BaseModel):
    """
    Paginated response schema for job listings.

    Attributes:
        total: Total number of matching records in the database.
        jobs: List of paginated JobResponse items for the current page.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total: int = Field(..., description="Total number of jobs in database")
    jobs: List[JobResponse] = Field(..., description="Paginated list of job postings")


class AnalyticsOverviewResponse(BaseModel):
    """
    Schema representing aggregate analytics overview statistics across job listings.

    Attributes:
        total_jobs: Total number of jobs in the database.
        remote_jobs: Number of jobs where remote is true.
        non_remote_jobs: Number of jobs where remote is false.
        jobs_with_location: Number of jobs with a non-null, non-empty location.
        unique_companies: Number of distinct hiring companies.
        unique_locations: Number of distinct non-null, non-empty locations.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total_jobs: int = Field(..., ge=0, description="Total number of jobs in database")
    remote_jobs: int = Field(..., ge=0, description="Number of fully remote jobs")
    non_remote_jobs: int = Field(..., ge=0, description="Number of on-site or hybrid non-remote jobs")
    jobs_with_location: int = Field(..., ge=0, description="Number of jobs with a non-null, non-empty location")
    unique_companies: int = Field(..., ge=0, description="Number of distinct hiring companies")
    unique_locations: int = Field(..., ge=0, description="Number of distinct non-null, non-empty locations")
    last_updated: Optional[datetime] = Field(
        None, description="When job data was last collected (None when there are no jobs)"
    )


class TitleCount(BaseModel):
    """
    Schema representing a job title and its frequency count.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    title: str = Field(..., description="Job designation or title")
    job_count: int = Field(..., ge=0, description="Number of job postings with this title")


class TopTitlesResponse(BaseModel):
    """
    Response schema for the top job titles analytics endpoint.

    Attributes:
        total_titles: Total number of distinct non-null, non-empty job titles in the database.
        titles: List of top job titles sorted by frequency descending, then title ascending.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total_titles: int = Field(..., ge=0, description="Total number of distinct non-null, non-empty job titles")
    titles: List[TitleCount] = Field(..., description="List of top job titles and their posting counts")


class CompanyCount(BaseModel):
    """
    Schema representing a hiring company and its job posting frequency count.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    company_name: str = Field(..., description="Hiring organization name")
    job_count: int = Field(..., ge=0, description="Number of job postings by this company")


class TopCompaniesResponse(BaseModel):
    """
    Response schema for the top hiring companies analytics endpoint.

    Attributes:
        total_companies: Total number of distinct valid hiring companies in the database.
        companies: List of top hiring companies sorted by frequency descending, then company_name ascending.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total_companies: int = Field(..., ge=0, description="Total number of distinct valid hiring companies")
    companies: List[CompanyCount] = Field(..., description="List of top hiring companies and their posting counts")


class LocationCount(BaseModel):
    """
    Schema representing a job location and its posting frequency count.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    location: str = Field(..., description="Normalized geographic location or city")
    job_count: int = Field(..., ge=0, description="Number of job postings in this location")


class LocationsResponse(BaseModel):
    """
    Response schema for the locations analytics endpoint.

    Attributes:
        total_locations: Total number of distinct valid normalized locations in the database.
        locations: List of locations sorted by frequency descending, then location ascending.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total_locations: int = Field(..., ge=0, description="Total number of distinct valid normalized locations")
    locations: List[LocationCount] = Field(..., description="List of normalized locations and their posting counts")


class RemoteDistributionResponse(BaseModel):
    """
    Schema representing distribution and proportions of remote vs non-remote job listings.

    Attributes:
        total_jobs: Total number of jobs in database.
        remote_jobs: Number of fully remote jobs (remote = TRUE).
        non_remote_jobs: Number of on-site or hybrid non-remote jobs (remote = FALSE).
        unspecified_jobs: Number of jobs with unspecified remote status (remote = NULL).
        remote_percentage: Percentage of remote jobs (0.0 - 100.0).
        non_remote_percentage: Percentage of non-remote jobs (0.0 - 100.0).
        unspecified_percentage: Percentage of unspecified jobs (0.0 - 100.0).
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total_jobs: int = Field(..., ge=0, description="Total number of jobs in database")
    remote_jobs: int = Field(..., ge=0, description="Number of fully remote jobs")
    non_remote_jobs: int = Field(..., ge=0, description="Number of on-site or hybrid non-remote jobs")
    unspecified_jobs: int = Field(..., ge=0, description="Number of jobs with unspecified remote status")
    remote_percentage: float = Field(..., ge=0.0, le=100.0, description="Percentage of remote jobs")
    non_remote_percentage: float = Field(..., ge=0.0, le=100.0, description="Percentage of non-remote jobs")
    unspecified_percentage: float = Field(..., ge=0.0, le=100.0, description="Percentage of unspecified remote jobs")


class SkillCount(BaseModel):
    """
    Schema representing an individual canonical skill and its job posting frequency count.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    skill: str = Field(..., description="Canonical technical skill name")
    category: str = Field(..., description="Taxonomy classification category")
    job_count: int = Field(..., ge=0, description="Number of distinct job postings requiring or mentioning this skill")


class TopSkillsResponse(BaseModel):
    """
    Response schema for the top in-demand technical skills analytics endpoint.

    Attributes:
        total_skills: Total number of distinct skills with at least one job association.
        skills: List of top skills sorted by frequency descending, then skill name ascending.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total_skills: int = Field(..., ge=0, description="Total number of distinct skills with at least one job association")
    skills: List[SkillCount] = Field(..., description="List of top skills and their job posting counts")


class SkillCategoryCount(BaseModel):
    """
    Schema representing aggregate analytics for a technical skill taxonomy category.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    category: str = Field(..., description="Taxonomy classification category name")
    skill_count: int = Field(..., ge=0, description="Distinct skills in category with at least one job association")
    total_job_associations: int = Field(..., ge=0, description="Total number of job-skill association records in category")
    unique_jobs: int = Field(..., ge=0, description="Number of distinct jobs associated with at least one skill in category")


class SkillCategoriesResponse(BaseModel):
    """
    Response schema for the skill categories analytics endpoint.

    Attributes:
        total_categories: Total number of distinct categories with at least one associated job.
        categories: List of category analytics sorted by unique_jobs descending, then category ascending.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    total_categories: int = Field(..., ge=0, description="Total number of categories with at least one job association")
    categories: List[SkillCategoryCount] = Field(..., description="List of category analytics and posting counts")


class SkillLocationCount(BaseModel):
    """
    Schema representing an individual skill frequency count within a specific geographic location.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    skill: str = Field(..., description="Canonical technical skill name")
    category: str = Field(..., description="Taxonomy classification category")
    job_count: int = Field(..., ge=0, description="Number of distinct job postings in this location requiring this skill")


class SkillsByLocationResponse(BaseModel):
    """
    Response schema for the skills by location analytics endpoint.

    Attributes:
        location: Normalized geographic location queried.
        total_skills: Total number of distinct skills associated with jobs in this location.
        skills: List of top skills ranked by job count descending, then skill name ascending.
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    location: str = Field(..., description="Normalized location string")
    total_skills: int = Field(..., ge=0, description="Total number of distinct skills associated with jobs in this location")
    skills: List[SkillLocationCount] = Field(..., description="List of top skills and their job posting counts in this location")


class ResumeTextRequest(BaseModel):
    """
    Request schema for extracting technical skills from pasted resume text.
    """

    model_config = ConfigDict(populate_by_name=True)

    text: str = Field(
        ...,
        min_length=1,
        max_length=200_000,
        description="Plain-text resume content to analyze",
    )


class ExtractedResumeSkill(BaseModel):
    """
    Schema representing a canonical skill extracted from a resume and its market demand.
    """

    model_config = ConfigDict(populate_by_name=True)

    skill: str = Field(..., description="Canonical technical skill name")
    category: str = Field(..., description="Taxonomy classification category")
    market_job_count: int = Field(
        0,
        ge=0,
        description="Number of distinct job postings requiring or mentioning this skill",
    )


class ResumeExtractionResponse(BaseModel):
    """
    Response schema for resume file and text skill extraction endpoints.
    """

    model_config = ConfigDict(populate_by_name=True)

    source: Literal["upload", "text"] = Field(
        ...,
        description="Input origin ('upload' for file upload, 'text' for pasted text)",
    )
    filename: Optional[str] = Field(
        None,
        description="Original uploaded filename (None for pasted text)",
    )
    char_count: int = Field(..., ge=0, description="Character count of normalized resume text")
    word_count: int = Field(..., ge=0, description="Word count of normalized resume text")
    total_skills_detected: int = Field(..., ge=0, description="Number of distinct canonical skills detected")
    total_taxonomy_skills: int = Field(..., ge=0, description="Total canonical skills in TechPulse taxonomy")
    taxonomy_coverage_pct: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Percentage of taxonomy skills detected in the resume",
    )
    categories_detected: int = Field(..., ge=0, description="Number of taxonomy categories represented")
    total_categories: int = Field(..., ge=0, description="Total categories in TechPulse taxonomy")
    skills: List[ExtractedResumeSkill] = Field(
        ...,
        description="Detected skills sorted by market_job_count descending, then skill name ascending",
    )
    skills_by_category: Dict[str, List[str]] = Field(
        ...,
        description="Detected skills grouped by taxonomy category in standard reporting order",
    )
    text_preview: str = Field(..., description="Truncated preview of extracted resume text")
    warnings: List[str] = Field(
        default_factory=list,
        description="Advisory warnings regarding text length or extraction results",
    )


class JobMatchRequest(BaseModel):
    """Request schema for ranking jobs against a set of skills."""

    skills: List[Annotated[str, Field(max_length=100)]] = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Canonical skill names, as returned by the resume extraction endpoints",
    )
    limit: int = Field(10, ge=1, le=50, description="Maximum number of jobs to return (1-50)")
    location: Optional[str] = Field(
        None, max_length=100, description="Case-insensitive partial match on job location"
    )
    remote: Optional[bool] = Field(None, description="Filter by remote job status (true/false)")


class JobMatch(BaseModel):
    """A job ranked by how well the given skills cover the skills it asks for."""

    id: int = Field(..., description="Job identifier")
    title: str = Field(..., description="Job title")
    company_name: str = Field(..., description="Hiring company name")
    location: Optional[str] = Field(None, description="City or region (None if not given)")
    remote: bool = Field(False, description="Whether the position is fully remote")
    url: str = Field(..., description="Direct URL to the original job posting")
    created_at: Optional[datetime] = Field(None, description="Original publication timestamp")
    matched_skills: List[str] = Field(..., description="Skills the job asks for that were given")
    missing_skills: List[str] = Field(..., description="Skills the job asks for that were not given")


class SkillGap(BaseModel):
    """A skill that well-matching jobs ask for but that was not given."""

    skill: str = Field(..., description="Canonical skill name")
    category: str = Field(..., description="Taxonomy classification category")
    job_count: int = Field(..., ge=0, description="Number of compared jobs asking for this skill")


class JobMatchResponse(BaseModel):
    """Response schema for jobs ranked against a set of skills."""

    total_matches: int = Field(..., ge=0, description="Jobs that pass the filters and ask for at least one given skill")
    jobs: List[JobMatch] = Field(..., description="Best matching jobs, best first")
    compared_jobs: int = Field(..., ge=0, description="Number of best matches used for skill_gaps")
    skill_gaps: List[SkillGap] = Field(
        ..., description="Missing skills asked for most often by the compared jobs"
    )
