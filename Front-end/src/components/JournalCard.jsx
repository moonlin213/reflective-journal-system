import { Card } from '@chakra-ui/react'
import { NavLink } from 'react-router'
import { MyButton } from './Button'
import { Wrap, Badge, Alert, Tag, Text } from "@chakra-ui/react"

export const JournalCard = ({ number, journalId, course, date, feedback }) => {
	// console.log(journalId);
	return (
		<Card.Root width="320px" variant="elevated">
			<Card.Body gap="2">
				<Card.Title mt="2">Journal {number}</Card.Title>
				<Card.Description>
					{feedback == null && (
						<Wrap>
							<Badge colorPalette="red" mb={2}>
								Awaiting feedback
							</Badge>
						</Wrap>

						// One form of indicator
						// <Tag.Root colorPalette="red" mb={2}>
						// 	<Tag.Label>Awaiting feedback</Tag.Label>
						// </Tag.Root>

						// Another form of indicator
						// <Alert.Root status="info">
						// 	<Alert.Indicator />
						// 	<Alert.Title>
						// 		Awaiting supervisor feedback
						// 	</Alert.Title>
						// </Alert.Root>
					)}
					<Text>Course Code: {course}</Text>
					<Text>Consultation Time: {date}</Text>
					{/* <Text>Submission Time: </Text>
					<Text>Last Modified Time: </Text> */}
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
				{/* {feedback !== null && (
					<MyButton as={NavLink} to={`/details/${journalId}`} variant="subtle">
						View Feedback
					</MyButton>
				)} */}
			</Card.Footer>
		</Card.Root>
	)
}
