import { Card } from "@chakra-ui/react"
import { MyButton } from "./Button"
import { NavLink } from "react-router"

export const StudentCard = ({ number }) => {
	return (
		<Card.Root width="320px" variant="elevated">
			<Card.Body gap="2">
				<Card.Title mt="2">Feedback Needed: {number}</Card.Title>
				<Card.Description>This is a brief description of the journal entry.</Card.Description>
			</Card.Body>
			<Card.Footer justifyContent="flex-start" gap="2">
				<MyButton as={NavLink} to="/student">
					View Details
				</MyButton>
				<MyButton variant="subtle">View Feedback</MyButton>
			</Card.Footer>
		</Card.Root>
	)
}
