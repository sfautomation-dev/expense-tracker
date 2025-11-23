import { createBrowserRouter, Navigate } from 'react-router-dom'
import App from '../App'
import DashboardPage from '../pages/DashboardPage'
import UploadPage from '../pages/UploadPage'
import TransactionsPage from '../pages/TransactionsPage'
import ReviewPage from '../pages/ReviewPage'
import NotFoundPage from '../pages/NotFoundPage'
import ErrorPage from '../pages/ErrorPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,
    errorElement: <ErrorPage />,
    children: [
      {
        index: true,
        element: <DashboardPage />,
      },
      {
        path: 'upload',
        element: <UploadPage />,
      },
      {
        path: 'transactions',
        element: <TransactionsPage />,
      },
      {
        path: 'review',
        element: <ReviewPage />,
      },
      {
        path: '*',
        element: <NotFoundPage />,
      },
    ],
  },
])
