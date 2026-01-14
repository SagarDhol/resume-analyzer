'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { Briefcase, FileText, BarChart3, Settings, ShieldCheck } from 'lucide-react';
import { cn } from '@/lib/utils';

const navigation = [
    { name: 'Jobs', href: '/jobs', icon: Briefcase },
    { name: 'Resumes', href: '/resumes', icon: FileText },
    { name: 'Matches', href: '/matches', icon: BarChart3 },
];

export function Sidebar() {
    const pathname = usePathname();

    return (
        <div className="flex flex-col w-64 border-r border-dark-border bg-dark-surface">
            <div className="flex items-center gap-3 px-6 h-16 border-b border-dark-border">
                <ShieldCheck className="w-8 h-8 text-google-blue" />
                <span className="text-xl font-bold tracking-tight text-dark-text-primary">
                    Screener<span className="text-google-blue">AI</span>
                </span>
            </div>
            <nav className="flex-1 px-4 py-6 space-y-1">
                {navigation.map((item) => {
                    const isActive = pathname.startsWith(item.href);
                    return (
                        <Link
                            key={item.name}
                            href={item.href}
                            className={cn(
                                'flex items-center gap-3 px-3 py-2 text-sm font-medium rounded-lg transition-all duration-200',
                                isActive
                                    ? 'bg-google-blue/10 text-google-blue'
                                    : 'text-dark-text-secondary hover:bg-white/5 hover:text-dark-text-primary'
                            )}
                        >
                            <item.icon className={cn('w-5 h-5', isActive ? 'text-google-blue' : 'text-dark-text-secondary')} />
                            {item.name}
                        </Link>
                    );
                })}
            </nav>
            <div className="p-4 border-t border-dark-border">
                <button className="flex items-center gap-3 px-3 py-2 w-full text-sm font-medium text-dark-text-secondary rounded-lg hover:bg-white/5 hover:text-dark-text-primary transition-all duration-200">
                    <Settings className="w-5 h-5" />
                    Settings
                </button>
            </div>
        </div>
    );
}
