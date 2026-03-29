import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom';
import { Target, Activity, Bug, FileText, Settings, Shield } from 'lucide-react';
import Dashboard from './components/Dashboard';
import ProjectManager from './components/ProjectManager';
import ScanControl from './components/ScanControl';
import FindingsView from './components/FindingsView';

function Navigation() {
  const location = useLocation();
  
  const navItems = [
    { path: '/', icon: Activity, label: 'Dashboard' },
    { path: '/projects', icon: Target, label: 'Projects' },
    { path: '/findings', icon: Bug, label: 'Findings' },
  ];
  
  return (
    <nav className="bg-dark-100 border-b border-dark-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <Shield className="w-8 h-8 text-primary-500" strokeWidth={2.5} />
            <div>
              <h1 className="text-2xl font-bold text-primary-500 tracking-tight">
                WEB<span className="text-green-500">HULK</span>
              </h1>
              <p className="text-xs text-dark-500 -mt-1">Bug Bounty Arsenal</p>
            </div>
          </div>
          
          {/* Nav Items */}
          <div className="flex space-x-1">
            {navItems.map(({ path, icon: Icon, label }) => (
              <Link
                key={path}
                to={path}
                className={`
                  flex items-center space-x-2 px-4 py-2 rounded-lg transition-all
                  ${location.pathname === path 
                    ? 'bg-primary-600 text-white' 
                    : 'text-dark-600 hover:bg-dark-200 hover:text-dark-900'}
                `}
              >
                <Icon className="w-5 h-5" />
                <span className="font-medium">{label}</span>
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
}

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-dark-50">
        <Navigation />
        
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/projects" element={<ProjectManager />} />
            <Route path="/projects/:projectId/scan" element={<ScanControl />} />
            <Route path="/findings" element={<FindingsView />} />
          </Routes>
        </main>
        
        {/* Background effect */}
        <div className="fixed inset-0 -z-10 overflow-hidden pointer-events-none">
          <div className="absolute top-0 left-1/4 w-96 h-96 bg-primary-600/5 rounded-full blur-3xl"></div>
          <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-green-600/5 rounded-full blur-3xl"></div>
        </div>
      </div>
    </BrowserRouter>
  );
}

export default App;
