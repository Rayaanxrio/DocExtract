'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ChevronDown, ChevronRight, FileText, Loader2 } from 'lucide-react';
import { getGroupedDocuments, GroupedResponse, GroupItem } from '@/lib/api';
import { cn, getDocumentTypeColor, formatDate, formatCurrency } from '@/lib/utils';
import toast from 'react-hot-toast';

type GroupByOption = 'document_type' | 'vendor' | 'date';

export default function GroupsPage() {
  const [groupBy, setGroupBy] = useState<GroupByOption>('document_type');
  const [groupedData, setGroupedData] = useState<GroupedResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [expandedGroups, setExpandedGroups] = useState<Set<string>>(new Set());

  const fetchGroups = async () => {
    setIsLoading(true);
    try {
      const data = await getGroupedDocuments(groupBy);
      setGroupedData(data);
      // Expand first group by default
      if (data.groups.length > 0) {
        setExpandedGroups(new Set([data.groups[0].group_key]));
      }
    } catch (error) {
      toast.error('Failed to load grouped data');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchGroups();
  }, [groupBy]);

  const toggleGroup = (key: string) => {
    setExpandedGroups(prev => {
      const newSet = new Set(prev);
      if (newSet.has(key)) {
        newSet.delete(key);
      } else {
        newSet.add(key);
      }
      return newSet;
    });
  };

  const expandAll = () => {
    if (groupedData) {
      setExpandedGroups(new Set(groupedData.groups.map(g => g.group_key)));
    }
  };

  const collapseAll = () => {
    setExpandedGroups(new Set());
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Document Groups</h1>
        <p className="text-slate-500 mt-1">View documents organized by type, vendor, or date</p>
      </div>

      {/* Controls */}
      <div className="card">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <label className="text-sm font-medium text-slate-700">Group by:</label>
            <div className="flex bg-slate-100 rounded-xl p-1">
              {[
                { value: 'document_type', label: 'Type' },
                { value: 'vendor', label: 'Vendor' },
                { value: 'date', label: 'Date' },
              ].map((option) => (
                <button
                  key={option.value}
                  onClick={() => setGroupBy(option.value as GroupByOption)}
                  className={cn(
                    'px-4 py-2 text-sm font-medium rounded-lg transition-colors',
                    groupBy === option.value
                      ? 'bg-white text-slate-900 shadow-sm'
                      : 'text-slate-600 hover:text-slate-900'
                  )}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <button onClick={expandAll} className="text-sm text-primary-600 hover:text-primary-700">
              Expand all
            </button>
            <span className="text-slate-300">|</span>
            <button onClick={collapseAll} className="text-sm text-primary-600 hover:text-primary-700">
              Collapse all
            </button>
          </div>
        </div>
      </div>

      {/* Groups */}
      {isLoading ? (
        <div className="flex items-center justify-center py-12">
          <Loader2 className="w-8 h-8 animate-spin text-primary-600" />
        </div>
      ) : groupedData && groupedData.groups.length > 0 ? (
        <div className="space-y-4">
          {groupedData.groups.map((group) => (
            <GroupCard
              key={group.group_key}
              group={group}
              groupBy={groupBy}
              isExpanded={expandedGroups.has(group.group_key)}
              onToggle={() => toggleGroup(group.group_key)}
            />
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <FileText className="w-12 h-12 text-slate-300 mx-auto mb-4" />
          <p className="text-slate-500">No documents found</p>
        </div>
      )}
    </div>
  );
}

interface GroupCardProps {
  group: GroupItem;
  groupBy: GroupByOption;
  isExpanded: boolean;
  onToggle: () => void;
}

function GroupCard({ group, groupBy, isExpanded, onToggle }: GroupCardProps) {
  const getGroupLabel = () => {
    if (groupBy === 'document_type') {
      return group.group_key.charAt(0).toUpperCase() + group.group_key.slice(1);
    }
    return group.group_key;
  };

  const getGroupIcon = () => {
    if (groupBy === 'document_type') {
      switch (group.group_key.toLowerCase()) {
        case 'invoice': return '📄';
        case 'contract': return '📋';
        case 'receipt': return '🧾';
        default: return '📁';
      }
    }
    return '📁';
  };

  return (
    <div className="card">
      <button
        onClick={onToggle}
        className="w-full flex items-center justify-between p-2 -m-2 hover:bg-slate-50 rounded-xl transition-colors"
      >
        <div className="flex items-center gap-3">
          <span className="text-2xl">{getGroupIcon()}</span>
          <div className="text-left">
            <h3 className="font-semibold text-slate-900">{getGroupLabel()}</h3>
            <p className="text-sm text-slate-500">{group.count} document{group.count !== 1 ? 's' : ''}</p>
          </div>
        </div>
        {isExpanded ? (
          <ChevronDown className="w-5 h-5 text-slate-400" />
        ) : (
          <ChevronRight className="w-5 h-5 text-slate-400" />
        )}
      </button>

      {isExpanded && (
        <div className="mt-4 pt-4 border-t border-slate-100">
          <div className="space-y-2">
            {group.documents.map((doc) => (
              <Link
                key={doc.id}
                href={`/dashboard/documents/${doc.id}`}
                className="flex items-center justify-between p-3 rounded-xl hover:bg-slate-50 transition-colors"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 bg-slate-100 rounded-lg flex items-center justify-center text-xs font-medium">
                    {doc.file_type.toUpperCase()}
                  </div>
                  <div>
                    <p className="text-sm font-medium text-slate-900">{doc.original_filename}</p>
                    <p className="text-xs text-slate-500">
                      {doc.vendor && <span>{doc.vendor} • </span>}
                      {formatDate(doc.document_date)}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  {doc.total_amount && (
                    <p className="text-sm font-medium text-slate-900">
                      {formatCurrency(doc.total_amount)}
                    </p>
                  )}
                  <span className={cn(
                    'badge text-xs',
                    doc.confidence_score >= 80 ? 'badge-green' :
                    doc.confidence_score >= 60 ? 'badge-yellow' : 'badge-red'
                  )}>
                    {doc.confidence_score.toFixed(0)}%
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
