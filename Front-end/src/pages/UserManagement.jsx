import { useEffect, useState } from "react"
import axios from "axios"
import { Table } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import { MyHeading } from "../components/Heading"
import { UserRow } from "../components/UserRow"
import { MyButton } from "../components/Button"
import { MyDialog } from "../components/Dialog"

export default function UserManagement() {
	const [users, setUsers] = useState([])
	const API_URL = import.meta.env.VITE_API_URL
	const token = localStorage.getItem("token")

	useEffect(() => {
		axios
			.get(`${API_URL}/users`, {
				headers: {
					Authorization: `Bearer ${token}`,
				},
			})
			.then((res) => {
				setUsers(res.data)
				console.log("Fetched users:", res.data)
			})
			.catch((err) => {
				console.error("Failed to fetch users:", err.response?.data || err.message)
			})
	}, [])

	const handleEditUserRole = (user, updatedRole) => {
		console.log("Editing user:", user.display_name, "to role:", updatedRole)
		axios
			.put(
				`${API_URL}/users/${user.id}/role`,
				{ role: updatedRole },
				{
					headers: {
						Authorization: `Bearer ${token}`,
						"Content-Type": "application/json",
					},
				}
			)
			.then((res) => {
				setUsers((prevUsers) => prevUsers.map((u) => (u.id === res.data.id ? res.data : u)))
				alert(`User role updated to ${updatedRole}`)
			})
			.catch((err) => {
				console.error("Failed to update user role:", err.response?.data || err.message)
				alert("Failed to update user role")
			})
	}

	const handleDeleteUser = (user) => {
		axios
			.delete(`${API_URL}/users/${user.id}`, {
				headers: {
					Authorization: `Bearer ${token}`,
				},
			})
			.then(() => {
				setUsers((prevUsers) => prevUsers.filter((u) => u.id !== user.id))
				alert(`User ${user.display_name} deleted successfully`)
			})
			.catch((err) => {
				console.error("Failed to delete user:", err.response?.data || err.message)
				alert("Failed to delete user")
			})
	}

	const handleCreateUser = () => {
		alert("User created!")
	}

	return (
		<PageLayout>
			<MyHeading my={4}>Manage All Users</MyHeading>
			<MyButton onClick={handleCreateUser} my={4}>
				Create New User
			</MyButton>
			<Table.ScrollArea height="60vh">
				<Table.Root variant={"outline"}>
					<Table.Header>
						<Table.Row>
							<Table.ColumnHeader>Name</Table.ColumnHeader>
							<Table.ColumnHeader>Role</Table.ColumnHeader>
							<Table.ColumnHeader>Action</Table.ColumnHeader>
						</Table.Row>
					</Table.Header>
					<Table.Body>
						{users.map((user) => (
							<UserRow key={user.id} user={user} onEdit={handleEditUserRole} onDelete={handleDeleteUser} />
						))}
					</Table.Body>
				</Table.Root>
			</Table.ScrollArea>
		</PageLayout>
	)
}
