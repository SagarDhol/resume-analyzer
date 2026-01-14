'use client';

import { useState, useEffect, useRef } from 'react';
import { Sidebar } from '@/components/Sidebar';
import { Upload, FileText, CheckCircle2, AlertCircle, Loader2, Search, Trash2 } from 'lucide-react';
import { cn } from '@/lib/utils';

interface Job {
    id: string;
    title: string;
}

interface Resume {
    id: string;
    filename: string;
    created_at: string;
}

export default function ResumesPage() {
    const [jobs, setJobs] = useState<Job[]>([]);
    const [selectedJobId, setSelectedJobId] = useState<string>('');
    const [resumes, setResumes] = useState<Resume[]>([]);
    const [loading, setLoading] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const fileInputRef = useRef<HTMLInputElement>(null);

    useEffect(() => {
        fetchJobs();
    }, []);

    useEffect(() => {
        if (selectedJobId) {
            fetchResumes(selectedJobId);
        } else {
            setResumes([]);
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

    const fetchResumes = async (jobId: string) => {
        setLoading(true);
        try {
            const response = await fetch(`/api/v1/jobs/${jobId}/resumes`);
            const data = await response.json();
            setResumes(data.resumes || []);
        } catch (err) {
            console.error('Failed to fetch resumes:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = e.target.files;
        if (!files || files.length === 0 || !selectedJobId) return;

        setUploading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', files[0]);

        try {
            const response = await fetch(`/api/v1/jobs/${selectedJobId}/resumes`, {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const data = await response.json();
                throw new Error(data.detail || 'Upload failed');
            }

            await fetchResumes(selectedJobId);
            if (fileInputRef.current) fileInputRef.current.value = '';
        } finally {
            setUploading(false);
        }
    };

    const handleDeleteResume = async (resumeId: string) => {
        if (!confirm('Are you sure you want to delete this resume?')) return;
        try {
            const response = await fetch(`/api/v1/jobs/resumes/${resumeId}`, {
                method: 'DELETE'
            });
            if (response.ok) {
                if (selectedJobId) fetchResumes(selectedJobId);
            } else {
                const data = await response.json();
                setError(data.detail || 'Delete failed');
            }
        } catch (err: any) {
            setError(err.message);
        }
    };

    return (
        <>
            <Sidebar />
            <main className="flex-1 overflow-y-auto bg-dark-bg p-8">
                <div className="max-w-7xl mx-auto space-y-8">
                    <div>
                        <h1 className="text-3xl font-bold text-dark-text-primary">Resumes</h1>
                        <p className="text-dark-text-secondary mt-1">Select a job to view and upload resumes.</p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                        {/* Job Selection & Upload Area */}
                        <div className="md:col-span-1 space-y-6">
                            <div className="glass-card p-6 rounded-xl border border-dark-border space-y-4">
                                <div className="space-y-2">
                                    <label className="text-sm font-medium text-dark-text-secondary">Selected Job</label>
                                    <select
                                        value={selectedJobId}
                                        onChange={(e) => setSelectedJobId(e.target.value)}
                                        className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-sm text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                                    >
                                        <option value="">Select a job...</option>
                                        {jobs.map((job) => (
                                            <option key={job.id} value={job.id}>{job.title}</option>
                                        ))}
                                    </select>
                                </div>

                                <div
                                    onClick={() => selectedJobId && fileInputRef.current?.click()}
                                    className={cn(
                                        "relative border-2 border-dashed border-dark-border rounded-xl p-8 transition-all cursor-pointer text-center group",
                                        selectedJobId ? "hover:border-google-blue/50 hover:bg-google-blue/5" : "opacity-50 cursor-not-allowed",
                                        uploading && "pointer-events-none opacity-80"
                                    )}
                                >
                                    <input
                                        type="file"
                                        ref={fileInputRef}
                                        onChange={handleFileUpload}
                                        className="hidden"
                                        accept=".pdf,.docx"
                                    />
                                    <div className="flex flex-col items-center gap-3">
                                        {uploading ? (
                                            <Loader2 className="w-10 h-10 text-google-blue animate-spin" />
                                        ) : (
                                            <Upload className="w-10 h-10 text-dark-text-secondary group-hover:text-google-blue transition-colors" />
                                        )}
                                        <div>
                                            <p className="text-sm font-medium text-dark-text-primary">
                                                {uploading ? 'Uploading...' : 'Click to upload resume'}
                                            </p>
                                            <p className="text-xs text-dark-text-secondary mt-1">Supports PDF, DOCX (Max 5MB)</p>
                                        </div>
                                    </div>
                                </div>

                                {error && (
                                    <div className="flex items-center gap-2 p-3 bg-google-red/10 border border-google-red/20 rounded-lg text-xs text-google-red">
                                        <AlertCircle className="w-4 h-4 flex-shrink-0" />
                                        {error}
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Resumes List */}
                        <div className="md:col-span-2">
                            <div className="glass-card rounded-xl overflow-hidden border border-dark-border min-h-[400px]">
                                <div className="p-4 border-b border-dark-border bg-white/5 flex items-center justify-between">
                                    <h3 className="text-sm font-semibold text-dark-text-primary">Uploaded Resumes</h3>
                                    <span className="text-xs text-dark-text-secondary">{resumes.length} total</span>
                                </div>

                                <div className="overflow-x-auto">
                                    <table className="w-full text-left border-collapse">
                                        <thead>
                                            <tr className="border-b border-dark-border bg-white/5">
                                                <th className="px-6 py-3 text-xs font-semibold text-dark-text-secondary uppercase">Filename</th>
                                                <th className="px-6 py-3 text-xs font-semibold text-dark-text-secondary uppercase">Upload Date</th>
                                                <th className="px-6 py-3"></th>
                                            </tr>
                                        </thead>
                                        <tbody className="divide-y divide-dark-border text-sm">
                                            {loading ? (
                                                <tr>
                                                    <td colSpan={3} className="px-6 py-12 text-center text-dark-text-secondary">Loading resumes...</td>
                                                </tr>
                                            ) : resumes.length === 0 ? (
                                                <tr>
                                                    <td colSpan={3} className="px-6 py-12 text-center">
                                                        <div className="flex flex-col items-center gap-2 text-dark-text-secondary">
                                                            <FileText className="w-12 h-12 opacity-20" />
                                                            <p>{selectedJobId ? 'No resumes uploaded yet.' : 'Please select a job.'}</p>
                                                        </div>
                                                    </td>
                                                </tr>
                                            ) : (
                                                resumes.map((resume) => (
                                                    <tr key={resume.id} className="hover:bg-white/5 transition-colors">
                                                        <td className="px-6 py-4">
                                                            <div className="flex items-center gap-3">
                                                                <FileText className="w-4 h-4 text-google-blue" />
                                                                <span className="font-medium text-dark-text-primary">{resume.filename}</span>
                                                            </div>
                                                        </td>
                                                        <td className="px-6 py-4 text-dark-text-secondary">
                                                            {new Date(resume.created_at).toLocaleDateString()}
                                                        </td>
                                                        <td className="px-6 py-4 text-right">
                                                            <button
                                                                onClick={() => handleDeleteResume(resume.id)}
                                                                className="p-1 hover:bg-white/10 rounded transition-colors text-dark-text-secondary"
                                                            >
                                                                <Trash2 className="w-4 h-4 hover:text-google-red" />
                                                            </button>
                                                        </td>
                                                    </tr>
                                                ))
                                            )}
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </main>
        </>
    );
}
