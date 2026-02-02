'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, File, X, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import { cn, formatFileSize } from '@/lib/utils';
import { uploadFiles, UploadResponse } from '@/lib/api';
import toast from 'react-hot-toast';

interface FileWithStatus {
  file: File;
  status: 'pending' | 'uploading' | 'success' | 'error';
  response?: UploadResponse;
  error?: string;
}

interface FileUploadProps {
  onUploadComplete?: () => void;
}

export default function FileUpload({ onUploadComplete }: FileUploadProps) {
  const [files, setFiles] = useState<FileWithStatus[]>([]);
  const [isUploading, setIsUploading] = useState(false);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const newFiles: FileWithStatus[] = acceptedFiles.map(file => ({
      file,
      status: 'pending',
    }));
    setFiles(prev => [...prev, ...newFiles]);
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
    },
    maxFiles: 20,
    maxSize: 50 * 1024 * 1024, // 50MB
  });

  const removeFile = (index: number) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleUpload = async () => {
    if (files.length === 0) return;

    setIsUploading(true);
    
    // Mark all files as uploading
    setFiles(prev => prev.map(f => ({ ...f, status: 'uploading' as const })));

    try {
      const filesToUpload = files.map(f => f.file);
      const result = await uploadFiles(filesToUpload);

      // Update file statuses based on response
      setFiles(prev => prev.map((f, index) => {
        const response = result.documents[index];
        if (response) {
          return {
            ...f,
            status: response.status === 'error' ? 'error' : 'success',
            response,
            error: response.status === 'error' ? response.message : undefined,
          };
        }
        return f;
      }));

      toast.success(`Uploaded ${result.successful} of ${result.total} files`);
      
      if (onUploadComplete) {
        onUploadComplete();
      }
    } catch (error) {
      toast.error('Upload failed. Please try again.');
      setFiles(prev => prev.map(f => ({
        ...f,
        status: 'error',
        error: 'Upload failed',
      })));
    } finally {
      setIsUploading(false);
    }
  };

  const clearCompleted = () => {
    setFiles(prev => prev.filter(f => f.status !== 'success'));
  };

  const clearAll = () => {
    setFiles([]);
  };

  const pendingCount = files.filter(f => f.status === 'pending').length;
  const successCount = files.filter(f => f.status === 'success').length;
  const errorCount = files.filter(f => f.status === 'error').length;

  return (
    <div className="space-y-6">
      {/* Drop zone */}
      <div
        {...getRootProps()}
        className={cn(
          'border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-colors',
          isDragActive 
            ? 'border-primary-500 bg-primary-50'
            : 'border-slate-300 hover:border-primary-400 hover:bg-slate-50'
        )}
      >
        <input {...getInputProps()} />
        <Upload className={cn(
          'w-12 h-12 mx-auto mb-4',
          isDragActive ? 'text-primary-600' : 'text-slate-400'
        )} />
        <p className="text-lg font-medium text-slate-700 mb-2">
          {isDragActive ? 'Drop files here...' : 'Drag & drop files here'}
        </p>
        <p className="text-sm text-slate-500 mb-4">
          or click to browse your computer
        </p>
        <p className="text-xs text-slate-400">
          Supports PDF, JPG, PNG • Max 20 files • Max 50MB per file
        </p>
      </div>

      {/* File list */}
      {files.length > 0 && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-medium text-slate-900">
              Files ({files.length})
            </h3>
            <div className="flex gap-2">
              {successCount > 0 && (
                <button
                  onClick={clearCompleted}
                  className="text-sm text-slate-600 hover:text-slate-900"
                >
                  Clear completed
                </button>
              )}
              <button
                onClick={clearAll}
                className="text-sm text-red-600 hover:text-red-700"
              >
                Clear all
              </button>
            </div>
          </div>

          <div className="space-y-2 max-h-80 overflow-y-auto">
            {files.map((fileStatus, index) => (
              <div
                key={index}
                className={cn(
                  'flex items-center gap-3 p-3 rounded-xl transition-colors',
                  fileStatus.status === 'success' && 'bg-green-50',
                  fileStatus.status === 'error' && 'bg-red-50',
                  (fileStatus.status === 'pending' || fileStatus.status === 'uploading') && 'bg-slate-50'
                )}
              >
                <div className="flex-shrink-0">
                  {fileStatus.status === 'uploading' && (
                    <Loader2 className="w-5 h-5 text-primary-600 animate-spin" />
                  )}
                  {fileStatus.status === 'success' && (
                    <CheckCircle className="w-5 h-5 text-green-600" />
                  )}
                  {fileStatus.status === 'error' && (
                    <AlertCircle className="w-5 h-5 text-red-600" />
                  )}
                  {fileStatus.status === 'pending' && (
                    <File className="w-5 h-5 text-slate-400" />
                  )}
                </div>

                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-slate-900 truncate">
                    {fileStatus.file.name}
                  </p>
                  <p className="text-xs text-slate-500">
                    {formatFileSize(fileStatus.file.size)}
                    {fileStatus.error && (
                      <span className="text-red-600 ml-2">• {fileStatus.error}</span>
                    )}
                    {fileStatus.response?.status === 'pending' && (
                      <span className="text-primary-600 ml-2">• Queued for processing</span>
                    )}
                  </p>
                </div>

                {fileStatus.status === 'pending' && (
                  <button
                    onClick={() => removeFile(index)}
                    className="p-1 hover:bg-slate-200 rounded-lg transition-colors"
                  >
                    <X className="w-4 h-4 text-slate-500" />
                  </button>
                )}
              </div>
            ))}
          </div>

          {/* Summary and upload button */}
          <div className="flex items-center justify-between pt-4 border-t border-slate-200">
            <div className="text-sm text-slate-600">
              {pendingCount > 0 && <span>{pendingCount} pending</span>}
              {successCount > 0 && <span className="ml-3 text-green-600">{successCount} uploaded</span>}
              {errorCount > 0 && <span className="ml-3 text-red-600">{errorCount} failed</span>}
            </div>
            
            <button
              onClick={handleUpload}
              disabled={pendingCount === 0 || isUploading}
              className="btn-primary flex items-center gap-2"
            >
              {isUploading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Uploading...
                </>
              ) : (
                <>
                  <Upload className="w-4 h-4" />
                  Upload {pendingCount} {pendingCount === 1 ? 'file' : 'files'}
                </>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
