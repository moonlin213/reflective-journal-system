import { useEffect, useState } from "react"
import axios from "axios"
import { Table, Field } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import { MyHeading } from "../components/Heading"
import { UserRow } from "../components/UserRow"
import { MyButton } from "../components/Button"
import { MyDialog } from "../components/Dialog"
import { MyInputField } from "../components/InputField"
import { PasswordInput } from "../components/ui/password-input"
import React from "react"
import { MySelect } from "../components/Select"
import { Roles } from "../constants/Roles"

export default function UserManagement() {
	const [users, setUsers] = useState([])
	const API_URL = import.meta.env.VITE_API_URL
	const token = localStorage.getItem("token")
	const [name, setName] = useState("")
	const [email, setEmail] = useState("")
	const [password, setPassword] = useState("")
	const [role, setRole] = useState("student")
	const [isDialogOpen, setIsDialogOpen] = useState(false)

	const roleCollections = Object.values(Roles)

	const fetchUsers = () => {
		axios
			.get(`${API_URL}/users`, {
				headers: {
					Authorization: `Bearer ${token}`,
				},
			})
			.then((res) => {
				setUsers(res.data)
			})
			.catch((err) => {
				console.error("Failed to fetch users:", err.response?.data || err.message)
			})
	}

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

	const handleCreateUser = async () => {
		try {
			await axios.post(`${API_URL}/auth/register`, {
				email,
				display_name: name,
				password,
				role,
			})
			alert("Create new user success!")
			fetchUsers()
			setIsDialogOpen(false)
			setName("")
			setEmail("")
			setPassword("")
			setRole("student")
		} catch (error) {
			console.error("Create new user failed:", error.response?.data || error.message)
			alert("Create new user failed!")
		}
	}

	useEffect(() => {
		fetchUsers()
	}, [])

	return (
		<PageLayout>
			<MyHeading my={4}>Manage All Users</MyHeading>
			<MyDialog
				title="Create New User"
				confirmText="Create"
				onConfirm={handleCreateUser}
				mainContent={
					<>
						<MyInputField
							label="Email"
							placeholder="me@ad.unsw.edu.au"
							value={email}
							onChange={(e) => setEmail(e.target.value)}
						/>
						<MyInputField label="Name" placeholder="John Doe" value={name} onChange={(e) => setName(e.target.value)} />
						<Field.Root>
							<Field.Label fontSize="lg">Password</Field.Label>
							<PasswordInput value={password} onChange={(e) => setPassword(e.target.value)} />
						</Field.Root>
						<Field.Root>
							<Field.Label fontSize="lg">Role</Field.Label>
							<MySelect
								label="Role"
								options={roleCollections}
								value={role}
								onChange={setRole}
								placeholder="Select role"
							/>
						</Field.Root>
					</>
				}
				firstTrigger={
					<MyButton my={4} onClick={() => setIsDialogOpen(true)}>
						Create New User
					</MyButton>
				}
				isOpen={isDialogOpen}
				onClose={() => setIsDialogOpen(false)}
			/>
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
