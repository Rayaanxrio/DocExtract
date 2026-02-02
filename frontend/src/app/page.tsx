'use client';

import Link from 'next/link';
import { FileText, Upload, Zap, Shield, ArrowRight, CheckCircle } from 'lucide-react';

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <FileText className="w-8 h-8 text-primary-600" />
              <span className="text-xl font-bold text-slate-900">DocExtract</span>
            </div>
            <div className="flex items-center gap-4">
              <Link 
                href="/dashboard" 
                className="text-slate-600 hover:text-slate-900 font-medium transition-colors"
              >
                Dashboard
              </Link>
              <Link 
                href="/dashboard/upload" 
                className="btn-primary flex items-center gap-2"
              >
                <Upload className="w-4 h-4" />
                Get Started
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center animate-fade-in">
            <h1 className="text-5xl sm:text-6xl font-bold text-slate-900 mb-6">
              Intelligent Document
              <span className="text-primary-600 block">Processing</span>
            </h1>
            <p className="text-xl text-slate-600 max-w-2xl mx-auto mb-10">
              Upload your business documents and let AI automatically extract structured data. 
              Invoices, contracts, receipts — all processed locally with zero cloud dependencies.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link 
                href="/dashboard/upload" 
                className="btn-primary text-lg px-8 py-3 flex items-center justify-center gap-2"
              >
                Start Processing
                <ArrowRight className="w-5 h-5" />
              </Link>
              <Link 
                href="/dashboard" 
                className="btn-outline text-lg px-8 py-3"
              >
                View Dashboard
              </Link>
            </div>
          </div>

          {/* Features */}
          <div className="mt-24 grid md:grid-cols-3 gap-8">
            <div className="card card-hover animate-slide-up" style={{ animationDelay: '0.1s' }}>
              <div className="w-12 h-12 bg-primary-100 rounded-xl flex items-center justify-center mb-4">
                <Zap className="w-6 h-6 text-primary-600" />
              </div>
              <h3 className="text-xl font-semibold text-slate-900 mb-2">AI-Powered Extraction</h3>
              <p className="text-slate-600">
                Local LLM analyzes your documents and extracts key fields automatically with high accuracy.
              </p>
            </div>

            <div className="card card-hover animate-slide-up" style={{ animationDelay: '0.2s' }}>
              <div className="w-12 h-12 bg-green-100 rounded-xl flex items-center justify-center mb-4">
                <Shield className="w-6 h-6 text-green-600" />
              </div>
              <h3 className="text-xl font-semibold text-slate-900 mb-2">100% Local Processing</h3>
              <p className="text-slate-600">
                All processing happens on your machine. Your sensitive documents never leave your infrastructure.
              </p>
            </div>

            <div className="card card-hover animate-slide-up" style={{ animationDelay: '0.3s' }}>
              <div className="w-12 h-12 bg-purple-100 rounded-xl flex items-center justify-center mb-4">
                <FileText className="w-6 h-6 text-purple-600" />
              </div>
              <h3 className="text-xl font-semibold text-slate-900 mb-2">Multiple Formats</h3>
              <p className="text-slate-600">
                Support for PDF, JPG, and PNG files. Process invoices, contracts, and receipts.
              </p>
            </div>
          </div>

          {/* Capabilities */}
          <div className="mt-24">
            <h2 className="text-3xl font-bold text-slate-900 text-center mb-12">
              What DocExtract Can Do
            </h2>
            <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">
              {[
                'Extract invoice numbers, dates, and amounts',
                'Identify vendors and parties from contracts',
                'Process receipts and extract line items',
                'Batch process up to 20 documents at once',
                'Group documents by type, vendor, or date',
                'Export data as CSV or JSON',
                'Review and edit extracted fields',
                'Confidence scoring for quality assurance',
              ].map((item, index) => (
                <div 
                  key={index}
                  className="flex items-center gap-3 p-4 bg-white rounded-xl shadow-soft"
                >
                  <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
                  <span className="text-slate-700">{item}</span>
                </div>
              ))}
            </div>
          </div>

          {/* CTA */}
          <div className="mt-24 card bg-gradient-to-r from-primary-600 to-primary-700 text-white text-center">
            <h2 className="text-3xl font-bold mb-4">Ready to Get Started?</h2>
            <p className="text-primary-100 mb-8 max-w-xl mx-auto">
              Upload your first document and see the magic of AI-powered document processing.
            </p>
            <Link 
              href="/dashboard/upload" 
              className="inline-flex items-center gap-2 bg-white text-primary-600 px-8 py-3 rounded-xl font-semibold hover:bg-primary-50 transition-colors"
            >
              <Upload className="w-5 h-5" />
              Upload Documents
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <FileText className="w-6 h-6 text-primary-600" />
              <span className="font-semibold text-slate-900">DocExtract</span>
            </div>
            <p className="text-slate-500 text-sm">
              © 2026 DocExtract. All processing is done locally.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
