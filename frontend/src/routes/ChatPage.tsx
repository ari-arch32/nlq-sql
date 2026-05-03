import { ComponentPropsWithoutRef, FormEvent, useEffect, useRef, useState } from 'react';
import { Download, Loader2, Send } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

type Message = {
  role: 'user' | 'assistant';
  text: string;
};

const INITIAL_ASSISTANT_MESSAGE = 'Ask a question about the uploaded workbook data.';
const MAX_HISTORY_TURNS = 8;

function MarkdownTable({ children, ...props }: ComponentPropsWithoutRef<'table'>) {
  const tableRef = useRef<HTMLTableElement>(null);

  function handleDownload() {
    if (!tableRef.current) {
      return;
    }

    downloadTableAsCsv(tableRef.current);
  }

  return (
    <div className="markdown-table">
      <div className="markdown-table-actions">
        <button type="button" className="markdown-table-download" onClick={handleDownload}>
          <Download aria-hidden="true" />
          Descargar CSV
        </button>
      </div>
      <div className="markdown-table-scroll">
        <table {...props} ref={tableRef}>
          {children}
        </table>
      </div>
    </div>
  );
}

function downloadTableAsCsv(table: HTMLTableElement) {
  const csv = tableToCsv(table);
  const blob = new Blob([`\uFEFF${csv}`], { type: 'text/csv;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');

  link.href = url;
  link.download = 'tabla.csv';
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

function tableToCsv(table: HTMLTableElement) {
  return Array.from(table.querySelectorAll('tr'))
    .map((row) =>
      Array.from(row.querySelectorAll('th, td'))
        .map((cell) => toCsvCell(cell.textContent?.trim() ?? ''))
        .join(','),
    )
    .join('\n');
}

function toCsvCell(value: string) {
  return `"${value.replace(/"/g, '""')}"`;
}

export function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([
    { role: 'assistant', text: INITIAL_ASSISTANT_MESSAGE },
  ]);
  const [message, setMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const conversationRef = useRef<HTMLElement>(null);

  useEffect(() => {
    if (conversationRef.current) {
      conversationRef.current.scrollTop = conversationRef.current.scrollHeight;
    }
  }, [messages]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = message.trim();
    if (!trimmed) {
      return;
    }

    setMessages((current) => [...current, { role: 'user', text: trimmed }]);
    setMessage('');
    setIsLoading(true);

    try {
      const history = messages
        .filter((item) => item.text !== INITIAL_ASSISTANT_MESSAGE)
        .slice(-MAX_HISTORY_TURNS);
      const response = await fetch('/api/message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: trimmed, history }),
      });
      const body = await response.json();
      if (!response.ok) {
        throw new Error(body.detail?.[0]?.msg ?? body.detail ?? 'Message failed.');
      }
      setMessages((current) => [...current, { role: 'assistant', text: body.response }]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        { role: 'assistant', text: error instanceof Error ? error.message : 'Message failed.' },
      ]);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="route-panel chat-route">
      <header className="page-header">
        <span className="eyebrow">Query workspace</span>
        <h1>Chat with spreadsheet data</h1>
      </header>

      <section className="conversation" aria-live="polite" ref={conversationRef}>
        {messages.map((item, index) => (
          <article className={`message ${item.role}`} key={`${item.role}-${index}`}>
            {item.role === 'assistant' ? (
              <div className="markdown-content">
                <ReactMarkdown components={{ table: MarkdownTable }} remarkPlugins={[remarkGfm]}>
                  {item.text}
                </ReactMarkdown>
              </div>
            ) : (
              item.text
            )}
          </article>
        ))}
      </section>

      <form className="composer" onSubmit={handleSubmit}>
        <input
          value={message}
          onChange={(event) => setMessage(event.currentTarget.value)}
          placeholder="Ask for totals, filters, or rows"
          aria-label="Message"
        />
        <button type="submit" disabled={isLoading || !message.trim()}>
          {isLoading ? <Loader2 className="spin" aria-hidden="true" /> : <Send aria-hidden="true" />}
          Send
        </button>
      </form>
    </div>
  );
}
