import { AiOutlineLoading3Quarters } from 'react-icons/ai'

export const Spinner = ({ size = 'md', className = '' }) => {
  const sizes = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  }

  return (
    <AiOutlineLoading3Quarters
      className={`animate-spin ${sizes[size]} ${className}`}
    />
  )
}
