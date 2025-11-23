import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { UploadForm } from './UploadForm'

describe('UploadForm', () => {
  it('renders upload form with drag and drop area', () => {
    const mockOnUpload = vi.fn()
    render(<UploadForm onUpload={mockOnUpload} isLoading={false} />)

    expect(screen.getByText(/Drag and drop your CSV file here/i)).toBeInTheDocument()
    expect(screen.getByText(/Upload CSV/i)).toBeInTheDocument()
  })

  it('validates file extension', async () => {
    const mockOnUpload = vi.fn()
    render(<UploadForm onUpload={mockOnUpload} isLoading={false} />)

    const input = screen.getByDisplayValue('')
    const file = new File(['content'], 'test.txt', { type: 'text/plain' })

    fireEvent.change(input, { target: { files: [file] } })
    fireEvent.click(screen.getByText(/Upload CSV/i))

    await waitFor(() => {
      expect(screen.getByText(/File must be a CSV/i)).toBeInTheDocument()
    })
  })

  it('calls onUpload with file when valid CSV is selected', async () => {
    const mockOnUpload = vi.fn().mockResolvedValue({})
    render(<UploadForm onUpload={mockOnUpload} isLoading={false} />)

    const file = new File(['date,merchant,amount'], 'test.csv', { type: 'text/csv' })
    const input = screen.getByDisplayValue('')

    fireEvent.change(input, { target: { files: [file] } })
    fireEvent.click(screen.getByText(/Upload CSV/i))

    await waitFor(() => {
      expect(mockOnUpload).toHaveBeenCalledWith(file)
    })
  })

  it('shows loading state', () => {
    const mockOnUpload = vi.fn()
    render(<UploadForm onUpload={mockOnUpload} isLoading={true} />)

    const button = screen.getByText(/Upload CSV/i).closest('button')
    expect(button).toBeDisabled()
  })
})
