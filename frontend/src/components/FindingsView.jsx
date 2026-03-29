import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { findingsAPI, exportAPI } from '../api/client';
import { Bug, Filter, Download, Eye, XCircle, CheckCircle, Search, Copy, ExternalLink } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

function FilterPanel({ filters, setFilters, stats }) {
  return (
    <div className="card p-6">
      <h3 className="text-lg font-bold text-dark-900 mb-4 flex items-center">
        <Filter className="w-5 h-5 mr-2 text-primary-500" />
        Filters
      </h3>
      
      <div className="space-y-4">
        {/* Severity Filter */}
        <div>
          <label className="block text-sm font-medium text-dark-700 mb-2">
            Severity
          </label>
          <div className="space-y-2">
            {['critical', 'high', 'medium', 'low', 'info'].map((severity) => (
              <label key={severity} className="flex items-center">
                <input
                  type="checkbox"
                  checked={filters.severity.includes(severity)}
                  onChange={(e) => {
                    setFilters({
                      ...filters,
                      severity: e.target.checked
                        ? [...filters.severity, severity]
                        : filters.severity.filter(s => s !== severity)
                    });
                  }}
                  className="w-4 h-4 text-primary-600 rounded"
                />
                <span className={`ml-3 badge badge-${severity}`}>
                  {severity}
                </span>
                <span className="ml-auto text-sm text-dark-500">
                  {stats?.by_severity?.[severity] || 0}
                </span>
              </label>
            ))}
          </div>
        </div>
        
        {/* Type Filter */}
        <div>
          <label className="block text-sm font-medium text-dark-700 mb-2">
            Vulnerability Type
          </label>
          <div className="space-y-2">
            {stats?.by_type && Object.entries(stats.by_type).map(([type, count]) => (
              <label key={type} className="flex items-center">
                <input
                  type="checkbox"
                  checked={filters.types.includes(type)}
                  onChange={(e) => {
                    setFilters({
                      ...filters,
                      types: e.target.checked
                        ? [...filters.types, type]
                        : filters.types.filter(t => t !== type)
                    });
                  }}
                  className="w-4 h-4 text-primary-600 rounded"
                />
                <span className="ml-3 text-sm text-dark-900">
                  {type.replace(/_/g, ' ').toUpperCase()}
                </span>
                <span className="ml-auto text-sm text-dark-500">{count}</span>
              </label>
            ))}
          </div>
        </div>
        
        {/* Additional Filters */}
        <div className="border-t border-dark-200 pt-4">
          <label className="flex items-center mb-2">
            <input
              type="checkbox"
              checked={!filters.includeFalsePositives}
              onChange={(e) => setFilters({
                ...filters,
                includeFalsePositives: !e.target.checked
              })}
              className="w-4 h-4 text-primary-600 rounded"
            />
            <span className="ml-3 text-sm text-dark-900">
              Hide false positives
            </span>
          </label>
          
          <label className="flex items-center">
            <input
              type="checkbox"
              checked={filters.verifiedOnly}
              onChange={(e) => setFilters({
                ...filters,
                verifiedOnly: e.target.checked
              })}
              className="w-4 h-4 text-primary-600 rounded"
            />
            <span className="ml-3 text-sm text-dark-900">
              Verified only
            </span>
          </label>
        </div>
        
        {/* Reset */}
        <button
          onClick={() => setFilters({
            severity: [],
            types: [],
            includeFalsePositives: false,
            verifiedOnly: false,
            search: ''
          })}
          className="btn btn-secondary w-full text-sm"
        >
          Reset Filters
        </button>
      </div>
    </div>
  );
}

function FindingCard({ finding, onUpdate }) {
  const [isExpanded, setIsExpanded] = useState(false);
  
  const copyPayload = () => {
    navigator.clipboard.writeText(finding.payload);
  };
  
  const copyURL = () => {
    navigator.clipboard.writeText(finding.url);
  };
  
  return (
    <div className="card p-6 hover:shadow-xl transition-all">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <div className="flex items-center space-x-2 mb-2">
            <span className={`badge badge-${finding.severity}`}>
              {finding.severity}
            </span>
            <span className="badge bg-dark-200 text-dark-900">
              {finding.vulnerability_type.replace(/_/g, ' ').toUpperCase()}
            </span>
            {finding.verified && (
              <CheckCircle className="w-4 h-4 text-green-500" title="Verified" />
            )}
            {finding.false_positive && (
              <XCircle className="w-4 h-4 text-red-500" title="False Positive" />
            )}
          </div>
          
          <div className="flex items-center space-x-2 text-sm">
            <code className="text-dark-900 truncate max-w-lg">
              {finding.url}
            </code>
            <button onClick={copyURL} className="text-dark-500 hover:text-dark-900">
              <Copy className="w-4 h-4" />
            </button>
            <a 
              href={finding.url} 
              target="_blank" 
              rel="noopener noreferrer"
              className="text-primary-500 hover:text-primary-600"
            >
              <ExternalLink className="w-4 h-4" />
            </a>
          </div>
        </div>
        
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="btn btn-secondary"
        >
          <Eye className="w-4 h-4 mr-2" />
          {isExpanded ? 'Hide' : 'Details'}
        </button>
      </div>
      
      {/* Quick Info */}
      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <p className="text-xs text-dark-500 mb-1">Parameter</p>
          <p className="font-mono text-sm text-dark-900">
            {finding.parameter || 'N/A'}
          </p>
        </div>
        <div>
          <p className="text-xs text-dark-500 mb-1">Confidence</p>
          <div className="flex items-center">
            <div className="flex-1 bg-dark-200 rounded-full h-2 mr-2">
              <div
                className={`h-2 rounded-full ${
                  finding.confidence >= 80 ? 'bg-green-500' :
                  finding.confidence >= 60 ? 'bg-yellow-500' :
                  'bg-red-500'
                }`}
                style={{ width: `${finding.confidence}%` }}
              ></div>
            </div>
            <span className="text-sm font-semibold text-dark-900">
              {finding.confidence}%
            </span>
          </div>
        </div>
      </div>
      
      {/* Payload Preview */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <p className="text-xs font-semibold text-dark-600">PAYLOAD</p>
          <button onClick={copyPayload} className="text-xs text-primary-500 hover:text-primary-600">
            <Copy className="w-3 h-3 inline mr-1" />
            Copy
          </button>
        </div>
        <div className="bg-dark-50 p-3 rounded border border-dark-200">
          <code className="text-sm text-dark-900 break-all">
            {finding.payload}
          </code>
        </div>
      </div>
      
      {/* Expanded Details */}
      {isExpanded && (
        <div className="border-t border-dark-200 pt-4 space-y-4">
          {finding.evidence && (
            <div>
              <p className="text-xs font-semibold text-dark-600 mb-2">EVIDENCE</p>
              <pre className="bg-dark-50 p-3 rounded text-xs overflow-x-auto">
                {finding.evidence}
              </pre>
            </div>
          )}
          
          {finding.request_raw && (
            <div>
              <p className="text-xs font-semibold text-dark-600 mb-2">REQUEST</p>
              <pre className="bg-dark-50 p-3 rounded text-xs overflow-x-auto max-h-48">
                {finding.request_raw}
              </pre>
            </div>
          )}
          
          {finding.metadata && (
            <div>
              <p className="text-xs font-semibold text-dark-600 mb-2">METADATA</p>
              <pre className="bg-dark-50 p-3 rounded text-xs overflow-x-auto">
                {JSON.stringify(finding.metadata, null, 2)}
              </pre>
            </div>
          )}
          
          {/* Actions */}
          <div className="flex space-x-2 pt-2">
            <button
              onClick={() => onUpdate(finding.id, { 
                false_positive: !finding.false_positive 
              })}
              className={`btn ${finding.false_positive ? 'btn-secondary' : 'btn-danger'} text-sm`}
            >
              {finding.false_positive ? 'Mark Valid' : 'Mark False Positive'}
            </button>
            
            <button
              onClick={() => onUpdate(finding.id, { 
                verified: !finding.verified 
              })}
              className={`btn ${finding.verified ? 'btn-secondary' : 'btn-primary'} text-sm`}
            >
              {finding.verified ? 'Unverify' : 'Mark Verified'}
            </button>
          </div>
        </div>
      )}
      
      {/* Footer */}
      <p className="text-xs text-dark-500 mt-4">
        Discovered {formatDistanceToNow(new Date(finding.discovered_at), { addSuffix: true })}
      </p>
    </div>
  );
}

function ExportModal({ isOpen, onClose, filters }) {
  const [exportFormat, setExportFormat] = useState('json');
  const [isExporting, setIsExporting] = useState(false);
  
  const handleExport = async () => {
    setIsExporting(true);
    try {
      const response = await exportAPI.export({
        format: exportFormat,
        include_false_positives: filters.includeFalsePositives,
        severity_filter: filters.severity.length > 0 ? filters.severity : null,
      });
      
      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      
      const extension = {
        json: 'json',
        markdown: 'md',
        http: 'txt',
        csv: 'csv'
      }[exportFormat];
      
      link.setAttribute('download', `findings.${extension}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      
      onClose();
    } catch (error) {
      alert('Export failed: ' + error.message);
    } finally {
      setIsExporting(false);
    }
  };
  
  if (!isOpen) return null;
  
  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={onClose}>
      <div className="card p-6 max-w-md w-full mx-4" onClick={(e) => e.stopPropagation()}>
        <h2 className="text-2xl font-bold text-dark-900 mb-6">Export Findings</h2>
        
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-dark-700 mb-2">
              Export Format
            </label>
            <div className="space-y-2">
              {[
                { value: 'json', label: 'JSON (Structured Data)', desc: 'Machine-readable format' },
                { value: 'markdown', label: 'Markdown Report', desc: 'Bug bounty submission' },
                { value: 'http', label: 'HTTP Requests', desc: 'For Burp Suite / Caido' },
                { value: 'csv', label: 'CSV', desc: 'Spreadsheet import' },
              ].map((format) => (
                <label
                  key={format.value}
                  className="flex items-start p-3 rounded-lg border cursor-pointer hover:bg-dark-50"
                >
                  <input
                    type="radio"
                    name="format"
                    value={format.value}
                    checked={exportFormat === format.value}
                    onChange={(e) => setExportFormat(e.target.value)}
                    className="w-4 h-4 mt-1 text-primary-600"
                  />
                  <div className="ml-3">
                    <p className="font-semibold text-dark-900">{format.label}</p>
                    <p className="text-xs text-dark-500">{format.desc}</p>
                  </div>
                </label>
              ))}
            </div>
          </div>
          
          <div className="flex justify-end space-x-3 pt-4">
            <button
              onClick={onClose}
              className="btn btn-secondary"
              disabled={isExporting}
            >
              Cancel
            </button>
            <button
              onClick={handleExport}
              className="btn btn-primary"
              disabled={isExporting}
            >
              <Download className="w-4 h-4 mr-2" />
              {isExporting ? 'Exporting...' : 'Export'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function FindingsView() {
  const queryClient = useQueryClient();
  const [filters, setFilters] = useState({
    severity: [],
    types: [],
    includeFalsePositives: false,
    verifiedOnly: false,
    search: ''
  });
  const [isExportModalOpen, setIsExportModalOpen] = useState(false);
  
  const { data: stats } = useQuery({
    queryKey: ['findings-stats'],
    queryFn: async () => {
      const response = await findingsAPI.stats();
      return response.data;
    },
  });
  
  const { data: findings, isLoading } = useQuery({
    queryKey: ['findings', filters],
    queryFn: async () => {
      const params = {
        include_false_positives: filters.includeFalsePositives,
      };
      
      if (filters.severity.length > 0) {
        params.severity = filters.severity[0]; // API takes single value
      }
      
      const response = await findingsAPI.list(params);
      
      // Client-side filtering for advanced filters
      let filtered = response.data;
      
      if (filters.types.length > 0) {
        filtered = filtered.filter(f => 
          filters.types.includes(f.vulnerability_type)
        );
      }
      
      if (filters.verifiedOnly) {
        filtered = filtered.filter(f => f.verified);
      }
      
      if (filters.search) {
        const search = filters.search.toLowerCase();
        filtered = filtered.filter(f =>
          f.url.toLowerCase().includes(search) ||
          f.payload.toLowerCase().includes(search) ||
          (f.parameter && f.parameter.toLowerCase().includes(search))
        );
      }
      
      return filtered;
    },
  });
  
  const updateMutation = useMutation({
    mutationFn: ({ id, data }) => findingsAPI.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries(['findings']);
      queryClient.invalidateQueries(['findings-stats']);
    },
  });
  
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-pulse text-dark-500">Loading findings...</div>
      </div>
    );
  }
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold text-dark-900 mb-2">Findings</h1>
          <p className="text-dark-500">
            {findings?.length || 0} vulnerabilities discovered
          </p>
        </div>
        <button
          onClick={() => setIsExportModalOpen(true)}
          className="btn btn-primary flex items-center"
        >
          <Download className="w-5 h-5 mr-2" />
          Export
        </button>
      </div>
      
      {/* Search */}
      <div className="card p-4">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-dark-500 w-5 h-5" />
          <input
            type="text"
            placeholder="Search by URL, payload, or parameter..."
            className="input w-full pl-10"
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
          />
        </div>
      </div>
      
      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        {/* Filters Sidebar */}
        <div className="lg:col-span-1">
          <FilterPanel 
            filters={filters} 
            setFilters={setFilters}
            stats={stats}
          />
        </div>
        
        {/* Findings List */}
        <div className="lg:col-span-3">
          {findings && findings.length > 0 ? (
            <div className="space-y-4">
              {findings.map((finding) => (
                <FindingCard
                  key={finding.id}
                  finding={finding}
                  onUpdate={(id, data) => updateMutation.mutate({ id, data })}
                />
              ))}
            </div>
          ) : (
            <div className="card p-12 text-center">
              <Bug className="w-16 h-16 text-dark-400 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-dark-600 mb-2">
                No findings match your filters
              </h3>
              <p className="text-dark-500">
                Try adjusting your filters or run a new scan
              </p>
            </div>
          )}
        </div>
      </div>
      
      <ExportModal
        isOpen={isExportModalOpen}
        onClose={() => setIsExportModalOpen(false)}
        filters={filters}
      />
    </div>
  );
}
