import { Card } from '@chakra-ui/react'
import { NavLink } from 'react-router'
import { MyButton } from './Button'

export const JournalCard = ({ number, journalId, course, date, feedback }) => {
	// console.log(journalId);
	return (
		<Card.Root width="320px" variant="elevated">
			<Card.Body gap="2">
				<Card.Title mt="2">Journal {number}</Card.Title>
				<Card.Description>
					<p>Course Code: {course}</p>
					<p>Consultation Time: {date}</p>
					{/* <p>Submission Time: </p>
					<p>Last Modified Time: </p> */}
				</Card.Description>
			</Card.Body>
			<Card.Footer justifyContent="flex-start" gap="2">
				<MyButton as={NavLink} to={`/details/${journalId}`} variant="solid">
					View Details
				</MyButton>
				{feedback && (
					<MyButton as={NavLink} to={`/details/${journalId}`} variant="subtle">
						View Feedback
					</MyButton>
				)}
				{/* {feedback == null && (
					<MyButton as={NavLink} to={`/details/${journalId}`} variant="subtle">
						View Feedback
					</MyButton>
				)} */}
			</Card.Footer>
		</Card.Root>
	)
}
