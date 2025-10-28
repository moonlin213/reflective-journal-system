import { createContext, useContext, useState } from "react"

const AuthContext = createContext()

const AuthProvider = ({ children }) => {
  const [role, setRole] = useState(null)

  return (
    <AuthContext.Provider value={{ role, setRole }}>
      {children}
    </AuthContext.Provider>
  )
}

export default AuthProvider
export const useAuth = () => useContext(AuthContext)