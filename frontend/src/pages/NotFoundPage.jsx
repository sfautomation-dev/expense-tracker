import { Link } from 'react-router-dom'
import { PageContainer } from '../components/layout/PageContainer'
import { Button } from '../components/ui/Button'

export default function NotFoundPage() {
  return (
    <PageContainer>
      <div className="text-center py-12">
        <h1 className="text-4xl font-bold text-gray-900 mb-2">404</h1>
        <p className="text-gray-600 mb-6">Page not found</p>
        <Link to="/">
          <Button>Go back to dashboard</Button>
        </Link>
      </div>
    </PageContainer>
  )
}
