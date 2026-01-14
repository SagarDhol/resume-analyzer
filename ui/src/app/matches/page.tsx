'use client';

import { useState, useEffect } from 'react';
import { Sidebar } from '@/components/Sidebar';
import { BarChart3, Users, Star, TrendingUp, AlertCircle, CheckCircle2, ChevronRight, Brain, BookOpen, Clock } from 'lucide-react';
import { cn } from '@/lib/utils';

interface Job {
    id: string;
    title: string;
}

interface Match {
    id: string;
    resume_id: string;
    job_id: string;
    overall_score: number;
    skill_match_score: number;
    experience_match_score: number;
    education_match_score: number;
    role_similarity_score: number;
    missing_skills: string[];
    strengths: string;
    recommendation: string;
    resume_filename?: string;
    created_at: string;
}

export default function MatchesPage() {
    const [jobs, setJobs] = useState<Job[]>([]);
    const [selectedJobId, setSelectedJobId] = useState<string>('');
    const [matches, setMatches] = useState<Match[]>([]);
    const [loading, setLoading] = useState(false);
    const [matchingInProgress, setMatchingInProgress] = useState(false);
    const [viewingDetail, setViewingDetail] = useState<Match | null>(null);

    useEffect(() => {
        fetchJobs();
    }, []);

    useEffect(() => {
        if (selectedJobId) {
            fetchMatches(selectedJobId);
        } else {
            setMatches([]);
        }
    }, [selectedJobId]);

    const fetchJobs = async () => {
        try {
            const response = await fetch('/api/v1/jobs');
            const data = await response.json();
            setJobs(data.jobs || []);
            if (data.jobs?.length > 0) setSelectedJobId(data.jobs[0].id);
        } catch (err) {
            console.error('Failed to fetch jobs:', err);
        }
    };

    const fetchMatches = async (jobId: string) => {
        setLoading(true);
        try {
            const response = await fetch(`/api/v1/jobs/${jobId}/matches`);
            const data = await response.json();
            setMatches(data.matches || []);
        } catch (err) {
            console.error('Failed to fetch matches:', err);
        } finally {
            setLoading(false);
        }
    };

    const triggerMatching = async () => {
        if (!selectedJobId) return;
        setMatchingInProgress(true);
        try {
            // For simplicity, we trigger matching for all resumes of this job that don't have a match yet
            // In a real app, this would be a bulk endpoint or handled by a queue
            const resResponse = await fetch(`/api/v1/jobs/${selectedJobId}/resumes`);
            const resData = await resResponse.json();

            const resumesToMatch = resData.resumes.filter((r: { id: string }) => !matches.find((m: Match) => m.resume_id === r.id));

            for (const resume of resumesToMatch) {
                await fetch(`/api/v1/jobs/${selectedJobId}/resumes/${resume.id}/match`, { method: 'POST' });
            }

            await fetchMatches(selectedJobId);
        } catch (err) {
            console.error('Failed to trigger matching:', err);
        } finally {
            setMatchingInProgress(false);
        }
    };

    const getScoreColor = (score: number) => {
        if (score >= 80) return 'text-google-green';
        if (score >= 60) return 'text-google-yellow';
        return 'text-google-red';
    };

    return (
        <>
            <Sidebar />
            <main className="flex-1 overflow-y-auto bg-dark-bg p-8">
                <div className="max-w-7xl mx-auto space-y-8">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-3xl font-bold text-dark-text-primary">Matches</h1>
                            <p className="text-dark-text-secondary mt-1">Analyze candidate scores and detailed insights.</p>
                        </div>
                        <div className="flex items-center gap-4">
                            <select
                                value={selectedJobId}
                                onChange={(e) => setSelectedJobId(e.target.value)}
                                className="px-4 py-2 bg-dark-surface border border-dark-border rounded-lg text-sm text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                            >
                                <option value="">Select a job...</option>
                                {jobs.map((job) => (
                                    <option key={job.id} value={job.id}>{job.title}</option>
                                ))}
                            </select>
                            <button
                                disabled={!selectedJobId || matchingInProgress}
                                onClick={triggerMatching}
                                className="flex items-center gap-2 px-4 py-2 bg-google-blue text-dark-bg font-semibold rounded-lg hover:bg-google-blue/90 transition-colors disabled:opacity-50"
                            >
                                {matchingInProgress ? <Loader2 className="w-4 h-4 animate-spin" /> : <TrendingUp className="w-4 h-4" />}
                                Run Matcher
                            </button>
                        </div>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                        {/* Candidates List */}
                        <div className="lg:col-span-1 border-r border-dark-border space-y-4">
                            <h3 className="text-xs font-semibold text-dark-text-secondary uppercase tracking-wider px-2">Ranked Candidates</h3>
                            {loading ? (
                                <div className="p-12 text-center text-dark-text-secondary">Loading...</div>
                            ) : matches.length === 0 ? (
                                <div className="p-12 text-center text-dark-text-secondary italic">No matches found.</div>
                            ) : (
                                <div className="space-y-2">
                                    {matches.map((match) => (
                                        <div
                                            key={match.id}
                                            onClick={() => setViewingDetail(match)}
                                            className={cn(
                                                "p-4 rounded-xl border transition-all cursor-pointer group",
                                                viewingDetail?.id === match.id
                                                    ? "bg-google-blue/10 border-google-blue/30"
                                                    : "bg-white/5 border-dark-border hover:border-google-blue/30"
                                            )}
                                        >
                                            <div className="flex items-center justify-between mb-2">
                                                <div className="flex items-center gap-2">
                                                    <Users className="w-4 h-4 text-dark-text-secondary" />
                                                    <span className="text-sm font-medium text-dark-text-primary truncate max-w-[120px]">
                                                        {match.resume_filename || match.resume_id}
                                                    </span>
                                                </div>
                                                <span className={cn("text-lg font-bold", getScoreColor(match.overall_score))}>
                                                    {Math.round(match.overall_score)}%
                                                </span>
                                            </div>
                                            <div className="flex gap-1">
                                                {[1, 2, 3, 4, 5].map((i) => (
                                                    <div
                                                        key={i}
                                                        className={cn(
                                                            "h-1 px-1 flex-1 rounded-full",
                                                            match.overall_score >= i * 20 ? "bg-google-blue" : "bg-dark-border"
                                                        )}
                                                    />
                                                ))}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>

                        {/* Detailed View */}
                        <div className="lg:col-span-2">
                            {viewingDetail ? (
                                <div className="glass-card rounded-2xl overflow-hidden border border-dark-border">
                                    <div className="p-8 bg-gradient-to-br from-google-blue/10 to-transparent border-b border-dark-border">
                                        <div className="flex items-start justify-between">
                                            <div className="space-y-2">
                                                <span className="inline-flex items-center px-2 py-0.5 rounded text-[10px] font-bold bg-google-blue/20 text-google-blue uppercase tracking-wider">
                                                    Match Insights
                                                </span>
                                                <h2 className="text-3xl font-bold text-dark-text-primary">{viewingDetail.resume_filename}</h2>
                                            </div>
                                            <div className="text-right">
                                                <p className="text-sm font-medium text-dark-text-secondary">Overall Score</p>
                                                <p className={cn("text-5xl font-black", getScoreColor(viewingDetail.overall_score))}>
                                                    {Math.round(viewingDetail.overall_score)}%
                                                </p>
                                            </div>
                                        </div>
                                    </div>

                                    <div className="space-y-6">
                                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                            <div className="p-4 bg-white/5 rounded-xl text-center border border-dark-border">
                                                <Star className="w-5 h-5 text-google-yellow mx-auto mb-2" />
                                                <p className="text-[10px] text-dark-text-secondary uppercase font-bold">Skills</p>
                                                <p className="text-xl font-bold">{Math.round(viewingDetail.skill_match_score)}%</p>
                                            </div>
                                            <div className="p-4 bg-white/5 rounded-xl text-center border border-dark-border">
                                                <Clock className="w-5 h-5 text-google-blue mx-auto mb-2" />
                                                <p className="text-[10px] text-dark-text-secondary uppercase font-bold">Experience</p>
                                                <p className="text-xl font-bold">{Math.round(viewingDetail.experience_match_score)}%</p>
                                            </div>
                                            <div className="p-4 bg-white/5 rounded-xl text-center border border-dark-border">
                                                <BookOpen className="w-5 h-5 text-google-green mx-auto mb-2" />
                                                <p className="text-[10px] text-dark-text-secondary uppercase font-bold">Education</p>
                                                <p className="text-xl font-bold">{Math.round(viewingDetail.education_match_score)}%</p>
                                            </div>
                                            <div className="p-4 bg-white/5 rounded-xl text-center border border-dark-border">
                                                <Brain className="w-5 h-5 text-google-red mx-auto mb-2" />
                                                <p className="text-[10px] text-dark-text-secondary uppercase font-bold">Role Similarity</p>
                                                <p className="text-xl font-bold">{Math.round(viewingDetail.role_similarity_score)}%</p>
                                            </div>
                                        </div>

                                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                            <div className="space-y-3">
                                                <h4 className="text-xs font-bold text-dark-text-primary uppercase tracking-wider">Candidate Strengths</h4>
                                                <div className="p-4 bg-dark-bg border border-dark-border rounded-xl">
                                                    <p className="text-sm text-dark-text-secondary leading-relaxed italic">
                                                        {viewingDetail.strengths}
                                                    </p>
                                                </div>
                                            </div>
                                            <div className="space-y-3">
                                                <h4 className="text-xs font-bold text-dark-text-primary uppercase tracking-wider">Missing Skills</h4>
                                                <div className="flex flex-wrap gap-2">
                                                    {viewingDetail.missing_skills.length > 0 ? (
                                                        viewingDetail.missing_skills.map((skill, i) => (
                                                            <span key={i} className="px-2 py-1 bg-google-red/10 text-google-red border border-google-red/20 rounded text-[10px] font-bold uppercase">
                                                                {skill}
                                                            </span>
                                                        ))
                                                    ) : (
                                                        <span className="text-sm text-google-green font-medium">No missing skills identified.</span>
                                                    )}
                                                </div>
                                            </div>
                                        </div>

                                        <div className="pt-4 border-t border-dark-border">
                                            <h4 className="text-xs font-bold text-dark-text-primary uppercase tracking-wider mb-3">AI Recommendation</h4>
                                            <div className="p-4 bg-google-blue/5 border border-google-blue/20 rounded-xl">
                                                <div className="flex items-center gap-2 mb-2">
                                                    <CheckCircle2 className="w-4 h-4 text-google-blue" />
                                                    <span className="text-sm font-bold text-google-blue uppercase tracking-wide">
                                                        {viewingDetail.recommendation.replace('_', ' ')}
                                                    </span>
                                                </div>
                                                <p className="text-sm text-dark-text-secondary leading-relaxed">
                                                    This candidate is ranked based on their compatibility with the job requirements.
                                                </p>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            ) : (
                                <div className="flex flex-col items-center justify-center p-32 text-center gap-4 text-dark-text-secondary bg-white/5 rounded-2xl border border-dashed border-dark-border">
                                    <BarChart3 className="w-16 h-16 opacity-10" />
                                    <div>
                                        <p className="text-lg font-medium">Select a candidate</p>
                                        <p className="text-sm opacity-60">to view detailed matching analysis and recommendations.</p>
                                    </div>
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </main>
        </>
    );
}

const Loader2 = ({ className }: { className?: string }) => (
    <svg className={cn("animate-spin", className)} viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
    </svg>
);
