import { createContext, useContext, useState, useEffect } from "react"
import { jwtDecode } from "jwt-decode"

const AuthContext = createContext()

const AuthProvider = ({ children }) => {
	const [role, setRole] = useState(null)
	const [token, setToken] = useState(localStorage.getItem("token"))
	const [exp, setExp] = useState(null)

	const decodeToken = (token) => {
		try {
			const decoded = jwtDecode(token)
			setRole(decoded.role)
			setExp(decoded.exp)
			console.log("Decoded token:", decoded)
			console.log("Current token will be expired at:", new Date(decoded.exp * 1000).toLocaleString())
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
		setExp(null)
	}

	useEffect(() => {
		const savedToken = localStorage.getItem("token")
		if (savedToken) {
			decodeToken(savedToken)
		}
	}, [])

	useEffect(() => {
		const interval = setInterval(() => {
			const savedToken = localStorage.getItem("token")
			if (savedToken) {
				const decoded = jwtDecode(savedToken)
				const now = Math.floor(Date.now() / 1000)
				console.log("now:", now, "exp:", decoded.exp)
				if (decoded.exp && decoded.exp < now) {
					logout()
				}
			}
		}, 60000)
		return () => clearInterval(interval)
	}, [])

	return <AuthContext.Provider value={{ role, token, login, logout }}>{children}</AuthContext.Provider>
}

export default AuthProvider
export const useAuth = () => useContext(AuthContext)
