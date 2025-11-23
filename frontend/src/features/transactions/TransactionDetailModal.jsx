import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { Modal } from '../../components/ui/Modal'
import { Button } from '../../components/ui/Button'
import { Select } from '../../components/ui/Select'
import { Input } from '../../components/ui/Input'
import { Spinner } from '../../components/ui/Spinner'
import { formatCurrency, formatDate } from '../../utils/formatters'
import { overrideCategorySchema } from '../../utils/validators'
import { useCategories } from '../../hooks/useCategories'

export const TransactionDetailModal = ({
  isOpen,
  onClose,
  transaction,
  onOverride,
  isOverriding,
}) => {
  const { data: categories } = useCategories()
  const { register, handleSubmit, formState: { errors }, reset } = useForm({
    resolver: zodResolver(overrideCategorySchema),
    defaultValues: {
      category: transaction?.category || '',
      note: '',
    },
  })

  const onSubmit = async (data) => {
    try {
      await onOverride(transaction.id, data)
      reset()
      onClose()
    } catch (error) {
      console.error('Override failed:', error)
    }
  }

  const categoryOptions = categories?.map(cat => ({
    value: cat.name,
    label: cat.name,
  })) || []

  if (!transaction) return null

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Transaction Details" size="lg">
      <div className="space-y-6">
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <label className="text-gray-600">Date</label>
            <p className="font-semibold text-gray-900">{formatDate(transaction.txn_date)}</p>
          </div>
          <div>
            <label className="text-gray-600">Amount</label>
            <p className="font-semibold text-gray-900">
              {formatCurrency(transaction.amount, transaction.currency)}
            </p>
          </div>
          <div>
            <label className="text-gray-600">Merchant</label>
            <p className="font-semibold text-gray-900">{transaction.merchant}</p>
          </div>
          <div>
            <label className="text-gray-600">Currency</label>
            <p className="font-semibold text-gray-900">{transaction.currency}</p>
          </div>
          <div className="col-span-2">
            <label className="text-gray-600">Description</label>
            <p className="font-semibold text-gray-900">{transaction.description || '-'}</p>
          </div>
          <div>
            <label className="text-gray-600">Category</label>
            <p className="font-semibold text-gray-900">{transaction.category || 'Unclassified'}</p>
          </div>
          <div>
            <label className="text-gray-600">Confidence</label>
            <p className="font-semibold text-gray-900">
              {transaction.category_confidence ? `${(transaction.category_confidence * 100).toFixed(0)}%` : '-'}
            </p>
          </div>
          <div>
            <label className="text-gray-600">Source</label>
            <p className="font-semibold text-gray-900">{transaction.category_source || '-'}</p>
          </div>
          <div>
            <label className="text-gray-600">Status</label>
            <p className="font-semibold text-gray-900">{transaction.status}</p>
          </div>
        </div>

        <div className="border-t pt-6">
          <h3 className="font-semibold text-gray-900 mb-4">Override Category</h3>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Select
              label="New Category"
              options={[{ value: '', label: 'Select a category' }, ...categoryOptions]}
              error={errors.category?.message}
              {...register('category')}
            />

            <Input
              label="Note (optional)"
              placeholder="Why are you changing this category?"
              error={errors.note?.message}
              {...register('note')}
            />

            <div className="flex gap-2 pt-4">
              <Button
                type="submit"
                loading={isOverriding}
                className="flex-1"
              >
                {isOverriding ? 'Updating...' : 'Update Category'}
              </Button>
              <Button
                type="button"
                variant="secondary"
                onClick={onClose}
                className="flex-1"
              >
                Close
              </Button>
            </div>
          </form>
        </div>
      </div>
    </Modal>
  )
}
