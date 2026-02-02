'use client';

import { useState } from 'react';
import { Download, FileJson, FileSpreadsheet, Loader2, CheckCircle } from 'lucide-react';
import { exportAsJSON, exportAsCSV } from '@/lib/api';
import { downloadBlob } from '@/lib/utils';
import toast from 'react-hot-toast';

export default function ExportPage() {
  const [format, setFormat] = useState<'json' | 'csv'>('json');
  const [typeFilter, setTypeFilter] = useState<string>('');
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [isExporting, setIsExporting] = useState(false);
  const [lastExport, setLastExport] = useState<string | null>(null);

  const handleExport = async () => {
    setIsExporting(true);
    try {
      const params = {
        document_type: typeFilter || undefined,
        status: statusFilter || undefined,
      };

      let response;
      let filename;
      
      if (format === 'json') {
        response = await exportAsJSON(params);
        filename = `docextract_export_${new Date().toISOString().split('T')[0]}.json`;
      } else {
        response = await exportAsCSV(params);
        filename = `docextract_export_${new Date().toISOString().split('T')[0]}.csv`;
      }

      downloadBlob(response.data, filename);
      setLastExport(filename);
      toast.success('Export completed successfully');
    } catch (error) {
      toast.error('Export failed. Please try again.');
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Export Data</h1>
        <p className="text-slate-500 mt-1">Download your processed documents as CSV or JSON</p>
      </div>

      {/* Export Options */}
      <div className="card">
        <h2 className="text-lg font-semibold text-slate-900 mb-6">Export Format</h2>
        
        <div className="grid sm:grid-cols-2 gap-4 mb-6">
          <button
            onClick={() => setFormat('json')}
            className={`p-4 rounded-xl border-2 transition-all ${
              format === 'json'
                ? 'border-primary-500 bg-primary-50'
                : 'border-slate-200 hover:border-slate-300'
            }`}
          >
            <FileJson className={`w-8 h-8 mb-2 ${format === 'json' ? 'text-primary-600' : 'text-slate-400'}`} />
            <h3 className="font-semibold text-slate-900">JSON</h3>
            <p className="text-sm text-slate-500 mt-1">Structured data format, ideal for APIs</p>
          </button>

          <button
            onClick={() => setFormat('csv')}
            className={`p-4 rounded-xl border-2 transition-all ${
              format === 'csv'
                ? 'border-primary-500 bg-primary-50'
                : 'border-slate-200 hover:border-slate-300'
            }`}
          >
            <FileSpreadsheet className={`w-8 h-8 mb-2 ${format === 'csv' ? 'text-primary-600' : 'text-slate-400'}`} />
            <h3 className="font-semibold text-slate-900">CSV</h3>
            <p className="text-sm text-slate-500 mt-1">Spreadsheet format, opens in Excel</p>
          </button>
        </div>

        {/* Filters */}
        <div className="border-t border-slate-100 pt-6">
          <h3 className="text-sm font-medium text-slate-700 mb-4">Filter Documents (Optional)</h3>
          
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm text-slate-600 mb-1">Document Type</label>
              <select
                value={typeFilter}
                onChange={(e) => setTypeFilter(e.target.value)}
                className="input"
              >
                <option value="">All Types</option>
                <option value="invoice">Invoice</option>
                <option value="contract">Contract</option>
                <option value="receipt">Receipt</option>
                <option value="unknown">Unknown</option>
              </select>
            </div>

            <div>
              <label className="block text-sm text-slate-600 mb-1">Status</label>
              <select
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="input"
              >
                <option value="">All Status</option>
                <option value="complete">Complete</option>
                <option value="review_required">Review Required</option>
                <option value="error">Error</option>
              </select>
            </div>
          </div>
        </div>

        {/* Export Button */}
        <div className="mt-6 pt-6 border-t border-slate-100">
          <button
            onClick={handleExport}
            disabled={isExporting}
            className="btn-primary w-full flex items-center justify-center gap-2"
          >
            {isExporting ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Exporting...
              </>
            ) : (
              <>
                <Download className="w-5 h-5" />
                Export as {format.toUpperCase()}
              </>
            )}
          </button>
        </div>

        {/* Last Export */}
        {lastExport && (
          <div className="mt-4 p-4 bg-green-50 rounded-xl flex items-center gap-3">
            <CheckCircle className="w-5 h-5 text-green-600" />
            <div>
              <p className="text-sm font-medium text-green-800">Export completed</p>
              <p className="text-xs text-green-600">{lastExport}</p>
            </div>
          </div>
        )}
      </div>

      {/* Info Card */}
      <div className="card bg-slate-50">
        <h3 className="font-semibold text-slate-900 mb-3">Export Information</h3>
        <ul className="space-y-2 text-sm text-slate-600">
          <li className="flex items-start gap-2">
            <span className="text-primary-600">•</span>
            <span>JSON format includes all extracted fields and metadata</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-primary-600">•</span>
            <span>CSV format flattens data for easy spreadsheet analysis</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-primary-600">•</span>
            <span>Use filters to export specific document types or statuses</span>
          </li>
          <li className="flex items-start gap-2">
            <span className="text-primary-600">•</span>
            <span>All data is exported from your local database</span>
          </li>
        </ul>
      </div>
    </div>
  );
}
