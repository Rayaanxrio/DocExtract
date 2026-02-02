'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowRight, RefreshCw } from 'lucide-react';
import { getStats, getDocuments, DashboardStats, Document } from '@/lib/api';
import StatsCards, { ConfidenceChart, TypeDistribution } from '@/components/StatsCards';
import DocumentTable from '@/components/DocumentTable';
import toast from 'react-hot-toast';

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [recentDocs, setRecentDocs] = useState<Document[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  const fetchData = async () => {
    setIsLoading(true);
    try {
      const [statsData, docsData] = await Promise.all([
        getStats(),
        getDocuments({ page: 1, page_size: 5 }),
      ]);
      setStats(statsData);
      setRecentDocs(docsData.documents);
    } catch (error) {
      toast.error('Failed to load dashboard data');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
          <p className="text-slate-500 mt-1">Overview of your document processing</p>
        </div>
        <button
          onClick={fetchData}
          className="btn-outline flex items-center gap-2"
          disabled={isLoading}
        >
          <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      {/* Stats Cards */}
      <StatsCards stats={stats} isLoading={isLoading} />

      {/* Charts */}
      <div className="grid md:grid-cols-2 gap-6">
        {stats && <ConfidenceChart avgConfidence={stats.avg_confidence} />}
        {stats && <TypeDistribution byType={stats.by_type} />}
      </div>

      {/* Recent Documents */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-slate-900">Recent Documents</h2>
          <Link 
            href="/dashboard/documents" 
            className="text-primary-600 hover:text-primary-700 text-sm font-medium flex items-center gap-1"
          >
            View all
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
        <DocumentTable documents={recentDocs} isLoading={isLoading} />
      </div>
    </div>
  );
}
