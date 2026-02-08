import React, { useState, useEffect } from 'react';
import Login from './components/Login';
import ProjectList from './components/ProjectList';
import ProjectWorkspace from './components/ProjectWorkspace';
import './App.css';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [username, setUsername] = useState('');
  const [currentView, setCurrentView] = useState('login'); // 'login', 'projects', 'workspace'
  const [currentProject, setCurrentProject] = useState(null);

  // Check for existing session on mount
  useEffect(() => {
    const storedSessionId = localStorage.getItem('sessionId');
    const storedUsername = localStorage.getItem('username');

    if (storedSessionId && storedUsername) {
      setSessionId(storedSessionId);
      setUsername(storedUsername);
      setIsAuthenticated(true);
      setCurrentView('projects');
    }
  }, []);

  const handleLoginSuccess = (loginData) => {
    setSessionId(loginData.session_id);
    setUsername(loginData.username);
    setIsAuthenticated(true);
    setCurrentView('projects');
  };

  const handleLogout = () => {
    localStorage.removeItem('sessionId');
    localStorage.removeItem('username');
    localStorage.removeItem('userId');
    setSessionId(null);
    setUsername('');
    setIsAuthenticated(false);
    setCurrentView('login');
    setCurrentProject(null);
  };

  const handleSelectProject = (project) => {
    setCurrentProject(project);
    setCurrentView('workspace');
  };

  const handleBackToProjects = () => {
    setCurrentProject(null);
    setCurrentView('projects');
  };

  // Render appropriate view
  if (!isAuthenticated || currentView === 'login') {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  if (currentView === 'projects') {
    return (
      <ProjectList
        sessionId={sessionId}
        onSelectProject={handleSelectProject}
        onLogout={handleLogout}
      />
    );
  }

  if (currentView === 'workspace' && currentProject) {
    return (
      <ProjectWorkspace
        sessionId={sessionId}
        project={currentProject}
        onBackToProjects={handleBackToProjects}
      />
    );
  }

  // Fallback
  return <div>Loading...</div>;
}

export default App;
