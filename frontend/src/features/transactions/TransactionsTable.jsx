import { formatCurrency, formatDate, truncateText, getStatusBadgeColor, getConfidenceBadgeColor } from '../../utils/formatters'
import { Table } from '../../components/ui/Table'

export const TransactionsTable = ({ transactions, isLoading, isEmpty, onRowClick }) => {
  const columns = [
    {
      key: 'txn_date',
      label: 'Date',
      render: (row) => formatDate(row.txn_date),
    },
    {
      key: 'merchant',
      label: 'Merchant',
    },
    {
      key: 'description',
      label: 'Description',
      render: (row) => truncateText(row.description, 30),
    },
    {
      key: 'amount',
      label: 'Amount',
      render: (row) => formatCurrency(row.amount, row.currency),
    },
    {
      key: 'category',
      label: 'Category',
      render: (row) => (
        <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getStatusBadgeColor(row.status)}`}>
          {row.category || 'Unclassified'}
        </span>
      ),
    },
    {
      key: 'category_confidence',
      label: 'Confidence',
      render: (row) => (
        row.category_confidence ? (
          <span className={`px-2 py-1 rounded-full text-xs font-semibold ${getConfidenceBadgeColor(row.category_confidence)}`}>
            {(row.category_confidence * 100).toFixed(0)}%
          </span>
        ) : (
          <span className="text-gray-400 text-xs">-</span>
        )
      ),
    },
    {
      key: 'actions',
      label: 'Actions',
      render: (row) => (
        <button
          onClick={() => onRowClick?.(row)}
          className="text-blue-600 hover:text-blue-800 font-medium text-sm"
        >
          View
        </button>
      ),
    },
  ]

  return (
    <Table
      columns={columns}
      data={transactions}
      isLoading={isLoading}
      isEmpty={isEmpty}
      onRowClick={onRowClick}
    />
  )
}
