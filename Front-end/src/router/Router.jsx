import { Routes, Route } from "react-router"
import Home from "../pages/Home"
import Create from "../pages/Create"
import Details from "../pages/Details"
import Student from "../pages/Student"
import Summary from "../pages/Summary"

export const Router = () => {
  return (
    <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/create" element={<Create />} />
        <Route path="/details" element={<Details />} />
        <Route path="/student" element={<Student />} />
        <Route path="/summary" element={<Summary />} />
    </Routes>
  )
}