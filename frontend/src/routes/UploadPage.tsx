import { FormEvent, useState } from 'react';
import { CheckCircle2, Loader2, UploadCloud, XCircle } from 'lucide-react';

type UploadStatus = {
  status: string;
  message: string;
};

export function UploadPage() {
  const [files, setFiles] = useState<FileList | null>(null);
  const [result, setResult] = useState<UploadStatus | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!files?.length) {
      setResult({ status: 'failed', message: 'Choose at least one Excel file.' });
      return;
    }

    const data = new FormData();
    Array.from(files).forEach((file) => data.append('files', file));
    setIsLoading(true);
    setResult(null);

    try {
      const response = await fetch('/api/documents', { method: 'POST', body: data });
      const body = await response.json();
      if (!response.ok) {
        throw new Error(body.detail ?? 'Upload failed.');
      }
      setResult({ status: body.status, message: body.message });
    } catch (error) {
      setResult({
        status: 'failed',
        message: error instanceof Error ? error.message : 'Upload failed.',
      });
    } finally {
      setIsLoading(false);
    }
  }

  const isSuccess = result?.status === 'completed';

  return (
    <div className="route-panel">
      <header className="page-header">
        <span className="eyebrow">Workbook ingestion</span>
        <h1>Upload Excel data</h1>
      </header>

      <form className="upload-surface" onSubmit={handleSubmit}>
        <label className="file-drop">
          <UploadCloud aria-hidden="true" />
          <span>{files?.length ? `${files.length} file(s) selected` : 'Select .xlsx workbooks'}</span>
          <input
            type="file"
            accept=".xlsx"
            multiple
            onChange={(event) => setFiles(event.currentTarget.files)}
          />
        </label>
        <button type="submit" disabled={isLoading}>
          {isLoading ? <Loader2 className="spin" aria-hidden="true" /> : <UploadCloud aria-hidden="true" />}
          Upload
        </button>
      </form>

      {result && (
        <div className={`status-line ${isSuccess ? 'success' : 'error'}`} role="status">
          {isSuccess ? <CheckCircle2 aria-hidden="true" /> : <XCircle aria-hidden="true" />}
          <span>{result.message}</span>
        </div>
      )}
    </div>
  );
}
