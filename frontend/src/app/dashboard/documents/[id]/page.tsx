'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { 
  ArrowLeft, 
  Save, 
  CheckCircle, 
  RefreshCw, 
  FileText,
  Calendar,
  DollarSign,
  Building2,
  Loader2
} from 'lucide-react';
import { getDocument, updateDocument, verifyDocument, reprocessDocument, Document } from '@/lib/api';
import { 
  cn, 
  formatDate, 
  formatDateTime, 
  formatFileSize, 
  getStatusColor, 
  getStatusLabel,
  getConfidenceColor,
  getDocumentTypeColor
} from '@/lib/utils';
import toast from 'react-hot-toast';

export default function DocumentDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [document, setDocument] = useState<Document | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [editedFields, setEditedFields] = useState<Record<string, any>>({});

  const documentId = Number(params.id);

  const fetchDocument = async () => {
    setIsLoading(true);
    try {
      const data = await getDocument(documentId);
      setDocument(data);
      setEditedFields(data.extracted_fields || {});
    } catch (error) {
      toast.error('Failed to load document');
      router.push('/dashboard/documents');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (documentId) {
      fetchDocument();
    }
  }, [documentId]);

  // Auto-refresh for processing documents
  useEffect(() => {
    if (document?.status === 'processing' || document?.status === 'pending') {
      const interval = setInterval(fetchDocument, 3000);
      return () => clearInterval(interval);
    }
  }, [document?.status]);

  const handleFieldChange = (key: string, value: any) => {
    setEditedFields(prev => ({
      ...prev,
      [key]: value
    }));
  };

  const handleSave = async () => {
    if (!document) return;
    
    setIsSaving(true);
    try {
      await updateDocument(documentId, {
        extracted_fields: editedFields,
        vendor: editedFields.vendor || document.vendor,
        total_amount: editedFields.total_amount ? parseFloat(editedFields.total_amount) : document.total_amount,
      });
      toast.success('Changes saved');
      fetchDocument();
    } catch (error) {
      toast.error('Failed to save changes');
    } finally {
      setIsSaving(false);
    }
  };

  const handleVerify = async () => {
    if (!document) return;
    
    try {
      await verifyDocument(documentId);
      toast.success('Document verified');
      fetchDocument();
    } catch (error) {
      toast.error('Failed to verify document');
    }
  };

  const handleReprocess = async () => {
    if (!document) return;
    
    try {
      await reprocessDocument(documentId);
      toast.success('Document queued for reprocessing');
      fetchDocument();
    } catch (error) {
      toast.error('Failed to reprocess document');
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <Loader2 className="w-8 h-8 animate-spin text-primary-600" />
      </div>
    );
  }

  if (!document) {
    return null;
  }

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link
            href="/dashboard/documents"
            className="p-2 hover:bg-slate-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5" />
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Document Review</h1>
            <p className="text-slate-500">{document.original_filename}</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleReprocess}
            className="btn-outline flex items-center gap-2"
            disabled={document.status === 'processing'}
          >
            <RefreshCw className="w-4 h-4" />
            Reprocess
          </button>
          <button
            onClick={handleSave}
            className="btn-secondary flex items-center gap-2"
            disabled={isSaving}
          >
            {isSaving ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
            Save Changes
          </button>
          {!document.is_verified && (
            <button
              onClick={handleVerify}
              className="btn-primary flex items-center gap-2"
            >
              <CheckCircle className="w-4 h-4" />
              Mark as Verified
            </button>
          )}
        </div>
      </div>

      <div className="grid lg:grid-cols-3 gap-6">
        {/* Document Info */}
        <div className="lg:col-span-2 space-y-6">
          {/* Status Card */}
          <div className="card">
            <div className="flex flex-wrap items-center gap-4">
              <span className={cn('badge text-sm', getStatusColor(document.status))}>
                {getStatusLabel(document.status)}
              </span>
              <span className={cn('badge text-sm capitalize', getDocumentTypeColor(document.document_type))}>
                {document.document_type}
              </span>
              <span className={cn('badge text-sm', getConfidenceColor(document.confidence_score))}>
                {document.confidence_score.toFixed(0)}% Confidence
              </span>
              {document.is_verified && (
                <span className="badge badge-green text-sm flex items-center gap-1">
                  <CheckCircle className="w-3 h-3" />
                  Verified
                </span>
              )}
            </div>
          </div>

          {/* Extracted Fields */}
          <div className="card">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Extracted Fields</h2>
            
            <div className="grid sm:grid-cols-2 gap-4">
              {/* Vendor */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  <Building2 className="w-4 h-4 inline-block mr-1" />
                  Vendor / Party
                </label>
                <input
                  type="text"
                  value={editedFields.vendor || ''}
                  onChange={(e) => handleFieldChange('vendor', e.target.value)}
                  className="input"
                  placeholder="Enter vendor name"
                />
              </div>

              {/* Date */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  <Calendar className="w-4 h-4 inline-block mr-1" />
                  Date
                </label>
                <input
                  type="text"
                  value={editedFields.date || ''}
                  onChange={(e) => handleFieldChange('date', e.target.value)}
                  className="input"
                  placeholder="Enter date"
                />
              </div>

              {/* Amount */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  <DollarSign className="w-4 h-4 inline-block mr-1" />
                  Total Amount
                </label>
                <input
                  type="text"
                  value={editedFields.total_amount || ''}
                  onChange={(e) => handleFieldChange('total_amount', e.target.value)}
                  className="input"
                  placeholder="Enter amount"
                />
              </div>

              {/* Invoice Number / Contract ID */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">
                  <FileText className="w-4 h-4 inline-block mr-1" />
                  {document.document_type === 'contract' ? 'Contract ID' : 'Invoice Number'}
                </label>
                <input
                  type="text"
                  value={editedFields.invoice_number || editedFields.contract_id || ''}
                  onChange={(e) => handleFieldChange('invoice_number', e.target.value)}
                  className="input"
                  placeholder="Enter number/ID"
                />
              </div>
            </div>

            {/* Additional Fields */}
            {Object.entries(editedFields)
              .filter(([key]) => !['vendor', 'date', 'total_amount', 'invoice_number', 'contract_id'].includes(key))
              .length > 0 && (
              <div className="mt-6">
                <h3 className="text-sm font-medium text-slate-700 mb-3">Additional Fields</h3>
                <div className="grid sm:grid-cols-2 gap-4">
                  {Object.entries(editedFields)
                    .filter(([key]) => !['vendor', 'date', 'total_amount', 'invoice_number', 'contract_id'].includes(key))
                    .map(([key, value]) => (
                      <div key={key}>
                        <label className="block text-sm text-slate-600 mb-1 capitalize">
                          {key.replace(/_/g, ' ')}
                        </label>
                        <input
                          type="text"
                          value={typeof value === 'string' ? value : JSON.stringify(value)}
                          onChange={(e) => handleFieldChange(key, e.target.value)}
                          className="input text-sm"
                        />
                      </div>
                    ))}
                </div>
              </div>
            )}
          </div>

          {/* OCR Text */}
          <div className="card">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">Original OCR Text</h2>
            <div className="bg-slate-50 rounded-xl p-4 max-h-96 overflow-y-auto">
              <pre className="text-sm text-slate-700 whitespace-pre-wrap font-mono">
                {document.ocr_text || 'No OCR text available'}
              </pre>
            </div>
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* File Info */}
          <div className="card">
            <h3 className="text-sm font-semibold text-slate-900 mb-4">File Information</h3>
            <dl className="space-y-3 text-sm">
              <div className="flex justify-between">
                <dt className="text-slate-500">File Type</dt>
                <dd className="text-slate-900 font-medium uppercase">{document.file_type}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">File Size</dt>
                <dd className="text-slate-900 font-medium">{formatFileSize(document.file_size)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Uploaded</dt>
                <dd className="text-slate-900 font-medium">{formatDateTime(document.created_at)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-slate-500">Processed</dt>
                <dd className="text-slate-900 font-medium">{formatDateTime(document.processed_at)}</dd>
              </div>
              {document.verified_at && (
                <div className="flex justify-between">
                  <dt className="text-slate-500">Verified</dt>
                  <dd className="text-slate-900 font-medium">{formatDateTime(document.verified_at)}</dd>
                </div>
              )}
            </dl>
          </div>

          {/* Error Message */}
          {document.error_message && (
            <div className="card bg-red-50 border border-red-200">
              <h3 className="text-sm font-semibold text-red-900 mb-2">Error</h3>
              <p className="text-sm text-red-700">{document.error_message}</p>
            </div>
          )}

          {/* Raw JSON */}
          <div className="card">
            <h3 className="text-sm font-semibold text-slate-900 mb-4">Raw Extracted Data</h3>
            <div className="bg-slate-50 rounded-xl p-4 max-h-64 overflow-y-auto">
              <pre className="text-xs text-slate-600 whitespace-pre-wrap">
                {JSON.stringify(document.extracted_fields, null, 2)}
              </pre>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
