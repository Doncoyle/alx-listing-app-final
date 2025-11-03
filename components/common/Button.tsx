import React from 'react'

interface ButtonProps {
  label: string
}

const Button: React.FC<ButtonProps> = ({ label }) => {
  return (
    <button className="bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 transition">
      {label}
    </button>
  )
}

export default Button
