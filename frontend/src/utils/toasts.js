import toast from 'react-hot-toast'

export const showSuccess = (message) => {
  toast.success(message)
}

export const showError = (message) => {
  toast.error(message)
}

export const showLoading = (message) => {
  return toast.loading(message)
}

export const updateToast = (toastId, message, type = 'success') => {
  toast.dismiss(toastId)
  if (type === 'success') {
    toast.success(message)
  } else if (type === 'error') {
    toast.error(message)
  } else {
    toast(message)
  }
}
