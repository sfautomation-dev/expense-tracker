import { useState } from 'react'
import { useQueryClient, useMutation } from '@tanstack/react-query'
import { PageContainer } from '../components/layout/PageContainer'
import { TransactionsTable } from '../features/transactions/TransactionsTable'
import { TransactionDetailModal } from '../features/transactions/TransactionDetailModal'
import { Button } from '../components/ui/Button'
import { Input } from '../components/ui/Input'
import { Select } from '../components/ui/Select'
import { useTransactions } from '../hooks/useTransactions'
import { useCategories } from '../hooks/useCategories'
import { usePagination } from '../hooks/usePagination'
import { overrideTransactionCategory } from '../api/transactions'
import { showSuccess, showError } from '../utils/toasts'

export default function TransactionsPage() {
  const [selectedTxn, setSelectedTxn] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [filters, setFilters] = useState({
    category: '',
    date_from: '',
    date_to: '',
    min_amount: '',
    max_amount: '',
  })

  const { skip, limit, nextPage, prevPage, resetPagination } = usePagination()
  const queryClient = useQueryClient()

  const params = {
    skip,
    limit,
    ...(filters.category && { category: filters.category }),
    ...(filters.date_from && { date_from: filters.date_from }),
    ...(filters.date_to && { date_to: filters.date_to }),
    ...(filters.min_amount && { min_amount: parseFloat(filters.min_amount) }),
    ...(filters.max_amount && { max_amount: parseFloat(filters.max_amount) }),
  }

  const { data, isLoading } = useTransactions(params)
  const { data: categories } = useCategories()

  const overrideMutation = useMutation({
    mutationFn: ({ id, data }) => overrideTransactionCategory(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
      showSuccess('Category updated successfully')
      setShowModal(false)
    },
    onError: (error) => {
      showError(error.response?.data?.detail || 'Failed to update category')
    },
  })

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }))
    resetPagination()
  }

  const handleRowClick = (txn) => {
    setSelectedTxn(txn)
    setShowModal(true)
  }

  const handleOverride = async (id, data) => {
    await overrideMutation.mutateAsync({ id, data })
  }

  const categoryOptions = categories?.map(cat => ({
    value: cat.name,
    label: cat.name,
  })) || []

  const transactions = data?.items || []
  const total = data?.total || 0
  const currentPage = Math.floor(skip / limit)
  const totalPages = Math.ceil(total / limit)

  return (
    <PageContainer title="Transactions" subtitle="View and manage your transactions">
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Filters</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          <Select
            label="Category"
            options={[{ value: '', label: 'All categories' }, ...categoryOptions]}
            value={filters.category}
            onChange={(e) => handleFilterChange('category', e.target.value)}
          />
          <Input
            label="Date From"
            type="date"
            value={filters.date_from}
            onChange={(e) => handleFilterChange('date_from', e.target.value)}
          />
          <Input
            label="Date To"
            type="date"
            value={filters.date_to}
            onChange={(e) => handleFilterChange('date_to', e.target.value)}
          />
          <Input
            label="Min Amount"
            type="number"
            step="0.01"
            value={filters.min_amount}
            onChange={(e) => handleFilterChange('min_amount', e.target.value)}
          />
          <Input
            label="Max Amount"
            type="number"
            step="0.01"
            value={filters.max_amount}
            onChange={(e) => handleFilterChange('max_amount', e.target.value)}
          />
        </div>
        <Button
          variant="secondary"
          size="sm"
          onClick={() => {
            setFilters({
              category: '',
              date_from: '',
              date_to: '',
              min_amount: '',
              max_amount: '',
            })
            resetPagination()
          }}
          className="mt-4"
        >
          Clear Filters
        </Button>
      </div>

      <div className="bg-white rounded-lg shadow overflow-hidden mb-6">
        <TransactionsTable
          transactions={transactions}
          isLoading={isLoading}
          isEmpty={transactions.length === 0}
          onRowClick={handleRowClick}
        />
      </div>

      {totalPages > 1 && (
        <div className="flex justify-between items-center">
          <p className="text-sm text-gray-600">
            Page {currentPage + 1} of {totalPages} ({total} total)
          </p>
          <div className="flex gap-2">
            <Button
              variant="secondary"
              size="sm"
              onClick={prevPage}
              disabled={currentPage === 0}
            >
              Previous
            </Button>
            <Button
              variant="secondary"
              size="sm"
              onClick={nextPage}
              disabled={currentPage >= totalPages - 1}
            >
              Next
            </Button>
          </div>
        </div>
      )}

      <TransactionDetailModal
        isOpen={showModal}
        onClose={() => setShowModal(false)}
        transaction={selectedTxn}
        onOverride={handleOverride}
        isOverriding={overrideMutation.isPending}
      />
    </PageContainer>
  )
}
