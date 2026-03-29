import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { projectsAPI } from '../api/client';
import { Plus, Trash2, Eye, Play, Target, Calendar, Bug } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { formatDistanceToNow } from 'date-fns';

function CreateProjectModal({ isOpen, onClose }) {
  const queryClient = useQueryClient();
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    scope: '',
  });
  
  const createMutation = useMutation({
    mutationFn: (data) => projectsAPI.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries(['projects']);
      onClose();
      setFormData({ name: '', description: '', scope: '' });
    },
  });
  
  const handleSubmit = (e) => {
    e.preventDefault();
    const scope = formData.scope.split('\n').filter(s => s.trim());
    createMutation.mutate({
      name: formData.name,
      description: formData.description,
      scope: scope,
    });
  };
  
  if (!isOpen) return null;
  
  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={onClose}>
      <div className="card p-6 max-w-2xl w-full mx-4" onClick={(e) => e.stopPropagation()}>
        <h2 className="text-2xl font-bold text-dark-900 mb-6">Create New Project</h2>
        
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-dark-700 mb-2">
              Project Name *
            </label>
            <input
              type="text"
              className="input w-full"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              placeholder="e.g., Acme Corp Bug Bounty"
              required
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-dark-700 mb-2">
              Description
            </label>
            <textarea
              className="input w-full"
              rows="3"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              placeholder="Optional project description"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-dark-700 mb-2">
              Scope (one per line) *
            </label>
            <textarea
              className="input w-full font-mono"
              rows="6"
              value={formData.scope}
              onChange={(e) => setFormData({ ...formData, scope: e.target.value })}
              placeholder="example.com&#10;*.example.com&#10;https://app.example.com"
              required
            />
            <p className="text-xs text-dark-500 mt-1">
              Enter domains or URLs, one per line
            </p>
          </div>
          
          <div className="flex justify-end space-x-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="btn btn-secondary"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={createMutation.isPending}
            >
              {createMutation.isPending ? 'Creating...' : 'Create Project'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function ProjectCard({ project, onDelete }) {
  const navigate = useNavigate();
  
  return (
    <div className="card p-6 hover:shadow-xl transition-all">
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className="text-xl font-bold text-dark-900 mb-1">{project.name}</h3>
          {project.description && (
            <p className="text-dark-600 text-sm">{project.description}</p>
          )}
        </div>
        <button
          onClick={() => onDelete(project.id)}
          className="text-red-500 hover:text-red-600 p-2"
          title="Delete project"
        >
          <Trash2 className="w-5 h-5" />
        </button>
      </div>
      
      {/* Stats */}
      <div className="grid grid-cols-3 gap-4 mb-4 p-4 bg-dark-50 rounded-lg">
        <div className="text-center">
          <p className="text-2xl font-bold text-primary-500">{project.scope?.length || 0}</p>
          <p className="text-xs text-dark-500">Targets</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-green-500">{project.scan_count || 0}</p>
          <p className="text-xs text-dark-500">Scans</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-red-500">{project.finding_count || 0}</p>
          <p className="text-xs text-dark-500">Findings</p>
        </div>
      </div>
      
      {/* Scope preview */}
      <div className="mb-4">
        <p className="text-xs font-semibold text-dark-600 mb-2">SCOPE:</p>
        <div className="bg-dark-50 p-3 rounded border border-dark-200 max-h-32 overflow-y-auto">
          {project.scope?.slice(0, 5).map((target, idx) => (
            <p key={idx} className="text-sm font-mono text-dark-700">{target}</p>
          ))}
          {project.scope?.length > 5 && (
            <p className="text-xs text-dark-500 mt-1">
              +{project.scope.length - 5} more...
            </p>
          )}
        </div>
      </div>
      
      {/* Actions */}
      <div className="flex space-x-2">
        <button
          onClick={() => navigate(`/projects/${project.id}/scan`)}
          className="btn btn-primary flex-1 flex items-center justify-center"
        >
          <Play className="w-4 h-4 mr-2" />
          New Scan
        </button>
      </div>
      
      <p className="text-xs text-dark-500 mt-4">
        Created {formatDistanceToNow(new Date(project.created_at), { addSuffix: true })}
      </p>
    </div>
  );
}

export default function ProjectManager() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const queryClient = useQueryClient();
  
  const { data: projects, isLoading } = useQuery({
    queryKey: ['projects'],
    queryFn: async () => {
      const response = await projectsAPI.list();
      return response.data;
    },
  });
  
  const deleteMutation = useMutation({
    mutationFn: (id) => projectsAPI.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries(['projects']);
    },
  });
  
  const handleDelete = (id) => {
    if (window.confirm('Are you sure? This will delete all scans and findings for this project.')) {
      deleteMutation.mutate(id);
    }
  };
  
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="animate-pulse text-dark-500">Loading projects...</div>
      </div>
    );
  }
  
  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold text-dark-900 mb-2">Projects</h1>
          <p className="text-dark-500">Manage your bug bounty targets</p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="btn btn-primary flex items-center"
        >
          <Plus className="w-5 h-5 mr-2" />
          New Project
        </button>
      </div>
      
      {/* Projects Grid */}
      {projects && projects.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((project) => (
            <ProjectCard
              key={project.id}
              project={project}
              onDelete={handleDelete}
            />
          ))}
        </div>
      ) : (
        <div className="card p-12 text-center">
          <Target className="w-16 h-16 text-dark-400 mx-auto mb-4" />
          <h3 className="text-xl font-semibold text-dark-600 mb-2">No projects yet</h3>
          <p className="text-dark-500 mb-6">
            Create your first project to start hunting for vulnerabilities
          </p>
          <button
            onClick={() => setIsModalOpen(true)}
            className="btn btn-primary"
          >
            <Plus className="w-5 h-5 mr-2 inline" />
            Create Project
          </button>
        </div>
      )}
      
      <CreateProjectModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      />
    </div>
  );
}
