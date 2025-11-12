import { Routes, Route } from "react-router"
import Home from "../pages/Home"
import Create from "../pages/Create"
import Details from "../pages/Details"
import Student from "../pages/Student"
import Supervisor from "../pages/Supervisor"
import Convenor from "../pages/Convenor"
import Summary from "../pages/Summary"
import UserManagement from "../pages/UserManagement"

export const Router = () => {
  return (
    <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/create" element={<Create />} />
        {/* <Route path="/details" element={<Details />} /> */}
        <Route path="/details/:journalId" element={<Details />} />
        <Route path="/student" element={<Student />} />
        <Route path="/supervisor" element={<Supervisor />} />
        <Route path="/convenor" element={<Convenor />} />
        <Route path="/summary" element={<Summary />} />
        <Route path="/user-management" element={<UserManagement />} />
    </Routes>
  )
}