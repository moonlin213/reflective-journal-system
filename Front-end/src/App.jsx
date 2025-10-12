import { Component, useState } from "react"
import { BrowserRouter as Router, Route, Routes } from "react-router"
import { HStack, VStack, Textarea} from "@chakra-ui/react"
import { FaChalkboardTeacher } from "react-icons/fa"
import { SiGoogleforms } from "react-icons/si"
import { MyButton } from "./components/Button"
import { Navbar } from "./components/Navbar"
import Home from "./pages/Home"
import Form from "./pages/Form"
import Details from "./pages/Details"
import Account from "./pages/Account"
import Summary from "./pages/Summary"
import "./App.css"

function App() {
  return (
      <>
        <div>
          <Router>
            <Navbar />
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/form" element={<Form />} />
              <Route path="/details" element={<Details />} />
              <Route path="/account" element={<Account />} />
              <Route path="/summary" element={<Summary />} />
            </Routes>
          </Router>
        </div>
      </>
  )
}

export default App
