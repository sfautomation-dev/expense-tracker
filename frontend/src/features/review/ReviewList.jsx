import { useState } from 'react'
import { useQueryClient, useMutation } from '@tanstack/react-query'
import { CheckIcon, XMarkIcon } from '@heroicons/react/24/outline'
import { Button } from '../../components/ui/Button'
import { formatCurrency, formatDate } from '../../utils/formatters'
import { overrideTransactionCategory } from '../../api/transactions'
import { showSuccess, showError } from '../../utils/toasts'
import { useCategories } from '../../hooks/useCategories'
import { Select } from '../../components/ui/Select'

export const ReviewList = ({ transactions, isLoading, isEmpty, onRefresh }) => {
  const [selectedCategory, setSelectedCategory] = useState({})
  const { data: categories } = useCategories()
  const queryClient = useQueryClient()

  const overrideMutation = useMutation({
    mutationFn: ({ txnId, data }) => overrideTransactionCategory(txnId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions'] })
      showSuccess('Category updated')
      onRefresh?.()
    },
    onError: (error) => {
      showError(error.response?.data?.detail || 'Failed to update category')
    },
  })

  const handleAccept = async (txn) => {
    if (!txn.category) {
      showError('No category to accept')
      return
    }

    await overrideMutation.mutateAsync({
      txnId: txn.id,
      data: {
        category: txn.category,
        note: 'Accepted suggestion',
      },
    })
  }

  const handleOverride = async (txn) => {
    const category = selectedCategory[txn.id]
    if (!category) {
      showError('Please select a category')
      return
    }

    await overrideMutation.mutateAsync({
      txnId: txn.id,
      data: {
        category,
        note: 'Manual override',
      },
    })
  }

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (isEmpty) {
    return (
      <div className="text-center py-12 bg-white rounded-lg border border-gray-200">
        <CheckIcon className="w-12 h-12 text-green-600 mx-auto mb-4" />
        <p className="text-gray-700 font-semibold">All caught up!</p>
        <p className="text-gray-500 text-sm">No transactions need review</p>
      </div>
    )
  }

  const categoryOptions = categories?.map(cat => ({
    value: cat.name,
    label: cat.name,
  })) || []

  return (
    <div className="space-y-4">
      {transactions.map(txn => (
        <div
          key={txn.id}
          className="bg-white border border-yellow-200 rounded-lg p-4 hover:shadow-md transition-shadow"
        >
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <div>
              <p className="text-xs text-gray-600">Merchant & Date</p>
              <p className="font-semibold text-gray-900">{txn.merchant}</p>
              <p className="text-xs text-gray-500">{formatDate(txn.txn_date)}</p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Amount</p>
              <p className="font-semibold text-gray-900">
                {formatCurrency(txn.amount, txn.currency)}
              </p>
            </div>
            <div>
              <p className="text-xs text-gray-600">Description</p>
              <p className="text-sm text-gray-900">{txn.description || '-'}</p>
            </div>
          </div>

          <div className="border-t pt-4 flex flex-col md:flex-row gap-3 items-start md:items-end">
            {txn.category && (
              <div className="flex-1">
                <p className="text-xs text-gray-600 mb-2">Suggested Category</p>
                <p className="px-3 py-1 bg-blue-50 text-blue-900 rounded text-sm font-semibold inline-block">
                  {txn.category} ({(txn.category_confidence * 100).toFixed(0)}%)
                </p>
              </div>
            )}

            <div className="flex-1">
              <Select
                options={[{ value: '', label: 'Choose category...' }, ...categoryOptions]}
                value={selectedCategory[txn.id] || ''}
                onChange={(e) =>
                  setSelectedCategory(prev => ({ ...prev, [txn.id]: e.target.value }))
                }
              />
            </div>

            <div className="flex gap-2">
              {txn.category && (
                <Button
                  size="sm"
                  onClick={() => handleAccept(txn)}
                  loading={overrideMutation.isPending}
                  className="flex items-center gap-1"
                >
                  <CheckIcon className="w-4 h-4" />
                  Accept
                </Button>
              )}
              <Button
                size="sm"
                variant="secondary"
                onClick={() => handleOverride(txn)}
                loading={overrideMutation.isPending}
                className="flex items-center gap-1"
              >
                <XMarkIcon className="w-4 h-4" />
                Override
              </Button>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
