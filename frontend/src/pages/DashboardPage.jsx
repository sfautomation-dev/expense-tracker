import { useMemo } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { PageContainer } from '../components/layout/PageContainer'
import { useTransactions } from '../hooks/useTransactions'
import { useCategories } from '../hooks/useCategories'
import { Spinner } from '../components/ui/Spinner'

export default function DashboardPage() {
  const { data: txnsData, isLoading: isTxnsLoading } = useTransactions({
    skip: 0,
    limit: 1000,
  })
  const { data: categories, isLoading: isCatsLoading } = useCategories()

  const stats = useMemo(() => {
    if (!txnsData?.items) return null

    const transactions = txnsData.items
    const now = new Date()
    const currentMonth = now.getMonth()
    const currentYear = now.getFullYear()

    const thisMonth = transactions.filter(t => {
      const date = new Date(t.txn_date)
      return date.getMonth() === currentMonth && date.getFullYear() === currentYear
    })

    const totalExpenses = thisMonth.reduce((sum, t) => sum + parseFloat(t.amount), 0)
    const needsReview = transactions.filter(t => t.status === 'needs_review').length

    const categoryBreakdown = {}
    thisMonth.forEach(t => {
      const cat = t.category || 'Unclassified'
      categoryBreakdown[cat] = (categoryBreakdown[cat] || 0) + parseFloat(t.amount)
    })

    return {
      totalExpenses,
      needsReview,
      categoriesCount: categories?.length || 0,
      categoryBreakdown: Object.entries(categoryBreakdown).map(([name, value]) => ({
        name,
        value: parseFloat(value.toFixed(2)),
      })),
    }
  }, [txnsData, categories])

  if (isTxnsLoading || isCatsLoading) {
    return (
      <PageContainer title="Dashboard">
        <div className="flex justify-center items-center h-96">
          <Spinner size="lg" />
        </div>
      </PageContainer>
    )
  }

  return (
    <PageContainer title="Dashboard" subtitle="Overview of your expenses">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Total Expenses (This Month)</p>
          <p className="text-3xl font-bold text-gray-900 mt-2">
            ${stats?.totalExpenses.toFixed(2) || '0.00'}
          </p>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Needs Review</p>
          <p className="text-3xl font-bold text-yellow-600 mt-2">
            {stats?.needsReview || 0}
          </p>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600 text-sm font-medium">Categories</p>
          <p className="text-3xl font-bold text-blue-600 mt-2">
            {stats?.categoriesCount || 0}
          </p>
        </div>
      </div>

      {stats?.categoryBreakdown && stats.categoryBreakdown.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-6">Expense Breakdown by Category</h2>
          <ResponsiveContainer width="100%" height={400}>
            <BarChart data={stats.categoryBreakdown}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip formatter={(value) => `$${value.toFixed(2)}`} />
              <Legend />
              <Bar dataKey="value" fill="#3b82f6" name="Amount" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </PageContainer>
  )
}
