import React, { useEffect, useRef, useState } from 'react';
import './PDFViewer.css';

function PDFViewer({ pdfUrl, filename, onClose }) {
  const containerRef = useRef(null);
  const [loading, setLoading] = useState(true);

  // Handle escape key
  useEffect(() => {
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') {
        onClose();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onClose]);

  // Handle click outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        onClose();
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [onClose]);

  // Add overlay
  useEffect(() => {
    const overlay = document.createElement('div');
    overlay.className = 'pdf-overlay';
    document.body.appendChild(overlay);
    document.body.style.overflow = 'hidden';

    return () => {
      document.body.removeChild(overlay);
      document.body.style.overflow = 'unset';
    };
  }, []);

  const handleIframeLoad = () => {
    setLoading(false);
  };

  const handleIframeError = () => {
    setLoading(false);
    console.error('Failed to load PDF');
  };

  return (
    <div className="pdf-viewer-container" ref={containerRef}>
      <div className="pdf-viewer-header">
        <span className="pdf-viewer-title">{filename || 'Document'}</span>
        <button onClick={onClose} className="pdf-viewer-close">×</button>
      </div>

      {loading && (
        <div className="pdf-viewer-loading">
          <div className="loading-spinner"></div>
          <p>Loading PDF...</p>
        </div>
      )}

      <div className="pdf-viewer-content">
        <iframe
          src={pdfUrl}
          title={`PDF Viewer - ${filename}`}
          className="pdf-viewer-iframe"
          onLoad={handleIframeLoad}
          onError={handleIframeError}
          allowFullScreen
        >
          <p>Your browser does not support PDF viewing.</p>
        </iframe>
      </div>
    </div>
  );
}

export default PDFViewer;
