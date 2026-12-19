import { useState } from 'react'
export function useToast() {
  const [toast, setToast] = useState(null)
  const showToast = (message, type = 'success') => {
    setToast({ message, type }); window.setTimeout(() => setToast(null), 4200)
  }
  return { toast, showToast }
}
