import { Stack, StackSeparator, VStack, Text, SimpleGrid, Flex, Box } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { MyHeading } from "../components/heading"
import { JournalCard } from "../components/JournalCard"
import { WelcomeSession } from "../components/WelcomeSession"
import { useAuth } from "../contexts/AuthContext"
import { useParams } from "react-router"
import { jwtDecode } from "jwt-decode"
import { useEffect, useState } from "react"
import axios from "axios"

export default function Student() {
	const API_URL = import.meta.env.VITE_API_URL
	const token = localStorage.getItem("token")

	let decoded = {}
	if (token) {
		try {
			decoded = jwtDecode(token)
		} catch (err) {
			console.error("Invalid token", err)
		}
	}

	const { studentId } = useParams()
	const [studentInfo, setStudentInfo] = useState(null); 

	const userRole = decoded.role
	const userName = studentInfo?.display_name || "Unknown"
	const userEmail = studentInfo?.email || "unknown@example.com"

	const [journals, setJournals] = useState([])
	const filteredJournals = userRole === "supervisor" ? journals.filter((j) => j.status === "submitted") : journals;

	console.log("Submitted Journals:", filteredJournals);

	const cards = filteredJournals.map((journal, index) => (
		<JournalCard
			key={journal.id}
			number={filteredJournals.length - index}
			journalId={journal.id}
			course={journal.course_code}
			date={journal.consultation_date}
			hasFeedback={journal.feedbacks?.length > 0}
			journalStatus={journal.status}
		/>
	));

	const welcomeContent =
		userRole === "student" ? (
			<WelcomeSession
				title={`Welcome!`}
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
					Student Name: {userName}
				</Text>
				<Text fontSize="md" color="gray.600">
					Student email: {userEmail}
				</Text>
			</VStack>
		)
		
	useEffect(() => {
		if (userRole === "supervisor" && studentId) {
			axios.get(`${API_URL}/users/${studentId}`, {
				headers: { Authorization: `Bearer ${token}` }
			})
			.then(res => {
				setStudentInfo(res.data);
			})
			.catch(err => {
				console.error("Failed to fetch student info:", err);
			})
		}
	}, [studentId, userRole]);

	useEffect(() => {
		const queryUserId = userRole === "supervisor" ? studentId : undefined;
		let url = `${API_URL}/journals`;
		if (queryUserId) {
			console.log("Fetching journals for user ID:", queryUserId);
			url += `?user_id=${queryUserId}`;
		}
		axios
			.get(url, {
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
	}, [studentId, userRole])

	return (
		<PageLayout>
			<Stack separator={<StackSeparator />} spacing={6}>
				{welcomeContent}
				<SimpleGrid columns={3} columnGap="2" rowGap="4" my="5vh">
					{filteredJournals.length === 0 ? (
						<Box gridColumn="1 / -1">
							<Flex justify="center" align="center" height="20vh">
								<Text fontSize="md" color="gray.600" textAlign="center">
									This student doesn't have submit journals yet.
								</Text>
							</Flex>
						</Box>
					) : (
					cards
					)}
				</SimpleGrid>
			</Stack>
		</PageLayout>
	)
}
