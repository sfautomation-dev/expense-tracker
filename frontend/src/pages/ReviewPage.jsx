import { PageContainer } from '../components/layout/PageContainer'
import { ReviewList } from '../features/review/ReviewList'
import { useTransactions } from '../hooks/useTransactions'

export default function ReviewPage() {
  const { data, isLoading, refetch } = useTransactions({
    skip: 0,
    limit: 100,
    status: 'needs_review',
  })

  const transactions = data?.items || []

  return (
    <PageContainer
      title="Review"
      subtitle="Transactions that need your attention"
    >
      <ReviewList
        transactions={transactions}
        isLoading={isLoading}
        isEmpty={transactions.length === 0}
        onRefresh={() => refetch()}
      />
    </PageContainer>
  )
}
