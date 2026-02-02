'use client';

import { useRouter } from 'next/navigation';
import FileUpload from '@/components/FileUpload';

export default function UploadPage() {
  const router = useRouter();

  const handleUploadComplete = () => {
    // Redirect to documents page after a short delay
    setTimeout(() => {
      router.push('/dashboard/documents');
    }, 2000);
  };

  return (
    <div className="max-w-3xl mx-auto animate-fade-in">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900">Upload Documents</h1>
        <p className="text-slate-500 mt-1">
          Upload your business documents for AI-powered extraction
        </p>
      </div>

      <div className="card">
        <FileUpload onUploadComplete={handleUploadComplete} />
      </div>

      {/* Instructions */}
      <div className="mt-8 card bg-slate-50">
        <h3 className="font-semibold text-slate-900 mb-4">Processing Information</h3>
        <ul className="space-y-3 text-sm text-slate-600">
          <li className="flex items-start gap-3">
            <span className="w-6 h-6 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center flex-shrink-0 text-xs font-medium">1</span>
            <span>Upload your PDF, JPG, or PNG files (up to 20 files at once)</span>
          </li>
          <li className="flex items-start gap-3">
            <span className="w-6 h-6 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center flex-shrink-0 text-xs font-medium">2</span>
            <span>OCR technology extracts text from your documents</span>
          </li>
          <li className="flex items-start gap-3">
            <span className="w-6 h-6 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center flex-shrink-0 text-xs font-medium">3</span>
            <span>Local AI analyzes the text and extracts structured data</span>
          </li>
          <li className="flex items-start gap-3">
            <span className="w-6 h-6 bg-primary-100 text-primary-700 rounded-full flex items-center justify-center flex-shrink-0 text-xs font-medium">4</span>
            <span>Review, edit, and export your extracted data</span>
          </li>
        </ul>
      </div>
    </div>
  );
}
