import {
	Heading,
	Text,
	Stack,
	StackSeparator,
	VStack,
	SimpleGrid,
	Input,
	InputGroup,
	HStack
} from '@chakra-ui/react'
import { LuUser, LuSearch } from "react-icons/lu"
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
			key={student.id}
			studentId={student.id}
			name={student.display_name}
			journalCount={student.total_journals}
			feedbackCount={student.needs_feedback_count}
		/>
	));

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
					button={
						<HStack spacing={3}>
							<InputGroup w="300px" startElement={<LuSearch />}>
								<Input placeholder="Search student name" />
							</InputGroup>
							<MyButton variant="subtle">Go</MyButton>
						</HStack>
					}
				/>
				<SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
					{cards}
				</SimpleGrid>
			</Stack>
		</PageLayout>
	)
}
