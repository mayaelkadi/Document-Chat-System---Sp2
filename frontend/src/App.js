import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Document, Page, pdfjs } from 'react-pdf';
import 'react-pdf/dist/esm/Page/AnnotationLayer.css';
import 'react-pdf/dist/esm/Page/TextLayer.css';
import './App.css';

pdfjs.GlobalWorkerOptions.workerSrc = `//unpkg.com/pdfjs-dist@${pdfjs.version}/build/pdf.worker.min.mjs`;

const API_BASE_URL = 'http://localhost:8000';

/* ─── PDF Viewer Component ──────────────────────────────────── */
function PDFViewer({ documentId, filename, targetPage, onClose }) {
  const [numPages, setNumPages] = useState(null);
  const [currentPage, setCurrentPage] = useState(targetPage || 1);
  const pageRefs = useRef({});

  useEffect(() => {
    setCurrentPage(targetPage || 1);
  }, [targetPage]);

  useEffect(() => {
    if (pageRefs.current[currentPage]) {
      pageRefs.current[currentPage].scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, [currentPage, numPages]);

  const isPdf = filename.toLowerCase().endsWith('.pdf');

  if (!isPdf) {
    return (
      <div className="viewer-panel">
        <div className="viewer-header">
          <span className="viewer-title" title={filename}>{filename}</span>
          <button className="viewer-close-btn" onClick={onClose}>Close</button>
        </div>
        <div className="viewer-body-fallback">
          <p>Preview not available for {filename.split('.').pop().toUpperCase()} files.</p>
          <a
            href={`${API_BASE_URL}/api/documents/${documentId}/file`}
            download={filename}
            className="download-link"
          >
            Download {filename}
          </a>
        </div>
      </div>
    );
  }

  return (
    <div className="viewer-panel">
      <div className="viewer-header">
        <span className="viewer-title" title={filename}>{filename}</span>
        <div className="viewer-controls">
          <button onClick={() => setCurrentPage(Math.max(1, currentPage - 1))} disabled={currentPage <= 1}>Prev</button>
          <span>Page {currentPage} / {numPages || '?'}</span>
          <button onClick={() => setCurrentPage(Math.min(numPages || 1, currentPage + 1))} disabled={currentPage >= numPages}>Next</button>
        </div>
        <button className="viewer-close-btn" onClick={onClose}>Close</button>
      </div>
      <div className="viewer-body">
        <Document
          file={`${API_BASE_URL}/api/documents/${documentId}/file`}
          onLoadSuccess={({ numPages: n }) => setNumPages(n)}
          loading={<div className="viewer-loading">Loading PDF...</div>}
          error={<div className="viewer-error">Failed to load PDF.</div>}
        >
          {numPages && Array.from(new Array(numPages), (_, index) => (
            <div key={index + 1} ref={(el) => (pageRefs.current[index + 1] = el)} className="pdf-page-wrapper">
              <Page pageNumber={index + 1} width={560} />
            </div>
          ))}
        </Document>
      </div>
    </div>
  );
}

/* ─── Import Modal Component ────────────────────────────────── */
function ImportModal({ onClose, onImportComplete }) {
  const [importSources, setImportSources] = useState([]);
  const [selectedSource, setSelectedSource] = useState(null);
  const [importConfig, setImportConfig] = useState({});
  const [importPreview, setImportPreview] = useState(null);
  const [importing, setImporting] = useState(false);
  const [importResult, setImportResult] = useState(null);

  useEffect(() => {
    axios.get(`${API_BASE_URL}/api/documents/import/sources`)
      .then(res => setImportSources(res.data))
      .catch(err => console.error('Failed to load import sources:', err));
  }, []);

  const handlePreview = async () => {
    if (!selectedSource) return;
    try {
      const res = await axios.post(`${API_BASE_URL}/api/documents/import/preview`, {
        source_type: selectedSource.source_type,
        config: importConfig,
      });
      setImportPreview(res.data);
    } catch (err) {
      alert('Preview failed: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleImport = async () => {
    if (!selectedSource) return;
    setImporting(true);
    setImportResult(null);
    try {
      const res = await axios.post(`${API_BASE_URL}/api/documents/import/`, {
        source_type: selectedSource.source_type,
        config: importConfig,
      });
      setImportResult(res.data);
      if (res.data.imported > 0) {
        onImportComplete();
      }
    } catch (err) {
      alert('Import failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setImporting(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Import Documents</h2>
          <button className="modal-close" onClick={onClose}>&times;</button>
        </div>

        <div className="modal-body">
          <label className="config-label">Source Type</label>
          <select
            className="config-select"
            value={selectedSource?.source_type || ''}
            onChange={(e) => {
              const src = importSources.find(s => s.source_type === e.target.value);
              setSelectedSource(src || null);
              setImportConfig({});
              setImportPreview(null);
              setImportResult(null);
            }}
          >
            <option value="">Select source...</option>
            {importSources.map(src => (
              <option key={src.source_type} value={src.source_type}>{src.display_name}</option>
            ))}
          </select>

          {selectedSource && Object.entries(selectedSource.config_schema).map(([key, schema]) => (
            <div key={key} className="config-field">
              <label className="config-label">
                {schema.description || key}{schema.required ? ' *' : ''}
              </label>
              <input
                className="config-input"
                type={key.includes('key') || key.includes('password') ? 'password' : 'text'}
                placeholder={schema.default || ''}
                value={importConfig[key] || ''}
                onChange={(e) => setImportConfig({...importConfig, [key]: e.target.value})}
              />
            </div>
          ))}

          {selectedSource && (
            <div className="import-actions">
              <button className="import-btn secondary" onClick={handlePreview}>Preview</button>
              <button className="import-btn primary" onClick={handleImport} disabled={importing}>
                {importing ? 'Importing...' : 'Import All'}
              </button>
            </div>
          )}

          {importPreview && (
            <div className="import-preview">
              <p className="preview-count">Found {importPreview.total} document(s)</p>
              {importPreview.documents.map((doc, i) => (
                <div key={i} className="preview-item">{doc.filename || doc.id}</div>
              ))}
            </div>
          )}

          {importResult && (
            <div className="import-result">
              <p>Imported: {importResult.imported} / {importResult.total_found}</p>
              {importResult.failed > 0 && <p className="import-errors">Failed: {importResult.failed}</p>}
              {importResult.errors.map((err, i) => (
                <p key={i} className="import-error-detail">{err}</p>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

/* ─── Main App Component ────────────────────────────────────── */
function App() {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [conversationId, setConversationId] = useState(null);
  const [currentDocumentId, setCurrentDocumentId] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);

  // Feature 1: Document list
  const [documents, setDocuments] = useState([]);
  const [docSearchQuery, setDocSearchQuery] = useState('');
  const [loadingDocs, setLoadingDocs] = useState(false);

  // Feature 2: PDF Viewer
  const [viewerDocId, setViewerDocId] = useState(null);
  const [viewerFilename, setViewerFilename] = useState('');
  const [targetPage, setTargetPage] = useState(1);
  const [viewerVisible, setViewerVisible] = useState(false);

  // Feature 4: Import
  const [showImportModal, setShowImportModal] = useState(false);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Fetch documents on mount
  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchDocuments = async () => {
    setLoadingDocs(true);
    try {
      const params = {};
      if (docSearchQuery) params.filename = docSearchQuery;
      const response = await axios.get(`${API_BASE_URL}/api/documents/list`, { params });
      setDocuments(response.data.documents);
    } catch (error) {
      console.error('Error fetching documents:', error);
    } finally {
      setLoadingDocs(false);
    }
  };

  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    const allowedTypes = ['.pdf', '.doc', '.docx'];
    const fileExt = '.' + file.name.split('.').pop().toLowerCase();
    if (!allowedTypes.includes(fileExt)) {
      alert('Please upload a PDF, DOC, or DOCX file');
      return;
    }

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post(
        `${API_BASE_URL}/api/documents/upload`,
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
          timeout: 120000,
        }
      );

      setCurrentDocumentId(response.data.document_id);
      addMessage('assistant', `Document "${response.data.filename}" uploaded and processed successfully! You can now ask questions about it.`);
      fetchDocuments();
    } catch (error) {
      console.error('Upload error:', error);
      let errorMessage = 'Unknown error occurred';

      if (error.code === 'ECONNABORTED') {
        errorMessage = 'Upload timeout - file might be too large. Please try a smaller file.';
      } else if (error.response) {
        errorMessage = error.response.data?.detail || error.response.data?.message || `Server error: ${error.response.status}`;
      } else if (error.request) {
        errorMessage = 'Cannot connect to server. Please make sure the backend is running on http://localhost:8000';
      } else {
        errorMessage = error.message || 'Network error';
      }

      addMessage('assistant', `Error uploading document: ${errorMessage}`);
    } finally {
      setUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const addMessage = (role, content, sourceDocuments = null) => {
    setMessages((prev) => [...prev, { role, content, timestamp: new Date(), sourceDocuments }]);
  };

  const sendMessage = async () => {
    if (!inputMessage.trim()) return;

    const userMessage = inputMessage.trim();
    setInputMessage('');
    addMessage('user', userMessage);
    setLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/chat/`, {
        message: userMessage,
        conversation_id: conversationId,
        document_id: currentDocumentId,
      }, {
        timeout: 60000,
      });

      addMessage('assistant', response.data.response, response.data.source_documents);

      if (!conversationId) {
        setConversationId(response.data.conversation_id);
      }
    } catch (error) {
      console.error('Chat error:', error);
      let errorMessage = 'Unknown error occurred';

      if (error.code === 'ECONNABORTED') {
        errorMessage = 'Request timeout. The server is taking too long to respond.';
      } else if (error.response) {
        errorMessage = error.response.data?.detail || `Server error: ${error.response.status}`;
      } else if (error.request) {
        errorMessage = 'Cannot connect to server. Please make sure the backend is running on http://localhost:8000';
      } else {
        errorMessage = error.message || 'Network error';
      }

      addMessage('assistant', `Error: ${errorMessage}`);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleTextareaChange = (e) => {
    setInputMessage(e.target.value);
    e.target.style.height = 'auto';
    e.target.style.height = e.target.scrollHeight + 'px';
  };

  const openViewer = (docId, filename, page) => {
    setViewerDocId(docId);
    setViewerFilename(filename);
    setTargetPage(page || 1);
    setViewerVisible(true);
  };

  return (
    <div className="app">
      {/* ─── Sidebar ─── */}
      <div className="sidebar">
        <div className="sidebar-header">
          <button className="new-chat-btn" onClick={() => {
            setMessages([]);
            setConversationId(null);
            setCurrentDocumentId(null);
          }}>
            <span>+</span> New Chat
          </button>
        </div>
        <div className="sidebar-content">
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileUpload}
            accept=".pdf,.doc,.docx"
            style={{ display: 'none' }}
            id="file-upload"
          />
          <div className="upload-btn-sidebar" onClick={() => fileInputRef.current?.click()}>
            {uploading ? 'Uploading...' : 'Upload Document'}
          </div>
          <div className="upload-btn-sidebar" onClick={() => setShowImportModal(true)}>
            Import External
          </div>

          {/* Document search */}
          <div className="doc-search">
            <input
              type="text"
              placeholder="Search contracts..."
              value={docSearchQuery}
              onChange={(e) => setDocSearchQuery(e.target.value)}
              onKeyUp={(e) => e.key === 'Enter' && fetchDocuments()}
            />
          </div>

          {/* Document list */}
          <div className="doc-list">
            {loadingDocs && <div className="doc-list-empty">Loading...</div>}
            {documents.map((doc) => (
              <div
                key={doc.id}
                className={`doc-item ${currentDocumentId === doc.id ? 'active' : ''}`}
                onClick={() => {
                  setCurrentDocumentId(doc.id);
                  addMessage('assistant', `Switched to document: "${doc.filename}". You can now ask questions about it.`);
                }}
                onDoubleClick={() => openViewer(doc.id, doc.filename, 1)}
                title={`${doc.filename} (${doc.chunk_count} chunks)\nDouble-click to view`}
              >
                <span className="doc-icon">{doc.file_type === 'pdf' ? '\u{1F4C4}' : '\u{1F4C3}'}</span>
                <div className="doc-info">
                  <span className="doc-name">{doc.filename}</span>
                  <span className="doc-date">{new Date(doc.upload_date).toLocaleDateString()}</span>
                </div>
              </div>
            ))}
            {!loadingDocs && documents.length === 0 && (
              <div className="doc-list-empty">No documents uploaded yet</div>
            )}
          </div>
        </div>
      </div>

      {/* ─── Main Container ─── */}
      <div className="main-container">
        <div className={`chat-area ${viewerVisible ? 'with-viewer' : ''}`}>
          <div className="messages-container">
            {messages.length === 0 && (
              <div className="welcome-screen">
                <div className="welcome-content">
                  <h1>Document Chatbot</h1>
                  <p>Upload a document and ask questions about it</p>
                  <div className="suggestions">
                    <div className="suggestion-card" onClick={() => fileInputRef.current?.click()}>
                      <span>{'\u{1F4C4}'}</span>
                      <span>Upload a document</span>
                    </div>
                  </div>
                </div>
              </div>
            )}
            {messages.map((msg, index) => (
              <div key={index} className={`message-wrapper ${msg.role}`}>
                <div className="message-avatar">
                  {msg.role === 'user' ? (
                    <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                      <path d="M10 10a3 3 0 100-6 3 3 0 000 6zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
                    </svg>
                  ) : (
                    <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                      <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" fillRule="evenodd" />
                      <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm9.707 5.707a1 1 0 00-1.414-1.414L9 12.586l-1.293-1.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                    </svg>
                  )}
                </div>
                <div className="message-bubble">
                  <div className="message-text">{msg.content}</div>
                  {msg.role === 'assistant' && msg.sourceDocuments && msg.sourceDocuments.length > 0 && (
                    <div className="source-references">
                      <span className="source-label">Sources:</span>
                      {msg.sourceDocuments.map((src, i) => (
                        <span
                          key={i}
                          className="source-badge"
                          onClick={() => openViewer(src.document_id, src.filename, src.page_numbers[0] || 1)}
                          title={`Relevance: ${(1 - src.relevance_score).toFixed(2)} | Pages: ${src.page_numbers.join(', ')}`}
                        >
                          {src.filename} (p. {src.page_numbers.join(', ')})
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="message-wrapper assistant">
                <div className="message-avatar">
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="currentColor">
                    <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" fillRule="evenodd" />
                    <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm9.707 5.707a1 1 0 00-1.414-1.414L9 12.586l-1.293-1.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
                  </svg>
                </div>
                <div className="message-bubble">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="input-wrapper">
            <div className="input-box">
              <button
                className="attach-button"
                onClick={() => fileInputRef.current?.click()}
                disabled={uploading || loading}
                title="Upload Document"
              >
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48"></path>
                </svg>
              </button>
              <textarea
                value={inputMessage}
                onChange={handleTextareaChange}
                onKeyDown={handleKeyPress}
                placeholder="Message Document Chatbot..."
                rows="1"
                disabled={loading}
              />
              <button
                className="send-button"
                onClick={sendMessage}
                disabled={loading || !inputMessage.trim()}
              >
                <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                  <path d="M.5 1.163A1 1 0 011.97.28l12.868 6.837a1 1 0 010 1.766L1.969 15.72A1 1 0 01.5 14.836V10.33a1 1 0 01.816-.983L8.5 8 1.316 6.653A1 1 0 01.5 5.67V1.163z" fill="currentColor" />
                </svg>
              </button>
            </div>
            <p className="input-footer">Document Chatbot can make mistakes. Check important info.</p>
          </div>
        </div>

        {/* ─── PDF Viewer Panel ─── */}
        {viewerVisible && viewerDocId && (
          <PDFViewer
            documentId={viewerDocId}
            filename={viewerFilename}
            targetPage={targetPage}
            onClose={() => setViewerVisible(false)}
          />
        )}
      </div>

      {/* ─── Import Modal ─── */}
      {showImportModal && (
        <ImportModal
          onClose={() => setShowImportModal(false)}
          onImportComplete={() => {
            fetchDocuments();
            setShowImportModal(false);
          }}
        />
      )}
    </div>
  );
}

export default App;
