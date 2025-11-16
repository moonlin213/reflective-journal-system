import { Stack, StackSeparator, VStack, Text, SimpleGrid } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { MyHeading } from "../components/heading"
import { JournalCard } from "../components/JournalCard"
import { WelcomeSession } from "../components/WelcomeSession"
import { useAuth } from "../contexts/AuthContext"
import { jwtDecode } from "jwt-decode"
import { useEffect, useState } from "react"
import axios from "axios"

export default function Student() {
	const API_URL = import.meta.env.VITE_API_URL
	const token = localStorage.getItem("token")
	const [journals, setJournals] = useState([])

	const cards = journals.map((journal, index) => (
		<JournalCard
			number={index + 1}
			journalId={journal.id}
			course={journal.course_code}
			date={journal.consultation_date}
			feedback={journal.supervisor_reflection}
		/>
	));

	let decoded = {}
	if (token) {
		try {
			decoded = jwtDecode(token)
		} catch (err) {
			console.error("Invalid token", err)
		}
	}

	const userRole = decoded.role || "ABC"
	// const userName = decoded.name || "Unknown User";
	const userEmail = decoded.sub || "unknown@example.com"

	const welcomeContent =
		userRole === "student" ? (
			<WelcomeSession
				title={`Welcome back, ${userRole}!`}
				main="Submitting your reflective journal and get feedback"
				button={
					<MyButton as={NavLink} to="/create" size="2xl">
						Create new Journal
					</MyButton>
				}
			/>
		) : (
			<VStack align="start" spacing={2} p={4} borderRadius="md">
				<Text fontSize="2xl" fontWeight="bold">
					{/* Student Name: {userRole} */}
					Student Name: Name
				</Text>
				<Text fontSize="md" color="gray.600">
					{/* Student email: {userEmail} */}
					Student email: student123@abc.com
				</Text>
			</VStack>
		)


	useEffect(() => {
		axios
			.get(`${API_URL}/journals`, {
				headers: {
					Authorization: `Bearer ${token}`,
				},
			})
			.then((res) => {
				setJournals(res.data)
				console.log("Fetched journals:", res.data)
			})
			.catch((err) => {
				console.error("Failed to fetch journals:", err.response?.data || err.message)
			})
	}, [])

	return (
		<PageLayout>
			<Stack separator={<StackSeparator />} spacing={6}>
				{welcomeContent}
				<SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
					{cards}
				</SimpleGrid>
			</Stack>
		</PageLayout>
	)
}
