import { cleanup, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, expect, test, vi } from 'vitest';
import { ChatPage } from './ChatPage';

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

test('renders chat route', () => {
  render(<ChatPage />);
  expect(screen.getByRole('heading', { name: /chat with spreadsheet data/i })).toBeInTheDocument();
  expect(screen.getByRole('textbox', { name: /message/i })).toBeInTheDocument();
});

test('sends prior conversation history with follow-up messages', async () => {
  const fetchMock = vi
    .spyOn(globalThis, 'fetch')
    .mockResolvedValueOnce(
      new Response(JSON.stringify({ response: 'The first entity bought property A.' }), { status: 200 }),
    )
    .mockResolvedValueOnce(
      new Response(JSON.stringify({ response: 'The second entity bought property B.' }), { status: 200 }),
    );
  const user = userEvent.setup();

  render(<ChatPage />);
  const input = screen.getByRole('textbox', { name: /message/i });
  const button = screen.getByRole('button', { name: /send/i });

  await user.type(input, 'which property did the first entity buy?');
  await user.click(button);
  await screen.findByText('The first entity bought property A.');

  await user.type(input, 'compare it with the second entity');
  await user.click(button);

  await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
  const secondRequest = JSON.parse(fetchMock.mock.calls[1][1]?.body as string);

  expect(secondRequest).toEqual({
    message: 'compare it with the second entity',
    history: [
      { role: 'user', text: 'which property did the first entity buy?' },
      { role: 'assistant', text: 'The first entity bought property A.' },
    ],
  });
});

test('renders assistant Markdown responses as semantic HTML', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
    new Response(
      JSON.stringify({
        response: [
          'Here is the **summary**:',
          '',
          '- Revenue increased',
          '- Costs decreased',
          '',
          'Use `net_total`.',
          '',
          '```sql',
          'select * from sales;',
          '```',
        ].join('\n'),
      }),
      { status: 200 },
    ),
  );
  const user = userEvent.setup();

  render(<ChatPage />);

  await user.type(screen.getByRole('textbox', { name: /message/i }), 'summarize sales');
  await user.click(screen.getByRole('button', { name: /send/i }));

  expect((await screen.findByText('summary')).tagName).toBe('STRONG');
  const list = screen.getByRole('list');
  expect(within(list).getByText('Revenue increased')).toBeInTheDocument();
  expect(within(list).getByText('Costs decreased')).toBeInTheDocument();
  expect(screen.getByText('net_total').tagName).toBe('CODE');
  expect(screen.getByText('select * from sales;').tagName).toBe('CODE');
});

test('renders assistant Markdown tables as semantic HTML', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
    new Response(
      JSON.stringify({
        response: [
          '| Métrica | 2024 | 2025 | Diferencia |',
          '| --- | ---: | ---: | ---: |',
          '| Total Transacciones | 10 | 10 | 0 |',
          '| Ingresos Totales | $1,254,000 | $1,397,000 | +$143,000 |',
        ].join('\n'),
      }),
      { status: 200 },
    ),
  );
  const user = userEvent.setup();

  render(<ChatPage />);

  await user.type(screen.getByRole('textbox', { name: /message/i }), 'show comparison table');
  await user.click(screen.getByRole('button', { name: /send/i }));

  const table = await screen.findByRole('table');
  expect(within(table).getByRole('columnheader', { name: 'Métrica' })).toBeInTheDocument();
  expect(within(table).getByRole('columnheader', { name: '2024' })).toBeInTheDocument();
  expect(within(table).getByRole('cell', { name: 'Ingresos Totales' })).toBeInTheDocument();
  expect(within(table).getByRole('cell', { name: '+$143,000' })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: /descargar csv/i })).toBeInTheDocument();
});

test('downloads rendered Markdown tables as CSV', async () => {
  const createObjectUrl = vi.fn(() => 'blob:table-csv');
  const revokeObjectUrl = vi.fn();
  Object.defineProperty(URL, 'createObjectURL', { configurable: true, value: createObjectUrl });
  Object.defineProperty(URL, 'revokeObjectURL', { configurable: true, value: revokeObjectUrl });
  vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
    new Response(
      JSON.stringify({
        response: [
          '| Métrica | 2024 | 2025 | Diferencia |',
          '| --- | ---: | ---: | ---: |',
          '| Ingresos Totales | $1,254,000 | $1,397,000 | +$143,000 |',
        ].join('\n'),
      }),
      { status: 200 },
    ),
  );
  const user = userEvent.setup();

  render(<ChatPage />);

  await user.type(screen.getByRole('textbox', { name: /message/i }), 'show comparison table');
  await user.click(screen.getByRole('button', { name: /send/i }));
  await user.click(await screen.findByRole('button', { name: /descargar csv/i }));

  expect(createObjectUrl).toHaveBeenCalledTimes(1);
  expect(revokeObjectUrl).toHaveBeenCalledWith('blob:table-csv');
  await expect((createObjectUrl.mock.calls[0][0] as Blob).text()).resolves.toBe(
    [
      '"Métrica","2024","2025","Diferencia"',
      '"Ingresos Totales","$1,254,000","$1,397,000","+$143,000"',
    ].join('\n'),
  );
});

test('keeps user Markdown syntax as plain text', async () => {
  vi.spyOn(globalThis, 'fetch').mockResolvedValueOnce(
    new Response(JSON.stringify({ response: 'Plain response.' }), { status: 200 }),
  );
  const user = userEvent.setup();

  render(<ChatPage />);

  await user.type(screen.getByRole('textbox', { name: /message/i }), '**show bold** and `code`');
  await user.click(screen.getByRole('button', { name: /send/i }));

  expect(screen.getByText('**show bold** and `code`')).toBeInTheDocument();
  expect(screen.queryByText('show bold')).not.toBeInTheDocument();
  expect(screen.queryByText('code')).not.toBeInTheDocument();
});
