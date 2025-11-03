import React, { useState, useEffect } from "react"
import axios from "axios"
import { VStack, HStack, Field, Input } from "@chakra-ui/react"
import { useNavigate } from "react-router"
import { PasswordInput } from "../components/ui/password-input"
import { MyButton } from "../components/Button"
import { PageLayout } from "../themes/PageLayout"
import { useAuth } from "../contexts/AuthContext"
import { getPathForRole } from "../utils/routeHelpers"
import { MyDialog } from "../components/Dialog"
import { WelcomeSession } from "../components/WelcomeSession"

export default function Home() {
  const [ name, setName ] = useState("")
  const [ email, setEmail ] = useState("")
  const [ password, setPassword ] = useState("")
  const [ isLoginDialog, setIsLoginDialog ] = useState(true)

  const { token, role, login } = useAuth()

  const navigate = useNavigate()

  const API_URL = import.meta.env.VITE_API_URL

  const handleLogin = async (skipAlert = false) => {
    try {
      const params = new URLSearchParams()
      params.append("username", email)
      params.append("password", password)

      const response = await axios.post(
        `${API_URL}/auth/login`,
        params,
        {
          headers: {
            "Content-Type": "application/x-www-form-urlencoded"
          }
        }
      )
      const { access_token } = response.data
      login(access_token)
      if (!skipAlert) {
      alert("Login success!")
      }
    } catch (error) {
      console.error("Login failed:", error.response?.data || error.message)
      alert("Login failed!")
    }
  }

  const handleRegister = async () => {
    try {
      await axios.post(`${API_URL}/auth/register`, {
        email,
        display_name: name,
        password,
        role: "student",
      })
      alert("Register success!")
      await handleLogin(true)
    } catch (error) {
      console.error("Register failed:", error.response?.data || error.message)
      alert("Register failed!");
    }
  }

  useEffect(() => {
    if (token && role) {
      const targetPath = getPathForRole(role, token)
      navigate(targetPath)
    }
  }, [token, role, navigate])

  return <>
    <PageLayout>
      <WelcomeSession 
        title="Welcome to Reflective Journal System"
        main="Please login or register to continue"
        button={
          <MyDialog
            title={isLoginDialog ? "Login" : "Register"}
            confirmText={isLoginDialog ? "Login" : "Register"}
            onConfirm={isLoginDialog ? handleLogin : handleRegister}
            mainContent={
              <>
            <Field.Root>
                <Field.Label>Email</Field.Label>
                <Input placeholder="me@example.com" value={email} onChange={(e) => setEmail(e.target.value)}/>
                {isLoginDialog ? null :
                  (<>
                  <Field.Label>Name</Field.Label>
                    <Input value={name} onChange={(e) => setName(e.target.value)} />
                    </>)
                }
                <Field.Label>Password</Field.Label>
                <PasswordInput value={password} onChange={(e) => setPassword(e.target.value)}/>
            </Field.Root>
            </>
            }
            firstTrigger={<MyButton size="2xl" onClick={() => setIsLoginDialog(true)}>Login</MyButton>}
            SecondTrigger={<MyButton size="2xl" variant="outline" onClick={() => setIsLoginDialog(false)}>Register</MyButton>}
            color="black">
          </MyDialog>}
      />
    </PageLayout>
  </>
}