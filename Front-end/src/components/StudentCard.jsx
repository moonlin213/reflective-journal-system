import { Card } from "@chakra-ui/react"
import { MyButton } from "./Button"
import { NavLink } from "react-router"

export const StudentCard = ({ number }) => {
	return (
		<Card.Root width="320px" variant="elevated">
			<Card.Body gap="2">
				<Card.Title mt="2">Student Name</Card.Title>
				<Card.Description>Feedback Needed: {number}</Card.Description>
			</Card.Body>
			<Card.Footer justifyContent="flex-start" gap="2">
				<MyButton as={NavLink} to="/student">View Details</MyButton>
				<MyButton variant="subtle">View Feedback</MyButton>
			</Card.Footer>
		</Card.Root>
	)
}
