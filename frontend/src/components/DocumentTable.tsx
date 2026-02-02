'use client';

import Link from 'next/link';
import { Eye, Trash2, RefreshCw, CheckCircle, MoreVertical } from 'lucide-react';
import { useState } from 'react';
import { Document } from '@/lib/api';
import { 
  cn, 
  formatDate, 
  formatFileSize, 
  formatCurrency, 
  getStatusColor, 
  getStatusLabel,
  getConfidenceColor,
  getDocumentTypeColor,
  truncateText
} from '@/lib/utils';

interface DocumentTableProps {
  documents: Document[];
  onDelete?: (id: number) => void;
  onReprocess?: (id: number) => void;
  isLoading?: boolean;
}

export default function DocumentTable({ 
  documents, 
  onDelete, 
  onReprocess,
  isLoading 
}: DocumentTableProps) {
  const [openMenu, setOpenMenu] = useState<number | null>(null);

  if (isLoading) {
    return (
      <div className="bg-white rounded-2xl shadow-soft overflow-hidden">
        <div className="p-8 text-center">
          <div className="animate-pulse flex flex-col items-center">
            <div className="w-12 h-12 bg-slate-200 rounded-full mb-4"></div>
            <div className="h-4 w-32 bg-slate-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  if (documents.length === 0) {
    return (
      <div className="bg-white rounded-2xl shadow-soft overflow-hidden">
        <div className="p-8 text-center">
          <p className="text-slate-500">No documents found</p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-2xl shadow-soft overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-slate-50 border-b border-slate-200">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                File Name
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                Type
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                Confidence
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                Vendor
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                Date
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                Amount
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wider">
                Status
              </th>
              <th className="px-6 py-4 text-right text-xs font-semibold text-slate-600 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {documents.map((doc) => (
              <tr key={doc.id} className="hover:bg-slate-50 transition-colors">
                <td className="px-6 py-4">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 bg-slate-100 rounded-lg flex items-center justify-center text-sm">
                      {doc.file_type.toUpperCase()}
                    </div>
                    <div>
                      <p className="text-sm font-medium text-slate-900">
                        {truncateText(doc.original_filename, 30)}
                      </p>
                      <p className="text-xs text-slate-500">
                        {formatFileSize(doc.file_size)}
                      </p>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <span className={cn(
                    'badge capitalize',
                    getDocumentTypeColor(doc.document_type)
                  )}>
                    {doc.document_type}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <span className={cn('badge', getConfidenceColor(doc.confidence_score))}>
                    {doc.confidence_score.toFixed(0)}%
                  </span>
                </td>
                <td className="px-6 py-4 text-sm text-slate-700">
                  {doc.vendor || '-'}
                </td>
                <td className="px-6 py-4 text-sm text-slate-700">
                  {formatDate(doc.document_date)}
                </td>
                <td className="px-6 py-4 text-sm text-slate-700">
                  {formatCurrency(doc.total_amount)}
                </td>
                <td className="px-6 py-4">
                  <div className="flex items-center gap-2">
                    <span className={cn('badge', getStatusColor(doc.status))}>
                      {getStatusLabel(doc.status)}
                    </span>
                    {doc.is_verified && (
                      <CheckCircle className="w-4 h-4 text-green-600" />
                    )}
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="flex items-center justify-end gap-2">
                    <Link
                      href={`/dashboard/documents/${doc.id}`}
                      className="p-2 hover:bg-slate-100 rounded-lg transition-colors"
                      title="View"
                    >
                      <Eye className="w-4 h-4 text-slate-600" />
                    </Link>
                    
                    <div className="relative">
                      <button
                        onClick={() => setOpenMenu(openMenu === doc.id ? null : doc.id)}
                        className="p-2 hover:bg-slate-100 rounded-lg transition-colors"
                      >
                        <MoreVertical className="w-4 h-4 text-slate-600" />
                      </button>
                      
                      {openMenu === doc.id && (
                        <>
                          <div 
                            className="fixed inset-0 z-10" 
                            onClick={() => setOpenMenu(null)}
                          />
                          <div className="absolute right-0 top-full mt-1 w-40 bg-white rounded-xl shadow-lg border border-slate-200 py-1 z-20">
                            {onReprocess && (
                              <button
                                onClick={() => {
                                  onReprocess(doc.id);
                                  setOpenMenu(null);
                                }}
                                className="w-full px-4 py-2 text-left text-sm text-slate-700 hover:bg-slate-50 flex items-center gap-2"
                              >
                                <RefreshCw className="w-4 h-4" />
                                Reprocess
                              </button>
                            )}
                            {onDelete && (
                              <button
                                onClick={() => {
                                  onDelete(doc.id);
                                  setOpenMenu(null);
                                }}
                                className="w-full px-4 py-2 text-left text-sm text-red-600 hover:bg-red-50 flex items-center gap-2"
                              >
                                <Trash2 className="w-4 h-4" />
                                Delete
                              </button>
                            )}
                          </div>
                        </>
                      )}
                    </div>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
