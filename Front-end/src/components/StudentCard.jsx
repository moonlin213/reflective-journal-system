import { Card } from "@chakra-ui/react"
import { MyButton } from "./Button"
import { NavLink } from "react-router"
import { Text } from "@chakra-ui/react"

export const StudentCard = ({ studentId, name, journalCount, feedbackCount }) => {
	const feedback = 
		feedbackCount === 0 ? (
			<Text>Feedback Needed: {feedbackCount}</Text>
		) : (
			<Text color="red">Feedback Needed: {feedbackCount}</Text>
		)

	return (
		<Card.Root width="320px" variant="elevated">
			<Card.Body gap="2">
				<Card.Title mt="2">Student Name: {name}</Card.Title>
				<Card.Description>
					{feedback}
					<Text>Total Journals Submitted: {journalCount}</Text>
					{/* Feedback Needed: {(journalCount ?? 0) - (feedbackCount ?? 0)} */}
				</Card.Description>
			</Card.Body>
			<Card.Footer justifyContent="flex-start" gap="2">
				<MyButton as={NavLink} to={`/student/${studentId}`}>View Details</MyButton>
			</Card.Footer>
		</Card.Root>
	)
}
