import { useRouteError } from 'react-router-dom'
import { ErrorFallback } from '../components/ui/ErrorFallback'

export default function ErrorPage() {
  const error = useRouteError()

  return (
    <ErrorFallback
      error={error}
      resetErrorBoundary={() => window.location.href = '/'}
    />
  )
}
