import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './ProjectList.css';

const API_BASE_URL = 'http://localhost:8000';

function ProjectList({ sessionId, onSelectProject, onLogout }) {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [creating, setCreating] = useState(false);
  const [error, setError] = useState('');

  // Form state
  const [projectName, setProjectName] = useState('');
  const [projectDescription, setProjectDescription] = useState('');
  const [files, setFiles] = useState([]);

  useEffect(() => {
    fetchProjects();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  const fetchProjects = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/api/projects/`, {
        headers: { 'X-Session-ID': sessionId }
      });
      setProjects(response.data.projects);
    } catch (err) {
      console.error('Failed to fetch projects:', err);
      setError('Failed to load projects');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateProject = async (e) => {
    e.preventDefault();

    if (!projectName.trim()) {
      setError('Project name is required');
      return;
    }

    setCreating(true);
    setError('');

    try {
      console.log('Creating project with sessionId:', sessionId);

      const formData = new FormData();
      formData.append('name', projectName.trim());
      if (projectDescription.trim()) {
        formData.append('description', projectDescription.trim());
      }

      // Add all files
      files.forEach(file => {
        formData.append('files', file);
      });

      const response = await axios.post(`${API_BASE_URL}/api/projects/`, formData, {
        headers: {
          'X-Session-ID': sessionId
          // Don't set Content-Type - axios sets it automatically with boundary for FormData
        },
        timeout: 120000 // 2 minutes for processing
      });

      // Close modal and refresh list
      setShowModal(false);
      setProjectName('');
      setProjectDescription('');
      setFiles([]);
      await fetchProjects();

      // Automatically select the new project
      onSelectProject(response.data);
    } catch (err) {
      console.error('Failed to create project:', err);
      setError(err.response?.data?.detail || 'Failed to create project');
    } finally {
      setCreating(false);
    }
  };

  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    const validFiles = selectedFiles.filter(file => {
      const ext = file.name.split('.').pop().toLowerCase();
      return ['pdf', 'doc', 'docx'].includes(ext);
    });

    if (validFiles.length !== selectedFiles.length) {
      setError('Some files were skipped (only PDF, DOC, DOCX allowed)');
    }

    setFiles(validFiles);
  };

  const removeFile = (index) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  if (loading) {
    return (
      <div className="project-list-container">
        <div className="loading">Loading projects...</div>
      </div>
    );
  }

  return (
    <div className="project-list-container">
      <header className="project-list-header">
        <div>
          <h1>My Projects</h1>
          <p>Select a project to start chatting with your documents</p>
        </div>
        <button onClick={onLogout} className="logout-button">Logout</button>
      </header>

      <div className="project-list-actions">
        <button onClick={() => setShowModal(true)} className="create-project-button">
          + New Project
        </button>
      </div>

      <div className="projects-grid">
        {projects.length === 0 ? (
          <div className="empty-state">
            <p>No projects yet</p>
            <p className="empty-state-hint">Create your first project to get started</p>
          </div>
        ) : (
          projects.map(project => (
            <div
              key={project.id}
              className="project-card"
              onClick={() => onSelectProject(project)}
            >
              <div className="project-card-header">
                <h3>{project.name}</h3>
                <span className="project-doc-count">{project.document_count} docs</span>
              </div>
              {project.description && (
                <p className="project-description">{project.description}</p>
              )}
              <div className="project-card-footer">
                <span className="project-date">Updated {formatDate(project.updated_at)}</span>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Create Project Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => !creating && setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>Create New Project</h2>
              <button
                onClick={() => setShowModal(false)}
                disabled={creating}
                className="modal-close"
              >
                ×
              </button>
            </div>

            <form onSubmit={handleCreateProject} className="project-form">
              <div className="form-group">
                <label htmlFor="projectName">Project Name *</label>
                <input
                  id="projectName"
                  type="text"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  placeholder="e.g., Research Papers 2024"
                  disabled={creating}
                  required
                />
              </div>

              <div className="form-group">
                <label htmlFor="projectDescription">Description</label>
                <textarea
                  id="projectDescription"
                  value={projectDescription}
                  onChange={(e) => setProjectDescription(e.target.value)}
                  placeholder="Brief description of this project..."
                  rows={3}
                  disabled={creating}
                />
              </div>

              <div className="form-group">
                <label htmlFor="projectFiles">Documents (PDF, DOC, DOCX)</label>
                <input
                  id="projectFiles"
                  type="file"
                  multiple
                  accept=".pdf,.doc,.docx"
                  onChange={handleFileChange}
                  disabled={creating}
                />
                {files.length > 0 && (
                  <div className="file-list">
                    {files.map((file, index) => (
                      <div key={index} className="file-item">
                        <span>{file.name}</span>
                        <button
                          type="button"
                          onClick={() => removeFile(index)}
                          disabled={creating}
                          className="file-remove"
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {error && <div className="error-message">{error}</div>}

              <div className="modal-actions">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  disabled={creating}
                  className="cancel-button"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={creating || !projectName.trim()}
                  className="submit-button"
                >
                  {creating ? 'Creating...' : 'Create Project'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default ProjectList;
