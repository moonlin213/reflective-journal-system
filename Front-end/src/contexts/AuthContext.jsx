import { createContext, useContext, useState, useEffect } from "react"
import { jwtDecode } from "jwt-decode"

const AuthContext = createContext()

const AuthProvider = ({ children }) => {

  const [role, setRole] = useState(null)
  const [token, setToken] = useState(localStorage.getItem("token"))

  const decodeToken = (token) => {
    try {
      const decoded = jwtDecode(token)
      setRole(decoded.role)
    } catch (error) {
      console.error("Failed to decode token:", error)
      logout()
    }
  }

  const login = (token) => {
    localStorage.setItem("token", token)
    setToken(token)
    decodeToken(token)
  }

  const logout = () => {
    localStorage.removeItem("token")
    setToken(null)
    setRole(null)
  }

  useEffect(() => {
    const savedToken = localStorage.getItem("token")
    if (savedToken) {
      decodeToken(savedToken)
    }
  }, [])

  return (
    <AuthContext.Provider value={{ role, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export default AuthProvider
export const useAuth = () => useContext(AuthContext)