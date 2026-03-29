import { useQuery } from '@tanstack/react-query';
import { statsAPI } from '../api/client';
import { TrendingUp, Target, Activity, Bug, AlertCircle, CheckCircle } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

function StatCard({ title, value, icon: Icon, trend, color = 'primary' }) {
  const colorClasses = {
    primary: 'bg-primary-600/10 text-primary-500',
    green: 'bg-green-600/10 text-green-500',
    red: 'bg-red-600/10 text-red-500',
    yellow: 'bg-yellow-600/10 text-yellow-500',
  };
  
  return (
    <div className="card p-6 hover:shadow-xl transition-shadow">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-dark-500 text-sm font-medium mb-1">{title}</p>
          <p className="text-3xl font-bold text-dark-900">{value}</p>
          {trend && (
            <p className="text-sm text-green-500 mt-2 flex items-center">
              <TrendingUp className="w-4 h-4 mr-1" />
              {trend}
            </p>
          )}
        </div>
        <div className={`p-4 rounded-xl ${colorClasses[color]}`}>
          <Icon className="w-8 h-8" strokeWidth={2} />
        </div>
      </div>
    </div>
  );
}

function SeverityBadge({ severity, count }) {
  const classes = {
    critical: 'badge-critical',
    high: 'badge-high',
    medium: 'badge-medium',
    low: 'badge-low',
    info: 'badge-info',
  };
  
  return (
    <div className={`badge ${classes[severity]} flex items-center justify-between px-3 py-2`}>
      <span className="font-semibold uppercase">{severity}</span>
      <span className="text-lg font-bold ml-3">{count}</span>
    </div>
  );
}

export default function Dashboard() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: async () => {
      const response = await statsAPI.dashboard();
      return response.data;
    },
    refetchInterval: 5000, // Refresh every 5 seconds
  });
  
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-pulse text-dark-500">
          <Activity className="w-12 h-12 animate-spin" />
        </div>
      </div>
    );
  }
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-4xl font-bold text-dark-900 mb-2">Command Center</h1>
        <p className="text-dark-500">Real-time vulnerability hunting dashboard</p>
      </div>
      
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard
          title="Total Projects"
          value={stats?.total_projects || 0}
          icon={Target}
          color="primary"
        />
        <StatCard
          title="Active Scans"
          value={stats?.active_scans || 0}
          icon={Activity}
          color="green"
        />
        <StatCard
          title="Total Findings"
          value={stats?.total_findings || 0}
          icon={Bug}
          color="red"
        />
        <StatCard
          title="Total Scans"
          value={stats?.total_scans || 0}
          icon={CheckCircle}
          color="yellow"
        />
      </div>
      
      {/* Findings by Severity */}
      <div className="card p-6">
        <h2 className="text-xl font-bold text-dark-900 mb-4 flex items-center">
          <AlertCircle className="w-6 h-6 mr-2 text-primary-500" />
          Findings by Severity
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
          {stats?.findings_by_severity && Object.entries(stats.findings_by_severity).map(([severity, count]) => (
            <SeverityBadge key={severity} severity={severity} count={count} />
          ))}
        </div>
      </div>
      
      {/* Recent Activity */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Findings */}
        <div className="card p-6">
          <h2 className="text-xl font-bold text-dark-900 mb-4 flex items-center">
            <Bug className="w-6 h-6 mr-2 text-primary-500" />
            Recent Findings
          </h2>
          <div className="space-y-3">
            {stats?.recent_findings?.slice(0, 5).map((finding) => (
              <div key={finding.id} className="bg-dark-50 p-4 rounded-lg border border-dark-200">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex-1">
                    <p className="font-mono text-sm text-dark-900 truncate">
                      {finding.url}
                    </p>
                    <p className="text-xs text-dark-500 mt-1">
                      {finding.vulnerability_type.replace(/_/g, ' ').toUpperCase()}
                    </p>
                  </div>
                  <span className={`badge badge-${finding.severity} ml-2 whitespace-nowrap`}>
                    {finding.severity}
                  </span>
                </div>
                <p className="text-xs text-dark-500">
                  {formatDistanceToNow(new Date(finding.discovered_at), { addSuffix: true })}
                </p>
              </div>
            ))}
            {(!stats?.recent_findings || stats.recent_findings.length === 0) && (
              <p className="text-center text-dark-500 py-8">No findings yet</p>
            )}
          </div>
        </div>
        
        {/* Recent Scans */}
        <div className="card p-6">
          <h2 className="text-xl font-bold text-dark-900 mb-4 flex items-center">
            <Activity className="w-6 h-6 mr-2 text-primary-500" />
            Recent Scans
          </h2>
          <div className="space-y-3">
            {stats?.recent_scans?.slice(0, 5).map((scan) => (
              <div key={scan.id} className="bg-dark-50 p-4 rounded-lg border border-dark-200">
                <div className="flex items-start justify-between mb-2">
                  <div>
                    <p className="font-semibold text-dark-900">{scan.name}</p>
                    <p className="text-xs text-dark-500 mt-1">
                      {scan.total_findings} findings · {scan.profile}
                    </p>
                  </div>
                  <span className={`badge badge-${scan.status} whitespace-nowrap`}>
                    {scan.status}
                  </span>
                </div>
                {scan.status === 'running' && (
                  <div className="mt-3">
                    <div className="flex items-center justify-between text-xs text-dark-500 mb-1">
                      <span>{scan.current_stage}</span>
                      <span>{scan.progress_percentage}%</span>
                    </div>
                    <div className="w-full bg-dark-200 rounded-full h-2">
                      <div
                        className="bg-primary-500 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${scan.progress_percentage}%` }}
                      ></div>
                    </div>
                  </div>
                )}
              </div>
            ))}
            {(!stats?.recent_scans || stats.recent_scans.length === 0) && (
              <p className="text-center text-dark-500 py-8">No scans yet</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
