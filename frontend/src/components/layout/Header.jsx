import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { FiMenu, FiX } from 'react-icons/fi'
import { GoDotFill } from 'react-icons/go'
import { apiService } from '../../services/apiService'

export const Header = () => {
  const [isOpen, setIsOpen] = useState(false)
  const [isHealthy, setIsHealthy] = useState(false)

  useEffect(() => {
    const checkHealth = async () => {
      const healthy = await apiService.isHealthy()
      setIsHealthy(healthy)
    }

    checkHealth()
    const interval = setInterval(checkHealth, 30000)
    return () => clearInterval(interval)
  }, [])

  const navLinks = [
    { href: '/', label: 'Dashboard' },
    { href: '/upload', label: 'Upload' },
    { href: '/transactions', label: 'Transactions' },
    { href: '/review', label: 'Review' },
  ]

  return (
    <header className="bg-white shadow">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex-shrink-0">
            <Link to="/" className="text-2xl font-bold text-blue-600">
              Expense Categorizer
            </Link>
          </div>

          <nav className="hidden md:flex space-x-1">
            {navLinks.map(link => (
              <Link
                key={link.href}
                to={link.href}
                className="px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-blue-600 hover:bg-gray-50"
              >
                {link.label}
              </Link>
            ))}
          </nav>

          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-1">
              <GoDotFill className={`w-2 h-2 ${isHealthy ? 'text-green-500' : 'text-red-500'}`} />
              <span className="text-xs text-gray-600">
                {isHealthy ? 'Connected' : 'Disconnected'}
              </span>
            </div>

            <button
              onClick={() => setIsOpen(!isOpen)}
              className="md:hidden text-gray-700"
            >
              {isOpen ? <FiX size={24} /> : <FiMenu size={24} />}
            </button>
          </div>
        </div>

        {isOpen && (
          <nav className="md:hidden pb-4">
            {navLinks.map(link => (
              <Link
                key={link.href}
                to={link.href}
                className="block px-3 py-2 rounded-md text-base font-medium text-gray-700 hover:text-blue-600 hover:bg-gray-50"
                onClick={() => setIsOpen(false)}
              >
                {link.label}
              </Link>
            ))}
          </nav>
        )}
      </div>
    </header>
  )
}
