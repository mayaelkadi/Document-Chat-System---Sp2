import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import PDFViewer from './PDFViewer';
import './ProjectWorkspace.css';

const API_BASE_URL = 'http://localhost:8000';

function ProjectWorkspace({ sessionId, project, onBackToProjects }) {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [pdfViewerVisible, setPdfViewerVisible] = useState(false);
  const [pdfViewerUrl, setPdfViewerUrl] = useState('');
  const [pdfViewerFilename, setPdfViewerFilename] = useState('');

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    fetchProjectDetails();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [project.id, sessionId]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    adjustTextareaHeight();
  }, [inputValue]);

  const fetchProjectDetails = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/projects/${project.id}`, {
        headers: { 'X-Session-ID': sessionId }
      });
      setDocuments(response.data.documents || []);
    } catch (err) {
      console.error('Failed to fetch project details:', err);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const adjustTextareaHeight = () => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`;
    }
  };

  const handleSendMessage = async (e) => {
    e?.preventDefault();

    if (!inputValue.trim() || isLoading) return;

    const userMessage = inputValue.trim();
    setInputValue('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setIsLoading(true);

    try {
      const response = await axios.post(
        `${API_BASE_URL}/api/chat/`,
        {
          message: userMessage,
          conversation_id: conversationId,
          project_id: project.id // Search all docs in this project
        },
        {
          timeout: 60000,
          headers: { 'X-Session-ID': sessionId }
        }
      );

      setConversationId(response.data.conversation_id);
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: response.data.response,
          sources: response.data.source_documents || []
        }
      ]);
    } catch (err) {
      console.error('Chat error:', err);
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: `Error: ${err.response?.data?.detail || err.message || 'Failed to get response'}`,
          error: true
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleViewDocument = (docId, page = null) => {
    const doc = documents.find(d => d.id === docId);
    let url = `${API_BASE_URL}/api/documents/${docId}/file`;
    if (page) {
      url += `#page=${page}`;
    }
    setPdfViewerUrl(url);
    setPdfViewerFilename(doc?.filename || 'Document');
    setPdfViewerVisible(true);
  };

  const closePdfViewer = () => {
    setPdfViewerVisible(false);
    setPdfViewerUrl('');
    setPdfViewerFilename('');
  };

  const getFileIcon = (filename) => {
    const ext = filename.split('.').pop().toLowerCase();
    return ext === 'pdf' ? '📄' : '📝';
  };

  return (
    <div className="workspace-container">
      {/* Header */}
      <header className="workspace-header">
        <button onClick={onBackToProjects} className="back-button">
          ← Back to Projects
        </button>
        <div className="workspace-title">
          <h2>{project.name}</h2>
          {project.description && <p>{project.description}</p>}
        </div>
      </header>

      <div className="workspace-content">
        {/* Sidebar with documents */}
        <aside className="workspace-sidebar">
          <div className="sidebar-header">
            <h3>Documents</h3>
            <span className="doc-count">{documents.length}</span>
          </div>
          <div className="document-list">
            {documents.length === 0 ? (
              <div className="empty-docs">No documents in this project</div>
            ) : (
              documents.map(doc => (
                <div
                  key={doc.id}
                  className="document-item"
                  onDoubleClick={() => handleViewDocument(doc.id)}
                >
                  <span className="doc-icon">{getFileIcon(doc.filename)}</span>
                  <div className="doc-info">
                    <div className="doc-name">{doc.filename}</div>
                    <div className="doc-meta">
                      {doc.chunk_count} chunks • {new Date(doc.upload_date).toLocaleDateString()}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </aside>

        {/* Chat area */}
        <main className="chat-area">
          <div className="messages-container">
            {messages.length === 0 ? (
              <div className="welcome-screen">
                <h1>Welcome to {project.name}</h1>
                <p>Ask questions about your documents. The AI will search across all {documents.length} document{documents.length !== 1 ? 's' : ''} in this project.</p>
                <div className="suggestion-cards">
                  <div className="suggestion-card" onClick={() => setInputValue("What are the main topics covered in these documents?")}>
                    <span className="suggestion-icon">📚</span>
                    <span>Summarize content</span>
                  </div>
                  <div className="suggestion-card" onClick={() => setInputValue("What information can you find about ")}>
                    <span className="suggestion-icon">🔍</span>
                    <span>Search specific info</span>
                  </div>
                </div>
              </div>
            ) : (
              <>
                {messages.map((msg, idx) => (
                  <div key={idx} className={`message ${msg.role}`}>
                    <div className="message-avatar">
                      {msg.role === 'user' ? '👤' : '🤖'}
                    </div>
                    <div className="message-content">
                      <div className="message-text">{msg.content}</div>
                      {msg.sources && msg.sources.length > 0 && (
                        <div className="message-sources">
                          <span className="sources-label">Sources:</span>
                          {msg.sources.map((source, sidx) => (
                            <button
                              key={sidx}
                              className="source-badge"
                              onClick={() => handleViewDocument(source.document_id, source.page_numbers[0])}
                              title={`${source.filename} - Pages: ${source.page_numbers.join(', ')}`}
                            >
                              {source.filename} (p. {source.page_numbers.join(', ')})
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                {isLoading && (
                  <div className="message assistant">
                    <div className="message-avatar">🤖</div>
                    <div className="message-content">
                      <div className="typing-indicator">
                        <span></span>
                        <span></span>
                        <span></span>
                      </div>
                    </div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </>
            )}
          </div>

          <form onSubmit={handleSendMessage} className="input-container">
            <textarea
              ref={textareaRef}
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSendMessage();
                }
              }}
              placeholder="Ask a question about your documents..."
              disabled={isLoading}
              rows={1}
            />
            <button type="submit" disabled={!inputValue.trim() || isLoading}>
              {isLoading ? '...' : '→'}
            </button>
          </form>
        </main>
      </div>

      {/* PDF Viewer Modal */}
      {pdfViewerVisible && (
        <PDFViewer
          pdfUrl={pdfViewerUrl}
          filename={pdfViewerFilename}
          onClose={closePdfViewer}
        />
      )}
    </div>
  );
}

export default ProjectWorkspace;
