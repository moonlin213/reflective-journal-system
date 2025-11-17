import {
	Heading,
	Text,
	Stack,
	StackSeparator,
	VStack,
	SimpleGrid,
} from '@chakra-ui/react'
import { PageLayout } from '../themes/PageLayout'
import { MyButton } from '../components/Button'
import { StudentCard } from '../components/StudentCard'
import { WelcomeSession } from '../components/WelcomeSession'
import { jwtDecode } from "jwt-decode"
import { useEffect, useState } from "react"
import axios from "axios"

const cards = []

for (let i = 1; i <= 6; i++) {
	cards.push(<StudentCard number={i} />)
}

export default function Supervisor() {

	const API_URL = import.meta.env.VITE_API_URL
	const token = localStorage.getItem("token")
	const [students, setStudents] = useState([])

	const cards = students.map((student, index) => (
		<StudentCard
			number={index + 1}
			studentId={student.id}
			name={student.display_name}
			journalCount={student.total_journals}
			feedbackCount={student.needs_feedback_count}
		/>
	));

	// let decoded = {}
	// if (token) {
	// 	try {
	// 		decoded = jwtDecode(token)
	// 	} catch (err) {
	// 		console.error("Invalid token", err)
	// 	}
	// }

	useEffect(() => {
		axios
			.get(`${API_URL}/users/students-stats`, {
				headers: {
					Authorization: `Bearer ${token}`,
				},
			})
			.then((res) => {
				setStudents(res.data)
				console.log("Fetched students:", res.data)
			})
			.catch((err) => {
				console.error("Failed to fetch students:", err.response?.data || err.message)
			})
	}, [])

	return (
		<PageLayout>
			<Stack separator={<StackSeparator />}>
				<WelcomeSession
					title="Welcome Back!"
					main="You can give feedback on students' Journals here."
					button={<MyButton size="2xl">Search Student</MyButton>}
				/>
				<SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
					{cards}
				</SimpleGrid>
			</Stack>
		</PageLayout>
	)
}
