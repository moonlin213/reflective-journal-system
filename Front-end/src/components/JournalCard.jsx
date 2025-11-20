import { Card } from "@chakra-ui/react"
import { NavLink } from "react-router"
import { MyButton } from "./Button"
import { Wrap, Badge, Alert, Tag, Text } from "@chakra-ui/react"

export const JournalCard = ({ number, journalId, course, date, hasFeedback, journalStatus }) => {
	return (
		<Card.Root width="320px" variant="elevated">
			<Card.Body gap="2">
				<Card.Title mt="2">Journal {number}</Card.Title>
				<Card.Description>
					{journalStatus === "draft" ? (
						<Wrap>
							<Badge colorPalette="red" mb={2}>
								Not submitted
							</Badge>
						</Wrap>
					) : hasFeedback ? (
						<Wrap>
							<Badge colorPalette="green" mb={2}>
								Feedback Provided
							</Badge>
						</Wrap>
					) : (
						<Wrap>
							<Badge colorPalette="orange" mb={2}>
								Awaiting feedback
							</Badge>
						</Wrap>
					)}
					<Text>Course Code: {course}</Text>
					<Text>Consultation Time: {date}</Text>
				</Card.Description>
			</Card.Body>
			<Card.Footer justifyContent="flex-start" gap="2">
				<MyButton as={NavLink} to={`/details/${journalId}`} variant="solid">
					View Details
				</MyButton>
				{/* {hasFeedback && (
					<MyButton as={NavLink} to={`/details/${journalId}`} variant="subtle">
						View Feedback
					</MyButton>
				)} */}
			</Card.Footer>
		</Card.Root>
	)
}
