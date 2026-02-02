'use client';

import { useEffect, useState, useCallback } from 'react';
import { Search, Filter, RefreshCw, Trash2 } from 'lucide-react';
import { getDocuments, deleteDocument, reprocessDocument, Document } from '@/lib/api';
import DocumentTable from '@/components/DocumentTable';
import toast from 'react-hot-toast';

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(20);
  const [isLoading, setIsLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [typeFilter, setTypeFilter] = useState<string>('');

  const fetchDocuments = useCallback(async () => {
    setIsLoading(true);
    try {
      const data = await getDocuments({
        page,
        page_size: pageSize,
        search: search || undefined,
        status: statusFilter || undefined,
        document_type: typeFilter || undefined,
      });
      setDocuments(data.documents);
      setTotal(data.total);
    } catch (error) {
      toast.error('Failed to load documents');
    } finally {
      setIsLoading(false);
    }
  }, [page, pageSize, search, statusFilter, typeFilter]);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  // Auto-refresh for pending documents
  useEffect(() => {
    const hasPending = documents.some(
      d => d.status === 'pending' || d.status === 'processing'
    );
    
    if (hasPending) {
      const interval = setInterval(fetchDocuments, 5000);
      return () => clearInterval(interval);
    }
  }, [documents, fetchDocuments]);

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this document?')) return;
    
    try {
      await deleteDocument(id);
      toast.success('Document deleted');
      fetchDocuments();
    } catch (error) {
      toast.error('Failed to delete document');
    }
  };

  const handleReprocess = async (id: number) => {
    try {
      await reprocessDocument(id);
      toast.success('Document queued for reprocessing');
      fetchDocuments();
    } catch (error) {
      toast.error('Failed to reprocess document');
    }
  };

  const totalPages = Math.ceil(total / pageSize);

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Documents</h1>
        <p className="text-slate-500 mt-1">Manage and review your processed documents</p>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex flex-col lg:flex-row gap-4">
          {/* Search */}
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
            <input
              type="text"
              placeholder="Search by filename or vendor..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              className="input pl-10"
            />
          </div>

          {/* Status Filter */}
          <div className="relative">
            <Filter className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
            <select
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value);
                setPage(1);
              }}
              className="input pl-10 pr-8 appearance-none cursor-pointer"
            >
              <option value="">All Status</option>
              <option value="complete">Complete</option>
              <option value="pending">Pending</option>
              <option value="processing">Processing</option>
              <option value="review_required">Review Required</option>
              <option value="error">Error</option>
            </select>
          </div>

          {/* Type Filter */}
          <select
            value={typeFilter}
            onChange={(e) => {
              setTypeFilter(e.target.value);
              setPage(1);
            }}
            className="input appearance-none cursor-pointer"
          >
            <option value="">All Types</option>
            <option value="invoice">Invoice</option>
            <option value="contract">Contract</option>
            <option value="receipt">Receipt</option>
            <option value="unknown">Unknown</option>
          </select>

          {/* Refresh */}
          <button
            onClick={fetchDocuments}
            className="btn-outline flex items-center gap-2"
            disabled={isLoading}
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </div>

      {/* Results info */}
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-500">
          Showing {documents.length} of {total} documents
        </p>
      </div>

      {/* Document Table */}
      <DocumentTable
        documents={documents}
        isLoading={isLoading}
        onDelete={handleDelete}
        onReprocess={handleReprocess}
      />

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2">
          <button
            onClick={() => setPage(p => Math.max(1, p - 1))}
            disabled={page === 1}
            className="btn-outline"
          >
            Previous
          </button>
          <span className="text-sm text-slate-600 px-4">
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => setPage(p => Math.min(totalPages, p + 1))}
            disabled={page === totalPages}
            className="btn-outline"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
