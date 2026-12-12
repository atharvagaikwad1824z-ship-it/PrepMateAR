// Turns an Axios error into a message that is safe to show to the user
export function getErrorMessage(error, fallback = 'Something went wrong. Please try again.') {
  if (error?.request && !error?.response) {
    return 'Cannot reach the server. Check that the backend is running.'
  }

  const detail = error?.response?.data?.detail

  // Our own errors: {"detail": "Incorrect email or password"}
  if (typeof detail === 'string') return detail

  // Validation errors: {"detail": [{"msg": "...", ...}, ...]}
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((item) => String(item.msg).replace(/^Value error, /, '')).join('. ')
  }

  return fallback
}