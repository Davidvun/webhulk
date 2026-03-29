import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { projectsAPI, scansAPI } from '../api/client';
import { Play, Pause, ArrowLeft, Zap, Settings2, Terminal } from 'lucide-react';

function ScanConfigForm({ onSubmit, isPending }) {
  const [config, setConfig] = useState({
    name: `Scan ${new Date().toLocaleString()}`,
    profile: 'quick',
    modules: ['xss'],
    customConfig: {
      subdomain_enumeration: false,
      active_scan: true,
      max_depth: 3,
      threads: 10,
    },
  });
  
  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit({
      name: config.name,
      profile: config.profile,
      modules: config.modules,
      config: config.customConfig,
    });
  };
  
  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-dark-700 mb-2">
          Scan Name
        </label>
        <input
          type="text"
          className="input w-full"
          value={config.name}
          onChange={(e) => setConfig({ ...config, name: e.target.value })}
          required
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-dark-700 mb-2">
          Scan Profile
        </label>
        <div className="grid grid-cols-2 gap-3">
          {['quick', 'deep'].map((profile) => (
            <button
              key={profile}
              type="button"
              onClick={() => setConfig({ ...config, profile })}
              className={`p-4 rounded-lg border-2 transition-all ${
                config.profile === profile
                  ? 'border-primary-500 bg-primary-500/10'
                  : 'border-dark-200 hover:border-dark-300'
              }`}
            >
              <p className="font-semibold text-dark-900 capitalize">{profile}</p>
              <p className="text-xs text-dark-500 mt-1">
                {profile === 'quick' 
                  ? 'Fast scan, essential checks' 
                  : 'Comprehensive, deep crawl'}
              </p>
            </button>
          ))}
        </div>
      </div>
      
      <div>
        <label className="block text-sm font-medium text-dark-700 mb-2">
          Vulnerability Modules
        </label>
        <div className="space-y-2">
          {[
            { id: 'xss', label: 'XSS (Cross-Site Scripting)', ready: true },
            { id: 'sqli', label: 'SQL Injection', ready: false },
            { id: 'ssrf', label: 'SSRF', ready: false },
          ].map((module) => (
            <label
              key={module.id}
              className={`flex items-center p-3 rounded-lg border ${
                module.ready ? 'cursor-pointer hover:bg-dark-50' : 'opacity-50'
              }`}
            >
              <input
                type="checkbox"
                checked={config.modules.includes(module.id)}
                onChange={(e) => {
                  if (!module.ready) return;
                  setConfig({
                    ...config,
                    modules: e.target.checked
                      ? [...config.modules, module.id]
                      : config.modules.filter(m => m !== module.id),
                  });
                }}
                disabled={!module.ready}
                className="w-4 h-4 text-primary-600 rounded"
              />
              <span className="ml-3 text-dark-900">
                {module.label}
                {!module.ready && <span className="text-xs text-yellow-600 ml-2">(Coming Soon)</span>}
              </span>
            </label>
          ))}
        </div>
      </div>
      
      <div className="border-t border-dark-200 pt-6">
        <label className="flex items-center mb-4">
          <input
            type="checkbox"
            checked={config.customConfig.subdomain_enumeration}
            onChange={(e) => setConfig({
              ...config,
              customConfig: { ...config.customConfig, subdomain_enumeration: e.target.checked }
            })}
            className="w-4 h-4 text-primary-600 rounded"
          />
          <span className="ml-3 text-dark-900">Enable subdomain enumeration</span>
        </label>
        
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-dark-700 mb-1">Max Depth</label>
            <input
              type="number"
              min="1"
              max="10"
              className="input w-full"
              value={config.customConfig.max_depth}
              onChange={(e) => setConfig({
                ...config,
                customConfig: { ...config.customConfig, max_depth: parseInt(e.target.value) }
              })}
            />
          </div>
          <div>
            <label className="block text-sm text-dark-700 mb-1">Threads</label>
            <input
              type="number"
              min="1"
              max="50"
              className="input w-full"
              value={config.customConfig.threads}
              onChange={(e) => setConfig({
                ...config,
                customConfig: { ...config.customConfig, threads: parseInt(e.target.value) }
              })}
            />
          </div>
        </div>
      </div>
      
      <button
        type="submit"
        className="btn btn-primary w-full flex items-center justify-center"
        disabled={isPending || config.modules.length === 0}
      >
        <Zap className="w-5 h-5 mr-2" />
        {isPending ? 'Starting Scan...' : 'Launch Scan'}
      </button>
    </form>
  );
}

function ScanMonitor({ scan, logs }) {
  return (
    <div className="space-y-6">
      {/* Status Header */}
      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-xl font-bold text-dark-900">{scan.name}</h3>
            <p className="text-sm text-dark-500">
              {scan.current_stage || 'Initializing...'}
            </p>
          </div>
          <span className={`badge badge-${scan.status} text-lg px-4 py-2`}>
            {scan.status}
          </span>
        </div>
        
        {/* Progress Bar */}
        <div className="mb-4">
          <div className="flex items-center justify-between text-sm text-dark-600 mb-2">
            <span>Progress</span>
            <span className="font-semibold">{scan.progress_percentage}%</span>
          </div>
          <div className="w-full bg-dark-200 rounded-full h-3 overflow-hidden">
            <div
              className="bg-primary-500 h-3 rounded-full transition-all duration-500 relative"
              style={{ width: `${scan.progress_percentage}%` }}
            >
              {scan.status === 'running' && (
                <div className="absolute inset-0 scan-line"></div>
              )}
            </div>
          </div>
        </div>
        
        {/* Stats */}
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-dark-50 p-3 rounded">
            <p className="text-2xl font-bold text-dark-900">{scan.total_urls}</p>
            <p className="text-xs text-dark-500">URLs Processed</p>
          </div>
          <div className="bg-dark-50 p-3 rounded">
            <p className="text-2xl font-bold text-red-500">{scan.total_findings}</p>
            <p className="text-xs text-dark-500">Findings</p>
          </div>
        </div>
      </div>
      
      {/* Live Logs */}
      <div className="card p-6">
        <h3 className="text-lg font-bold text-dark-900 mb-4 flex items-center">
          <Terminal className="w-5 h-5 mr-2 text-primary-500" />
          Live Logs
        </h3>
        <div className="bg-dark-50 rounded-lg p-4 h-96 overflow-y-auto font-mono text-sm">
          {logs && logs.length > 0 ? (
            logs.slice().reverse().map((log, idx) => (
              <div key={idx} className={`py-1 ${
                log.level === 'ERROR' ? 'text-red-500' :
                log.level === 'WARNING' ? 'text-yellow-500' :
                log.level === 'SUCCESS' ? 'text-green-500' :
                'text-dark-700'
              }`}>
                <span className="text-dark-500">
                  {new Date(log.timestamp).toLocaleTimeString()}
                </span>
                {' '}
                <span className="font-semibold">[{log.level}]</span>
                {' '}
                <span className="text-dark-600">{log.stage}:</span>
                {' '}
                {log.message}
              </div>
            ))
          ) : (
            <p className="text-dark-500 text-center py-8">Waiting for logs...</p>
          )}
        </div>
      </div>
    </div>
  );
}

export default function ScanControl() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [activeScan, setActiveScan] = useState(null);
  
  const { data: project } = useQuery({
    queryKey: ['project', projectId],
    queryFn: async () => {
      const response = await projectsAPI.get(projectId);
      return response.data;
    },
  });
  
  const { data: scans } = useQuery({
    queryKey: ['scans', projectId],
    queryFn: async () => {
      const response = await scansAPI.list(projectId);
      return response.data;
    },
    refetchInterval: 3000,
  });
  
  const { data: logs } = useQuery({
    queryKey: ['scan-logs', activeScan?.id],
    queryFn: async () => {
      if (!activeScan?.id) return [];
      const response = await scansAPI.getLogs(activeScan.id);
      return response.data;
    },
    enabled: !!activeScan,
    refetchInterval: 2000,
  });
  
  const createScanMutation = useMutation({
    mutationFn: (data) => scansAPI.create(projectId, data),
    onSuccess: (response) => {
      setActiveScan(response.data);
      queryClient.invalidateQueries(['scans', projectId]);
    },
  });
  
  // Update active scan from polling
  useEffect(() => {
    if (scans && activeScan) {
      const updated = scans.find(s => s.id === activeScan.id);
      if (updated) {
        setActiveScan(updated);
      }
    }
  }, [scans, activeScan]);
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <button
          onClick={() => navigate('/projects')}
          className="flex items-center text-dark-600 hover:text-dark-900 mb-4"
        >
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Projects
        </button>
        <h1 className="text-4xl font-bold text-dark-900 mb-2">
          {project?.name}
        </h1>
        <p className="text-dark-500">Configure and launch security scans</p>
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Configuration */}
        <div className="card p-6">
          <h2 className="text-xl font-bold text-dark-900 mb-6 flex items-center">
            <Settings2 className="w-6 h-6 mr-2 text-primary-500" />
            Scan Configuration
          </h2>
          <ScanConfigForm
            onSubmit={(data) => createScanMutation.mutate(data)}
            isPending={createScanMutation.isPending}
          />
        </div>
        
        {/* Monitor */}
        <div>
          {activeScan ? (
            <ScanMonitor scan={activeScan} logs={logs} />
          ) : (
            <div className="card p-12 text-center">
              <Zap className="w-16 h-16 text-dark-400 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-dark-600 mb-2">
                Ready to Scan
              </h3>
              <p className="text-dark-500">
                Configure your scan and click Launch to begin
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
