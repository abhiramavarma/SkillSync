import React, { useState } from 'react';
import { Upload, File, AlertCircle, CheckCircle } from 'lucide-react';

const SimpleUpload = () => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState('');
  const [isSuccess, setIsSuccess] = useState(false);

  const handleFileSelect = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && selectedFile.type === 'application/pdf') {
      setFile(selectedFile);
      setMessage('');
    } else {
      setMessage('Please select a PDF file');
      setFile(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setMessage('Please select a file first');
      return;
    }

    setUploading(true);
    setMessage('Uploading and processing...');
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch('http://localhost:5001/upload-resources', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (response.ok) {
        setMessage('File uploaded and processed successfully!');
        setIsSuccess(true);
        setFile(null);
        // Reset file input
        document.getElementById('fileInput').value = '';
        console.log('Extracted data saved to MongoDB:', result.data);
      } else {
        setMessage(`Error: ${result.error || 'Upload failed'}`);
        setIsSuccess(false);
      }
    } catch (error) {
      setMessage(`Network error: ${error.message}`);
      setIsSuccess(false);
      console.error('Upload error:', error);
    }

    setUploading(false);
  };

  return (
    <div className="max-w-lg mx-auto p-6 bg-white rounded-lg shadow-md">
      <div className="text-center mb-6">
        <Upload className="mx-auto h-16 w-16 text-blue-500 mb-4" />
        <h2 className="text-2xl font-bold text-gray-800 mb-2">Upload PDF Resource</h2>
        <p className="text-gray-600">Select a PDF file to extract resource information</p>
      </div>

      <div className="space-y-4">
        <div>
          <input
            id="fileInput"
            type="file"
            accept=".pdf"
            onChange={handleFileSelect}
            className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
          />
        </div>

        {file && (
          <div className="flex items-center p-3 bg-gray-50 rounded-lg">
            <File className="h-5 w-5 text-blue-500 mr-3" />
            <div>
              <p className="text-sm font-medium text-gray-700">{file.name}</p>
              <p className="text-xs text-gray-500">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
            </div>
          </div>
        )}

        <button
          onClick={handleUpload}
          disabled={!file || uploading}
          className={`w-full py-3 px-4 rounded-lg font-medium ${
            !file || uploading
              ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
              : 'bg-blue-600 text-white hover:bg-blue-700'
          }`}
        >
          {uploading ? 'Processing...' : 'Upload & Process'}
        </button>

        {message && (
          <div className={`flex items-center p-3 rounded-lg ${
            isSuccess ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'
          }`}>
            {isSuccess ? (
              <CheckCircle className="h-5 w-5 mr-2" />
            ) : (
              <AlertCircle className="h-5 w-5 mr-2" />
            )}
            <span className="text-sm">{message}</span>
          </div>
        )}
      </div>

      <div className="mt-6 text-sm text-gray-600">
        <h3 className="font-medium mb-2">What happens when you upload:</h3>
        <ol className="list-decimal list-inside space-y-1">
          <li>PDF text is extracted using PyPDF2</li>
          <li>AI processes the text to extract resource information</li>
          <li>Structured data is saved to MongoDB Atlas</li>
          <li>You get confirmation of successful processing</li>
        </ol>
      </div>
    </div>
  );
};

export default SimpleUpload;