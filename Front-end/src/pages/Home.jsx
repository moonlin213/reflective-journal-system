import { NavLink } from "react-router"
import React, { useState } from "react"
import axios from "axios"
import { VStack, HStack, Field, Input } from "@chakra-ui/react"
import { PasswordInput } from "../components/ui/password-input"
import { MyButton } from "../components/Button"
import { RiAdminLine } from "react-icons/ri";
import { PageLayout } from "../themes/PageLayout"
import { useAuth } from "../contexts/AuthContext"

export default function Home() {
  const [ name, setName ] = useState("")
  const [ email, setEmail ] = useState("")
  const [ password, setPassword ] = useState("")

  const { login , logout } = useAuth()

  const API_URL = import.meta.env.VITE_API_URL

  const handleLogin = async () => {
    try {
      const params = new URLSearchParams()
      params.append("username", email)  // username = email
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

      console.log("Login success:", response.data)
      const { access_token } = response.data;
      login(access_token)
      alert("Login success!")
    } catch (error) {
      console.error("Login failed:", error.response?.data || error.message)
      alert("Login failed!")
    }
  };

  const handleRegister = async () => {
    try {
      const response = await axios.post(`${API_URL}/auth/register`, {
        email,
        display_name: name,
        password,
        role: "supervisor",
      });
      console.log("Register success:", response.data);
      alert("Register success!");
    } catch (error) {
      console.error("Register failed:", error.response?.data || error.message);
      alert("Register failed!");
    }
  }

  return <>
    <PageLayout>
        <VStack align="center" justify="center" gap={5} my={5} py="30vh">
            <Field.Root>
                <Field.Label>Email</Field.Label>
                <Input placeholder="me@example.com" value={email} onChange={(e) => setEmail(e.target.value)}/>
                <Field.Label>Name</Field.Label>
                <Input value={name} onChange={(e) => setName(e.target.value)} />
                <Field.Label>Password</Field.Label>
                <PasswordInput value={password} onChange={(e) => setPassword(e.target.value)}/>
            </Field.Root>
            <HStack gap={5} justify="end">
            <MyButton onClick={handleLogin} size="2xl">
                Login
            </MyButton>
            <MyButton onClick={handleRegister} variant="outline" size="2xl">
                Register
            </MyButton>
            </HStack>
        </VStack>
    </PageLayout>
  </>
}