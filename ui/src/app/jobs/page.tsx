'use client';

import { useState, useEffect } from 'react';
import { Sidebar } from '@/components/Sidebar';
import { JobModal } from '@/components/JobModal';
import { Plus, Search, MoreVertical, MapPin, Calendar, Briefcase, Trash2, Edit2 } from 'lucide-react';
import { cn } from '@/lib/utils';

interface Job {
    id: string;
    title: string;
    description: string;
    location: string;
    created_at: string;
    status: string;
    required_skills: string[];
    min_experience_years: number;
}

export default function JobsPage() {
    const [jobs, setJobs] = useState<Job[]>([]);
    const [loading, setLoading] = useState(true);
    const [modalOpen, setModalOpen] = useState(false);
    const [selectedJob, setSelectedJob] = useState<Job | undefined>(undefined);
    const [activeMenu, setActiveMenu] = useState<string | null>(null);

    useEffect(() => {
        fetchJobs();
    }, []);

    const fetchJobs = async () => {
        try {
            const response = await fetch('/api/v1/jobs');
            const data = await response.json();
            setJobs(data.jobs || []);
        } catch (error) {
            console.error('Failed to fetch jobs:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleDelete = async (jobId: string) => {
        if (!confirm('Are you sure you want to delete this job?')) return;
        try {
            const response = await fetch(`/api/v1/jobs/${jobId}`, { method: 'DELETE' });
            if (response.ok) fetchJobs();
        } catch (error) {
            console.error('Failed to delete job:', error);
        }
    };

    return (
        <>
            <Sidebar />
            <main className="flex-1 overflow-y-auto bg-dark-bg p-8">
                <div className="max-w-7xl mx-auto">
                    <div className="flex items-center justify-between mb-8">
                        <div>
                            <h1 className="text-3xl font-bold text-dark-text-primary">Jobs</h1>
                            <p className="text-dark-text-secondary mt-1">Manage your job postings and track candidates.</p>
                        </div>
                        <button
                            onClick={() => { setSelectedJob(undefined); setModalOpen(true); }}
                            className="flex items-center gap-2 px-4 py-2 bg-google-blue text-dark-bg font-semibold rounded-lg hover:bg-google-blue/90 transition-colors"
                        >
                            <Plus className="w-5 h-5" />
                            Post New Job
                        </button>
                    </div>

                    <div className="glass-card rounded-xl overflow-hidden border border-dark-border">
                        <div className="p-4 border-b border-dark-border bg-white/5 flex items-center gap-4">
                            <div className="relative flex-1">
                                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-dark-text-secondary" />
                                <input
                                    type="text"
                                    placeholder="Search jobs..."
                                    className="w-full pl-10 pr-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-sm text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                                />
                            </div>
                        </div>

                        <div className="overflow-x-auto pb-24">
                            <table className="w-full text-left border-collapse">
                                <thead>
                                    <tr className="border-b border-dark-border bg-white/5">
                                        <th className="px-6 py-4 text-xs font-semibold text-dark-text-secondary uppercase tracking-wider">Title</th>
                                        <th className="px-6 py-4 text-xs font-semibold text-dark-text-secondary uppercase tracking-wider">Location</th>
                                        <th className="px-6 py-4 text-xs font-semibold text-dark-text-secondary uppercase tracking-wider">Created</th>
                                        <th className="px-6 py-4 text-xs font-semibold text-dark-text-secondary uppercase tracking-wider">Status</th>
                                        <th className="px-6 py-4"></th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-dark-border">
                                    {loading ? (
                                        <tr>
                                            <td colSpan={5} className="px-6 py-12 text-center text-dark-text-secondary">Loading jobs...</td>
                                        </tr>
                                    ) : jobs.length === 0 ? (
                                        <tr>
                                            <td colSpan={5} className="px-6 py-12 text-center">
                                                <div className="flex flex-col items-center gap-2 text-dark-text-secondary">
                                                    <Briefcase className="w-12 h-12 opacity-20" />
                                                    <p>No jobs found. Create your first job posting!</p>
                                                </div>
                                            </td>
                                        </tr>
                                    ) : (
                                        jobs.map((job) => (
                                            <tr key={job.id} className="hover:bg-white/5 transition-colors group">
                                                <td className="px-6 py-4">
                                                    <span className="text-sm font-medium text-dark-text-primary group-hover:text-google-blue transition-colors">
                                                        {job.title}
                                                    </span>
                                                </td>
                                                <td className="px-6 py-4">
                                                    <div className="flex items-center gap-1.5 text-xs text-dark-text-secondary">
                                                        <MapPin className="w-3.5 h-3.5" />
                                                        {job.location}
                                                    </div>
                                                </td>
                                                <td className="px-6 py-4 text-xs text-dark-text-secondary">
                                                    <div className="flex items-center gap-1.5">
                                                        <Calendar className="w-3.5 h-3.5" />
                                                        {new Date(job.created_at).toLocaleDateString()}
                                                    </div>
                                                </td>
                                                <td className="px-6 py-4">
                                                    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-google-green/10 text-google-green border border-google-green/20">
                                                        Active
                                                    </span>
                                                </td>
                                                <td className="px-6 py-4 text-right">
                                                    <div className="relative inline-block text-left">
                                                        <button
                                                            onClick={() => setActiveMenu(activeMenu === job.id ? null : job.id)}
                                                            className="p-1 hover:bg-white/10 rounded transition-colors text-dark-text-secondary"
                                                        >
                                                            <MoreVertical className="w-4 h-4" />
                                                        </button>
                                                        {activeMenu === job.id && (
                                                            <>
                                                                <div className="fixed inset-0 z-10" onClick={() => setActiveMenu(null)}></div>
                                                                <div className="absolute right-0 mt-2 w-36 origin-top-right rounded-lg bg-dark-surface border border-dark-border shadow-2xl z-20 overflow-hidden">
                                                                    <button
                                                                        onClick={() => { setSelectedJob(job); setModalOpen(true); setActiveMenu(null); }}
                                                                        className="flex items-center gap-2 w-full px-4 py-2 text-sm text-dark-text-primary hover:bg-white/5 transition-colors"
                                                                    >
                                                                        <Edit2 className="w-4 h-4 text-google-blue" />
                                                                        Edit
                                                                    </button>
                                                                    <button
                                                                        onClick={() => { handleDelete(job.id); setActiveMenu(null); }}
                                                                        className="flex items-center gap-2 w-full px-4 py-2 text-sm text-google-red hover:bg-google-red/10 transition-colors"
                                                                    >
                                                                        <Trash2 className="w-4 h-4" />
                                                                        Delete
                                                                    </button>
                                                                </div>
                                                            </>
                                                        )}
                                                    </div>
                                                </td>
                                            </tr>
                                        ))
                                    )}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </main>

            {modalOpen && (
                <JobModal
                    isOpen={modalOpen}
                    onClose={() => setModalOpen(false)}
                    onSuccess={fetchJobs}
                    job={selectedJob}
                />
            )}
        </>
    );
}
