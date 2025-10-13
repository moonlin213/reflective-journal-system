import { Routes, Route } from "react-router"
import Home from "../pages/Home"
import Form from "../pages/Form"
import Details from "../pages/Details"
import Account from "../pages/Account"
import Summary from "../pages/Summary"

export const Router = () => {
  return (
    <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/form" element={<Form />} />
        <Route path="/details" element={<Details />} />
        <Route path="/account" element={<Account />} />
        <Route path="/summary" element={<Summary />} />
    </Routes>
  )
}