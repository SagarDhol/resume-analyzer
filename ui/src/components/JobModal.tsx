'use client';

import { useState } from 'react';
import { X } from 'lucide-react';

interface JobModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
    job?: any;
}

export function JobModal({ isOpen, onClose, onSuccess, job }: JobModalProps) {
    const [loading, setLoading] = useState(false);
    const [formData, setFormData] = useState({
        title: job?.title || '',
        description: job?.description || '',
        location: job?.location || '',
        required_skills: job?.required_skills?.join(', ') || '',
        preferred_skills: job?.preferred_skills?.join(', ') || '',
        min_experience_years: job?.min_experience_years || 0,
        required_education: job?.required_education || '',
        weightage: {
            skill_weight: job?.weightage?.skill_weight || 0.4,
            experience_weight: job?.weightage?.experience_weight || 0.3,
            education_weight: job?.weightage?.education_weight || 0.2,
            role_similarity_weight: job?.weightage?.role_similarity_weight || 0.1,
        }
    });

    if (!isOpen) return null;

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setLoading(true);

        const payload = {
            ...formData,
            required_skills: formData.required_skills.split(',').map((s: string) => s.trim()).filter((s: string) => s),
            preferred_skills: formData.preferred_skills.split(',').map((s: string) => s.trim()).filter((s: string) => s),
        };

        try {
            const url = job ? `/api/v1/jobs/${job.id}` : '/api/v1/jobs';
            const method = job ? 'PUT' : 'POST';

            const response = await fetch(url, {
                method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload),
            });

            if (response.ok) {
                onSuccess();
                onClose();
            }
        } catch (error) {
            console.error('Failed to save job:', error);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
            <div className="w-full max-w-2xl bg-dark-surface border border-dark-border rounded-xl shadow-2xl overflow-hidden">
                <div className="flex items-center justify-between p-6 border-b border-dark-border bg-white/5">
                    <h2 className="text-xl font-bold text-dark-text-primary capitalize">
                        {job ? 'Edit Job' : 'Post New Job'}
                    </h2>
                    <button onClick={onClose} className="p-2 hover:bg-white/10 rounded-lg transition-colors text-dark-text-secondary">
                        <X className="w-5 h-5" />
                    </button>
                </div>

                <form onSubmit={handleSubmit} className="p-6 space-y-4 max-h-[70vh] overflow-y-auto">
                    <div className="space-y-2">
                        <label className="text-sm font-medium text-dark-text-secondary">Job Title</label>
                        <input
                            required
                            type="text"
                            value={formData.title}
                            onChange={e => setFormData({ ...formData, title: e.target.value })}
                            className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                            placeholder="e.g. Senior Frontend Engineer"
                        />
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                        <div className="space-y-2">
                            <label className="text-sm font-medium text-dark-text-secondary">Location</label>
                            <input
                                required
                                type="text"
                                value={formData.location}
                                onChange={e => setFormData({ ...formData, location: e.target.value })}
                                className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                                placeholder="e.g. Remote / New York"
                            />
                        </div>
                        <div className="space-y-2">
                            <label className="text-sm font-medium text-dark-text-secondary">Min Experience (Years)</label>
                            <input
                                required
                                type="number"
                                value={formData.min_experience_years}
                                onChange={e => setFormData({ ...formData, min_experience_years: parseInt(e.target.value) })}
                                className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                            />
                        </div>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        <div className="space-y-2">
                            <label className="text-sm font-medium text-dark-text-secondary">Required Skills (comma separated)</label>
                            <input
                                required
                                type="text"
                                value={formData.required_skills}
                                onChange={e => setFormData({ ...formData, required_skills: e.target.value })}
                                className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                                placeholder="React, TypeScript, Next.js"
                            />
                        </div>
                        <div className="space-y-2">
                            <label className="text-sm font-medium text-dark-text-secondary">Preferred Skills</label>
                            <input
                                type="text"
                                value={formData.preferred_skills}
                                onChange={e => setFormData({ ...formData, preferred_skills: e.target.value })}
                                className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                                placeholder="AWS, Docker, GraphQL"
                            />
                        </div>
                    </div>

                    <div className="space-y-2">
                        <label className="text-sm font-medium text-dark-text-secondary">Required Education</label>
                        <input
                            type="text"
                            value={formData.required_education}
                            onChange={e => setFormData({ ...formData, required_education: e.target.value })}
                            className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                            placeholder="e.g. Bachelor's in Computer Science"
                        />
                    </div>

                    <div className="space-y-4 pt-2">
                        <h3 className="text-xs font-bold text-dark-text-primary uppercase tracking-wider">Scoring Weightage (0.0 - 1.0)</h3>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                            {[
                                { key: 'skill_weight', label: 'Skills' },
                                { key: 'experience_weight', label: 'Experience' },
                                { key: 'education_weight', label: 'Education' },
                                { key: 'role_similarity_weight', label: 'Role Sim.' }
                            ].map((w) => (
                                <div key={w.key} className="space-y-1">
                                    <label className="text-[10px] font-bold text-dark-text-secondary uppercase">{w.label}</label>
                                    <input
                                        type="number"
                                        step="0.1"
                                        min="0"
                                        max="1"
                                        value={formData.weightage[w.key as keyof typeof formData.weightage]}
                                        onChange={e => setFormData({
                                            ...formData,
                                            weightage: { ...formData.weightage, [w.key]: parseFloat(e.target.value) }
                                        })}
                                        className="w-full px-3 py-1.5 bg-dark-bg border border-dark-border rounded text-xs text-dark-text-primary focus:outline-none focus:border-google-blue/50"
                                    />
                                </div>
                            ))}
                        </div>
                    </div>

                    <div className="space-y-2">
                        <label className="text-sm font-medium text-dark-text-secondary">Description</label>
                        <textarea
                            required
                            rows={4}
                            value={formData.description}
                            onChange={e => setFormData({ ...formData, description: e.target.value })}
                            className="w-full px-4 py-2 bg-dark-bg border border-dark-border rounded-lg text-dark-text-primary focus:outline-none focus:border-google-blue/50 resize-none"
                            placeholder="Describe the role and responsibilities..."
                        />
                    </div>
                </form>

                <div className="p-6 border-t border-dark-border bg-white/5 flex justify-end gap-3">
                    <button
                        type="button"
                        onClick={onClose}
                        className="px-4 py-2 text-sm font-medium text-dark-text-primary hover:bg-white/5 rounded-lg transition-colors"
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleSubmit}
                        disabled={loading}
                        className="px-6 py-2 bg-google-blue text-dark-bg font-bold rounded-lg hover:bg-google-blue/90 transition-colors disabled:opacity-50"
                    >
                        {loading ? 'Processing...' : job ? 'Update Job' : 'Create Job'}
                    </button>
                </div>
            </div>
        </div>
    );
}
