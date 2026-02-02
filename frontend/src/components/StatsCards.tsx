'use client';

import { FileText, CheckCircle, Clock, AlertTriangle, XCircle, TrendingUp } from 'lucide-react';
import { DashboardStats } from '@/lib/api';

interface StatsCardsProps {
  stats: DashboardStats | null;
  isLoading?: boolean;
}

export default function StatsCards({ stats, isLoading }: StatsCardsProps) {
  if (isLoading || !stats) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="card animate-pulse">
            <div className="w-10 h-10 bg-slate-200 rounded-xl mb-4"></div>
            <div className="h-6 w-16 bg-slate-200 rounded mb-2"></div>
            <div className="h-4 w-24 bg-slate-200 rounded"></div>
          </div>
        ))}
      </div>
    );
  }

  const cards = [
    {
      label: 'Total Documents',
      value: stats.total_documents,
      icon: FileText,
      color: 'bg-blue-100 text-blue-600',
      trend: null,
    },
    {
      label: 'Processed',
      value: stats.processed,
      icon: CheckCircle,
      color: 'bg-green-100 text-green-600',
      trend: stats.total_documents > 0 
        ? Math.round((stats.processed / stats.total_documents) * 100) 
        : 0,
    },
    {
      label: 'Pending',
      value: stats.pending,
      icon: Clock,
      color: 'bg-yellow-100 text-yellow-600',
      trend: null,
    },
    {
      label: 'Review Required',
      value: stats.review_required,
      icon: AlertTriangle,
      color: 'bg-orange-100 text-orange-600',
      trend: null,
    },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {cards.map((card, index) => (
        <div key={index} className="card card-hover">
          <div className="flex items-start justify-between">
            <div className={`w-12 h-12 ${card.color} rounded-xl flex items-center justify-center`}>
              <card.icon className="w-6 h-6" />
            </div>
            {card.trend !== null && (
              <div className="flex items-center gap-1 text-green-600 text-sm font-medium">
                <TrendingUp className="w-4 h-4" />
                {card.trend}%
              </div>
            )}
          </div>
          <div className="mt-4">
            <p className="text-3xl font-bold text-slate-900">{card.value}</p>
            <p className="text-sm text-slate-500 mt-1">{card.label}</p>
          </div>
        </div>
      ))}
    </div>
  );
}

interface ConfidenceChartProps {
  avgConfidence: number;
}

export function ConfidenceChart({ avgConfidence }: ConfidenceChartProps) {
  const percentage = Math.min(100, Math.max(0, avgConfidence));
  const color = percentage >= 80 ? '#22c55e' : percentage >= 60 ? '#eab308' : '#ef4444';

  return (
    <div className="card">
      <h3 className="text-lg font-semibold text-slate-900 mb-4">Average Confidence</h3>
      <div className="flex items-center justify-center">
        <div className="relative w-32 h-32">
          <svg className="w-full h-full transform -rotate-90">
            <circle
              cx="64"
              cy="64"
              r="56"
              stroke="#e2e8f0"
              strokeWidth="12"
              fill="none"
            />
            <circle
              cx="64"
              cy="64"
              r="56"
              stroke={color}
              strokeWidth="12"
              fill="none"
              strokeLinecap="round"
              strokeDasharray={`${(percentage / 100) * 352} 352`}
              className="transition-all duration-1000 ease-out"
            />
          </svg>
          <div className="absolute inset-0 flex items-center justify-center">
            <span className="text-2xl font-bold text-slate-900">{percentage.toFixed(0)}%</span>
          </div>
        </div>
      </div>
      <p className="text-center text-sm text-slate-500 mt-4">
        {percentage >= 80 && 'Excellent extraction accuracy'}
        {percentage >= 60 && percentage < 80 && 'Good extraction accuracy'}
        {percentage < 60 && 'Some documents may need review'}
      </p>
    </div>
  );
}

interface TypeDistributionProps {
  byType: Record<string, number>;
}

export function TypeDistribution({ byType }: TypeDistributionProps) {
  const total = Object.values(byType).reduce((sum, count) => sum + count, 0);
  
  const types = [
    { key: 'invoice', label: 'Invoices', color: 'bg-blue-500' },
    { key: 'contract', label: 'Contracts', color: 'bg-purple-500' },
    { key: 'receipt', label: 'Receipts', color: 'bg-green-500' },
    { key: 'unknown', label: 'Unknown', color: 'bg-slate-400' },
  ];

  return (
    <div className="card">
      <h3 className="text-lg font-semibold text-slate-900 mb-4">Document Types</h3>
      <div className="space-y-4">
        {types.map((type) => {
          const count = byType[type.key] || 0;
          const percentage = total > 0 ? (count / total) * 100 : 0;
          
          return (
            <div key={type.key}>
              <div className="flex items-center justify-between mb-1">
                <span className="text-sm font-medium text-slate-700">{type.label}</span>
                <span className="text-sm text-slate-500">{count}</span>
              </div>
              <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                <div 
                  className={`h-full ${type.color} rounded-full transition-all duration-500`}
                  style={{ width: `${percentage}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
