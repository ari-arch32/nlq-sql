import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import { UploadPage } from './UploadPage';

test('renders upload route', () => {
  render(<UploadPage />);
  expect(screen.getByRole('heading', { name: /upload excel data/i })).toBeInTheDocument();
  expect(screen.getByRole('button', { name: /upload/i })).toBeInTheDocument();
});
