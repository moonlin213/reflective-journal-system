import { Routes, Route, Navigate } from "react-router"
import { useAuth } from "../contexts/AuthContext"
import { getPathForRole } from "../utils/routeHelpers"
import { Spinner } from "@chakra-ui/react"
import Home from "../pages/Home"
import Create from "../pages/Create"
import Details from "../pages/Details"
import Student from "../pages/Student"
import Supervisor from "../pages/Supervisor"
import Convenor from "../pages/Convenor"
import Summary from "../pages/Summary"
import UserManagement from "../pages/UserManagement"
import Edit from "../pages/Edit"

const ProtectedRoute = ({ children, allowedRoles }) => {
	const { role, token } = useAuth()
	const targetPath = getPathForRole(role, token)
	if (!token) {
		return <Navigate to="/" replace />
	}

	if (!allowedRoles.includes(role)) {
		return <Navigate to={targetPath} replace />
	}

	return children
}

export const Router = () => {
	const { token, loading } = useAuth()

	if (loading) {
		return <Spinner />
	}

	if (!token) {
		return (
			<Routes>
				<Route path="*" element={<Home />} />
			</Routes>
		)
	}

	return (
		<Routes>
			<Route path="/" element={<Home />} />
			<Route path="/create" element={<ProtectedRoute children={<Create />} allowedRoles={["student"]} />} />
			<Route path="/edit/:journalId" element={<ProtectedRoute children={<Edit />} allowedRoles={["student"]} />} />
			<Route path="/student" element={<ProtectedRoute children={<Student />} allowedRoles={["student"]} />} />
			<Route
				path="/student/:studentId"
				element={<ProtectedRoute children={<Student />} allowedRoles={["supervisor", "convenor"]} />}
			/>
			<Route
				path="/details/:journalId"
				element={<ProtectedRoute children={<Details />} allowedRoles={["student", "supervisor"]} />}
			/>
			<Route path="/create/:journalId" element={<ProtectedRoute children={<Create />} allowedRoles={["student"]} />} />
			<Route path="/supervisor" element={<ProtectedRoute children={<Supervisor />} allowedRoles={["supervisor"]} />} />
			<Route
				path="/student/:userId"
				element={<ProtectedRoute children={<Student />} allowedRoles={["supervisor"]} />}
			/>
			<Route path="/convenor" element={<ProtectedRoute children={<Convenor />} allowedRoles={["convenor"]} />} />
			<Route path="/summary" element={<ProtectedRoute children={<Summary />} allowedRoles={["convenor"]} />} />
			<Route
				path="/user-management"
				element={<ProtectedRoute children={<UserManagement />} allowedRoles={["convenor"]} />}
			/>
		</Routes>
	)
}
